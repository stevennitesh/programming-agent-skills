"""Offline visual codebase workbench for Map, subsystem Audit, and candidate Analyze."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from datetime import datetime, timezone
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, NoReturn, Sequence

REPORT_VERSION, STATE_VERSION = 6, 6
RESPONSE_VERSION, MANIFEST_VERSION = 2, 1
_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
_SHA = re.compile(r"[0-9a-f]{64}")
_LENSES = (
    "reliability",
    "domain",
    "design",
    "simplification",
    "coding practice",
    "performance",
)
_LENS_STATES = {"complete", "evidence gap", "not applicable"}
_KINDS = {"defect", "opportunity", "gap", "retained complexity"}
_STATE = re.compile(
    r'<script id="audit-codebase-state" type="application/json" data-sha256="([0-9a-f]{64})">(.*?)</script>',
    re.S,
)
# Inline both assets in the report so it remains portable and works offline.
_STYLE = Path(__file__).with_suffix(".css").read_text(encoding="utf-8")
_SCRIPT = Path(__file__).with_suffix(".js").read_text(encoding="utf-8")


class ReportError(ValueError):
    def __init__(self, message: str, *, stage: str = "validate") -> None:
        super().__init__(message)
        self.stage = stage


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise ReportError(message, stage="arguments")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()


def _pack_state(state: dict[str, Any]) -> dict[str, Any]:
    """Intern immutable snapshots and evidence; the HTML remains self-contained."""
    objects = {}

    def pack(value: Any, field: str = "") -> Any:
        shared = (isinstance(value, dict) and set(value) == {"paths", "sha256", "fingerprints"}) or (
            field in {"evidence", "proof", "required_proof"} and isinstance(value, list) and bool(value))
        if shared:
            identity = _digest(_canonical(value))
            objects[identity] = value
            return {"$atlas_ref": identity}
        if isinstance(value, dict):
            return {key: pack(item, key) for key, item in value.items()}
        if isinstance(value, list):
            return [pack(item) for item in value]
        return value

    return {"state": pack(state), "objects": objects}


def _unpack_state(wire: dict[str, Any]) -> dict[str, Any]:
    _strict(wire, {"state", "objects"}, set(), "report storage")
    objects = _obj(wire["objects"], "immutable objects")
    for identity, value in objects.items():
        if not _SHA.fullmatch(identity) or _digest(_canonical(value)) != identity:
            raise ReportError("immutable object digest mismatch")

    def expand(value: Any) -> Any:
        if isinstance(value, dict):
            if "$atlas_ref" in value:
                if set(value) != {"$atlas_ref"} or not isinstance(value["$atlas_ref"], str) or value["$atlas_ref"] not in objects:
                    raise ReportError("invalid immutable object reference")
                # Objects are literal values, never another reference or mutable state.
                return json.loads(json.dumps(objects[value["$atlas_ref"]]))
            return {key: expand(item) for key, item in value.items()}
        return [expand(item) for item in value] if isinstance(value, list) else value

    return _obj(expand(wire["state"]), "report state")


def _obj(value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ReportError(f"{label} must be an object; got {_value_type(value)}")
    return dict(value)


def _value_type(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "number" if isinstance(value, (int, float)) else type(value).__name__


def _strict(
    value: dict[str, Any], required: set[str], optional: set[str], label: str
) -> None:
    missing, unknown = (
        sorted(required - set(value)),
        sorted(set(value) - required - optional),
    )
    if missing:
        raise ReportError(f"{label} missing fields: {', '.join(missing)}")
    if unknown:
        raise ReportError(f"{label} has unknown fields: {', '.join(unknown)}; allowed fields: {', '.join(sorted(required | optional))}")


def _text(value: object, label: str, *, empty: bool = False) -> str:
    if not isinstance(value, str):
        raise ReportError(f"{label} must be {'a string' if empty else 'a non-empty string'}; got {_value_type(value)}")
    if not empty and not value.strip():
        raise ReportError(f"{label} must be a non-empty string")
    return value.strip()


def _texts(value: object, label: str, *, empty: bool = True) -> list[str]:
    if not isinstance(value, list):
        raise ReportError(f"{label} must be a list of non-empty strings; got {_value_type(value)}")
    if not empty and not value:
        raise ReportError(f"{label} must be a non-empty list of strings")
    result = [_text(v, f"{label}[{i}]") for i, v in enumerate(value)]
    if len(result) != len(set(result)):
        raise ReportError(f"{label} contains duplicates")
    return result


def _id(value: object, label: str) -> str:
    result = _text(value, label)
    if not _ID.fullmatch(result):
        raise ReportError(f"{label} must be lowercase kebab-case")
    return result


def _rel(value: object, label: str) -> str:
    raw = _text(value, label).replace("\\", "/")
    path = PurePosixPath(raw)
    if path.is_absolute() or PureWindowsPath(raw).drive or ".." in path.parts or raw in {"", "."}:
        raise ReportError(f"{label} must be repository-relative")
    return str(path)


def _json(path: Path, label: str) -> dict[str, Any]:
    try:
        return _obj(json.loads(path.read_text(encoding="utf-8")), label)
    except (OSError, json.JSONDecodeError) as exc:
        raise ReportError(f"cannot read {label}: {exc}") from exc


def _git(root: Path, *args: str) -> str:
    try:
        return subprocess.run(
            ["git", *args], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ReportError(f"git {' '.join(args)} failed") from exc


def _index_entries(root: Path, paths: Sequence[str] = ()) -> dict[str, dict[str, str]]:
    # File-backed CLI inputs must also stay bounded when forwarded to Git. Leave
    # room for quoting and executable arguments under Windows' command-line cap.
    selected = set(paths) if sum(len(path.encode("utf-16-le")) // 2 + 3 for path in paths) > 16000 else None
    query = () if selected is not None else paths
    entries = {}
    for record in _git(root, "--literal-pathspecs", "ls-files", "--stage", "-z", "--", *query).split("\0"):
        if not record:
            continue
        metadata, path = record.split("\t", 1)
        path = path.replace("\\", "/")
        if selected is not None and path not in selected:
            continue
        mode, object_id, stage = metadata.split()
        if stage != "0":
            raise ReportError(f"source index has an unresolved entry: {path}")
        entries[path] = {"mode": mode, "object_id": object_id}
    return entries


def _source_digest(root: Path, path: str, entries: dict[str, dict[str, str]], *, content_only: bool = False) -> bytes:
    target = root / path
    entry = entries.get(path)
    mode = entry["mode"] if entry else "untracked"
    if entry and entry["mode"] == "160000":
        resolved = target.resolve()
        if resolved == root or not resolved.is_relative_to(root):
            raise ReportError(f"gitlink checkout is outside repository: {path}")
        if target.is_symlink() or getattr(target, "is_junction", lambda: False)():
            raise ReportError(f"gitlink checkout is redirected: {path}")
        checkout = None
        if (target / ".git").exists():
            if Path(_git(target, "rev-parse", "--show-toplevel")).resolve() != resolved:
                raise ReportError(f"gitlink checkout does not own its worktree: {path}")
            checkout = inventory(repo_root=target)["identity"]
        elif target.is_dir():
            try:
                if any(target.iterdir()):
                    raise ReportError(f"gitlink directory is not a checkout: {path}")
            except OSError as exc:
                raise ReportError(f"cannot inspect gitlink directory: {path}: {exc}") from exc
        payload = {
            "mode": mode, "kind": "gitlink",
            "materialization": "directory" if target.is_dir() else "file" if target.is_file() else "missing",
            "checkout": checkout,
        }
        if payload["materialization"] == "file":
            try:
                payload["content_sha256"] = _digest(target.read_bytes())
                payload["executable_bits"] = target.stat().st_mode & 0o111
            except OSError as exc:
                raise ReportError(f"cannot read gitlink file: {path}: {exc}") from exc
    else:
        try:
            is_link = target.is_symlink()
            if not is_link and target.is_dir():
                raise ReportError(
                    f"source path is an ordinary directory: {path}; select exact files with --path or --paths-file; "
                    "recursive directory expansion is not supported", stage="source-input"
                )
            content = os.fsencode(os.readlink(target)) if is_link else target.read_bytes()
            payload = {"mode": mode, "kind": "symlink" if is_link else "file", "content_sha256": _digest(content)}
            if not is_link:
                payload["executable_bits"] = target.stat().st_mode & 0o111
        except FileNotFoundError as exc:
            if not entry:
                raise ReportError(f"source path does not exist: {path}") from exc
            payload = {"mode": mode, "kind": "missing"}
        except OSError as exc:
            raise ReportError(f"cannot read source path: {path}: {exc}") from exc
    if content_only and payload["kind"] != "gitlink":
        payload.pop("mode", None)
    elif entry:
        payload["object_id"] = entry["object_id"]
    return hashlib.sha256(_canonical(payload)).digest()


def inventory(*, repo_root: Path) -> dict[str, Any]:
    root = repo_root.resolve()
    entries = _index_entries(root)
    paths = sorted(entries)
    h = hashlib.sha256()
    fingerprints = {}
    for p in paths:
        fingerprint = _source_digest(root, p, entries)
        fingerprints[p] = fingerprint.hex()
        h.update(p.encode() + b"\0" + fingerprint)
    return {
        "response_version": RESPONSE_VERSION,
        "identity": {
            "commit": _git(root, "rev-parse", "HEAD"),
            "tree": _git(root, "show", "-s", "--format=%T", "HEAD"),
            "tracked_content_sha256": h.hexdigest(),
        },
        "tracked_paths": paths,
        "tracked_entries": entries,
        "fingerprints": fingerprints,
    }


def source_identity(*, repo_root: Path, paths: Sequence[str]) -> dict[str, Any]:
    root = repo_root.resolve()
    normalized = sorted({_rel(p, "path") for p in paths})
    if not normalized:
        raise ReportError("source-identity requires paths")
    entries = _index_entries(root, normalized)
    h = hashlib.sha256()
    fingerprints = {}
    for p in normalized:
        fingerprint = _source_digest(root, p, entries)
        fingerprints[p] = fingerprint.hex()
        h.update(p.encode() + b"\0" + fingerprint)
    return {
        "response_version": RESPONSE_VERSION,
        "paths": normalized,
        "sha256": h.hexdigest(),
        "fingerprints": fingerprints,
    }


class _SourceObservationCache:
    """Share path reads only within one read-only observation operation."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.fingerprints: dict[str, str | None] = {}
        self.errors: dict[str, str] = {}

    def observe(self, paths: Sequence[str]) -> None:
        pending = sorted(set(paths) - self.fingerprints.keys())
        if not pending:
            return
        try:
            entries = _index_entries(self.root, pending)
        except ReportError:
            # An unresolved index entry must not make unrelated paths unavailable.
            entries = None
        for path in pending:
            try:
                selected = _index_entries(self.root, [path]) if entries is None else entries
                self.fingerprints[path] = _source_digest(self.root, path, selected).hex()
            except ReportError as exc:
                self.fingerprints[path] = None
                self.errors[path] = str(exc)


def _observed_source(root: Path, packet: dict[str, Any], sources: _SourceObservationCache | None = None) -> dict[str, Any]:
    sources = sources if sources is not None else _SourceObservationCache(root)
    sources.observe(packet["paths"])
    unavailable = sorted(path for path in packet["paths"] if sources.fingerprints[path] is None)
    changed = sorted(path for path in packet["paths"] if sources.fingerprints[path] != packet["fingerprints"][path])
    current_sha = None
    if not unavailable:
        h = hashlib.sha256()
        for path in sorted(packet["paths"]):
            h.update(path.encode() + b"\0" + bytes.fromhex(sources.fingerprints[path]))
        current_sha = h.hexdigest()
    result = {"freshness": "changed" if changed or current_sha != packet["sha256"] else "fresh",
              "changed_paths": changed, "unavailable_paths": unavailable, "current_sha256": current_sha}
    if unavailable:
        result["error"] = sources.errors[unavailable[0]]
    return result


def compare_source_identity(*, repo_root: Path, expected: dict[str, Any],
                            required_paths: Sequence[str] = (), limit: int = 20) -> dict[str, Any]:
    """Compare a saved public identity or prepared packet without exposing fingerprints."""
    if type(limit) is not int or not 0 <= limit <= 100:
        raise ReportError("source comparison limit must be an integer from 0 to 100", stage="source-input")
    value = _obj(expected, "expected source identity")
    if "source_identity" in value:
        value = _obj(value["source_identity"], "expected source_identity")
    if "response_version" in value:
        if value["response_version"] != RESPONSE_VERSION:
            raise ReportError("unsupported source identity response version", stage="source-input")
        value.pop("response_version")
    packet = _source_packet(value, "expected source identity")
    required = {_rel(path, "required source path") for path in required_paths}
    missing = sorted(required - set(packet["paths"]))
    observed = _observed_source(repo_root.resolve(), packet)
    categories = []
    if missing:
        categories.append("required_paths_missing")
    if observed["unavailable_paths"]:
        categories.append("source_unavailable")
    if observed["freshness"] == "changed":
        categories.append("source_identity_changed")
    result = {"response_version": RESPONSE_VERSION, "matches": not categories,
              "freshness": "changed" if categories else "fresh", "categories": categories,
              "path_count": len(packet["paths"]), "expected_sha256": packet["sha256"],
              "current_sha256": observed["current_sha256"], "limit": limit, "truncated": False}
    for field, values in (("changed_paths", observed["changed_paths"]), ("unavailable_paths", observed["unavailable_paths"]),
                          ("missing_required_paths", missing)):
        result[field] = values[:limit]
        result[field.removesuffix("s") + "_count"] = len(values)
        result["truncated"] |= len(values) > limit
    return result


def _report_path(root: Path, report: Path, *, exists: bool) -> Path:
    root = root.resolve()
    path = (report if report.is_absolute() else root / report).resolve()
    try:
        parts = PurePosixPath(path.relative_to(root).as_posix()).parts
    except ValueError as exc:
        raise ReportError("report must be inside repository") from exc
    if (
        len(parts) != 4
        or parts[:2] != (".tmp", "audit-codebase")
        or not _RUN.fullmatch(parts[2])
        or parts[3] != "report.html"
    ):
        raise ReportError("report must be .tmp/audit-codebase/<run-id>/report.html")
    if exists and not path.is_file():
        raise ReportError("report does not exist")
    return path


def _dependencies(value: object, label: str) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise ReportError(f"{label} must be a list")
    result = []
    for i, raw in enumerate(value):
        item = _obj(raw, f"{label}[{i}]")
        _strict(item, {"id", "evidence"}, set(), f"{label}[{i}]")
        result.append(
            {
                "id": _id(item["id"], f"{label}[{i}] id"),
                "evidence": _texts(
                    item["evidence"], f"{label}[{i}] evidence", empty=False
                ),
            }
        )
    if len({x["id"] for x in result}) != len(result):
        raise ReportError(f"{label} contains duplicates")
    return result


def _subsystem(value: object, label: str) -> dict[str, Any]:
    item = _obj(value, label)
    fields = {
        "id",
        "system_id",
        "name",
        "purpose",
        "ownership",
        "authority",
        "callers",
        "dependencies",
        "interfaces",
        "proof_seams",
        "owned_paths",
    }
    core = {"id", "system_id", "name", "purpose", "owned_paths"}
    _strict(item, core, (fields - core) | {"exclusions"}, label)
    return {
        "id": _id(item["id"], f"{label} id"),
        "system_id": _id(item["system_id"], f"{label} system_id"),
        "name": _text(item["name"], f"{label} name"),
        "purpose": _text(item["purpose"], f"{label} purpose"),
        "ownership": _text(item.get("ownership", ""), f"{label} ownership", empty=True),
        "authority": _texts(item.get("authority", []), f"{label} authority"),
        "callers": _texts(item.get("callers", []), f"{label} callers"),
        "dependencies": _dependencies(item.get("dependencies", []), f"{label} dependencies"),
        "interfaces": _texts(item.get("interfaces", []), f"{label} interfaces"),
        "proof_seams": _texts(item.get("proof_seams", []), f"{label} proof_seams"),
        "owned_paths": [
            _rel(p, f"{label} owned path")
            for p in _texts(item["owned_paths"], f"{label} owned_paths", empty=False)
        ],
        "exclusions": _texts(item.get("exclusions", []), f"{label} exclusions"),
        "state": "mapped",
    }


def _exclusions(value: object) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise ReportError("excluded must be a list")
    excluded = []
    for i, raw in enumerate(value):
        item = _obj(raw, f"excluded[{i}]")
        _strict(item, {"path", "reason"}, set(), f"excluded[{i}]")
        excluded.append({"path": _rel(item["path"], "excluded path"),
                         "reason": _text(item["reason"], "excluded reason")})
    return excluded


def _map(raw: dict[str, Any], root: Path) -> dict[str, Any]:
    fields = {
        "version",
        "expected_report_sha256",
        "title",
        "observation_identity",
        "systems",
        "subsystems",
        "excluded",
        "coverage",
        "evidence_limits",
    }
    optional = {"coverage", "excluded", "evidence_limits"}
    _strict(raw, fields - optional, optional, "map manifest")
    if raw["version"] != MANIFEST_VERSION:
        raise ReportError(f"map manifest requires version {MANIFEST_VERSION}")
    if raw["expected_report_sha256"] != "absent":
        raise ReportError("new map expects absent report")
    title = _text(raw["title"], "map manifest.title")
    if not isinstance(raw["systems"], list) or not raw["systems"]:
        raise ReportError("map manifest.systems must be a non-empty list of objects")
    systems = []
    for i, v in enumerate(raw["systems"]):
        label = f"map manifest.systems[{i}]"
        x = _obj(v, label)
        _strict(x, {"id", "name"}, set(), label)
        systems.append(
            {"id": _id(x["id"], f"{label}.id"), "name": _text(x["name"], f"{label}.name")}
        )
    if not isinstance(raw["subsystems"], list) or not raw["subsystems"]:
        raise ReportError("map manifest.subsystems must be a non-empty list of objects")
    subs = [_subsystem(v, f"map manifest.subsystems[{i}]") for i, v in enumerate(raw["subsystems"])]
    sids = [x["id"] for x in subs]
    sysids = [x["id"] for x in systems]
    if len(sids) != len(set(sids)) or len(sysids) != len(set(sysids)):
        raise ReportError("map ids must be unique")
    for sub in subs:
        if sub["system_id"] not in sysids:
            raise ReportError(f"map manifest subsystem {sub['id']}.system_id names unknown system; choose one of: {', '.join(sysids)}")
        unknown = [d["id"] for d in sub["dependencies"] if d["id"] not in sids]
        if unknown:
            raise ReportError(f"map manifest subsystem {sub['id']}.dependencies names unknown subsystem(s): {', '.join(unknown)}; choose one of: {', '.join(sids)}")
    excluded = _exclusions(raw.get("excluded", []))
    observed = inventory(repo_root=root)
    tracked = set(observed["tracked_paths"])
    owners = {}
    for sub in subs:
        for p in sub["owned_paths"]:
            if p not in tracked:
                raise ReportError(f"{sub['id']} claims untracked path {p}")
            if p in owners:
                raise ReportError(f"{p} has multiple owners")
            owners[p] = sub["id"]
    ignored = {
        p
        for p in tracked
        for x in excluded
        if p == x["path"].rstrip("/") or p.startswith(x["path"].rstrip("/") + "/")
    }
    if set(owners) & ignored:
        raise ReportError("owned and excluded paths overlap")
    missing = sorted(tracked - set(owners) - ignored)
    if missing:
        raise ReportError(
            f"tracked paths are neither owned nor excluded: {', '.join(missing)}"
        )
    identity = _obj(raw["observation_identity"], "observation_identity")
    _strict(identity, {"commit", "tree", "tracked_content_sha256"}, set(), "observation_identity")
    identity = {k: _text(v, f"identity {k}") for k, v in identity.items()}
    if not _SHA.fullmatch(identity["tracked_content_sha256"]):
        raise ReportError("tracked_content_sha256 must be sha256")
    if identity != observed["identity"]:
        raise ReportError("observation_identity does not match current repository")
    for sub in subs:
        packet = source_identity(repo_root=root, paths=sub["owned_paths"])
        sub["map_source"] = {k: packet[k] for k in ("paths", "sha256", "fingerprints")}
    state = {
        "state_version": STATE_VERSION,
        "title": title,
        "observation_identity": identity,
        "systems": systems,
        "subsystems": subs,
        "excluded": excluded,
        "coverage": _text(raw.get("coverage", ""), "coverage", empty=True),
        "evidence_limits": _text(raw.get("evidence_limits", ""), "evidence limits", empty=True),
        "systemic_findings": [],
        "history": [{"operation": "map", "selection": "repository"}],
        "run_id": "",
        "observed_at": "",
        "freshness": {},
        "retired_subsystems": [],
        "outcomes": [],
        "delivery_requirements": [],
        "preview": [],
        "presentation": {},
        "source_bindings": {},
        "batches": [],
        "checks": [],
        "gap_dispositions": [],
        "map_inventory": {"paths": observed["tracked_paths"], "fingerprints": observed["fingerprints"]},
    }
    _refresh_observation(state, root)
    return state


def _lenses(value: object, label: str = "lenses") -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise ReportError(f"{label} must be a list of objects; got {_value_type(value)}")
    result = []
    for i, v in enumerate(value):
        row = f"{label}[{i}]"
        x = _obj(v, row)
        _strict(
            x,
            {"class", "state"},
            {"evidence", "finding_ids", "reason"},
            row,
        )
        name = _text(x["class"], f"{row}.class")
        state = _text(x["state"], f"{row}.state")
        if name not in _LENSES:
            raise ReportError(f"{row}.class must be one of: {', '.join(_LENSES)}")
        if state not in _LENS_STATES:
            raise ReportError(f"{row}.state must be one of: {', '.join(sorted(_LENS_STATES))}")
        evidence = _texts(x.get("evidence", []), f"{row}.evidence")
        finding_ids = [_id(y, f"{row}.finding_ids[{j}]") for j, y in enumerate(_texts(x.get("finding_ids", []), f"{row}.finding_ids"))]
        if state == "complete" and not (evidence or finding_ids):
            raise ReportError(f"{row} complete lens {name} requires non-empty evidence or finding_ids")
        result.append(
            {
                "class": name,
                "state": state,
                "evidence": evidence,
                "finding_ids": finding_ids,
                "reason": _text(x.get("reason", ""), f"{row}.reason", empty=state == "complete"),
            }
        )
    if len({x["class"] for x in result}) != len(result):
        raise ReportError(f"{label} must not repeat a class")
    return result


def _finding(value: object, label: str) -> dict[str, Any]:
    x = _obj(value, label)
    identifier = _id(x.get("id"), f"{label}.id")
    label = f"{label} ({identifier})"
    fields = {
        "id",
        "kind",
        "primary_class",
        "title",
        "expectation",
        "locations",
        "evidence",
        "impact",
        "causal_owner",
        "affected_scope",
        "direction",
        "proof",
        "confidence",
    }
    kind_fields = {
        "severity",
        "scenario",
        "missing_evidence",
        "boundary_reason",
        "reentry",
        "protected_constraint",
        "ceiling",
        "revisit_trigger",
    }
    required = {"id", "kind", "primary_class", "title", "locations", "evidence", "impact", "affected_scope"}
    _strict(x, required, (fields - required) | kind_fields, label)
    kind = _text(x["kind"], f"{label}.kind")
    primary = _text(x["primary_class"], f"{label}.primary_class")
    if kind not in _KINDS:
        raise ReportError(f"{label}.kind must be one of: {', '.join(sorted(_KINDS))}")
    if primary not in _LENSES:
        raise ReportError(f"{label}.primary_class must be one of: {', '.join(_LENSES)}")
    result = {
        "id": identifier,
        "kind": kind,
        "primary_class": primary,
        "title": _text(x["title"], f"{label}.title"),
        "expectation": _text(x.get("expectation", ""), f"{label}.expectation", empty=kind != "defect"),
        "locations": _texts(x["locations"], f"{label}.locations", empty=False),
        "evidence": _texts(x["evidence"], f"{label}.evidence", empty=False),
        "impact": _text(x["impact"], f"{label}.impact"),
        "causal_owner": _text(x.get("causal_owner", ""), f"{label}.causal_owner", empty=True),
        "affected_scope": _texts(x["affected_scope"], f"{label}.affected_scope", empty=False),
        "direction": _text(x.get("direction", ""), f"{label}.direction", empty=True),
        "proof": _texts(x.get("proof", []), f"{label}.proof"),
        "confidence": _text(x.get("confidence", ""), f"{label}.confidence", empty=True),
    }
    required_by_kind = {
        "defect": ("scenario",),
        "gap": ("missing_evidence",),
        "retained complexity": ("protected_constraint",),
        "opportunity": (),
    }
    for field in required_by_kind[kind]:
        result[field] = _text(x.get(field), f"{label}.{field}")
    allowed_by_kind = {"defect": {"severity", "scenario"}, "gap": {"missing_evidence", "boundary_reason", "reentry"},
                       "retained complexity": {"protected_constraint", "ceiling", "revisit_trigger"}, "opportunity": set()}
    for field in (allowed_by_kind[kind] - set(required_by_kind[kind])) & set(x):
        result[field] = _text(x[field], f"{label}.{field}")
    unexpected = kind_fields & set(x) - allowed_by_kind[kind]
    if unexpected:
        raise ReportError(
            f"{label} has fields not valid for {kind}: {', '.join(sorted(unexpected))}; "
            "severity and scenario belong only to defect findings; "
            f"allowed kind-specific fields: {', '.join(sorted(allowed_by_kind[kind])) or 'none'}"
        )
    return result


def _diagram(value: object, label: str) -> dict[str, Any]:
    diagram = _obj(value, label)
    _strict(diagram, {"nodes", "edges"}, set(), label)
    if not isinstance(diagram["nodes"], list) or not diagram["nodes"]:
        raise ReportError(f"{label} needs at least one node")
    nodes = []
    for raw in diagram["nodes"]:
        node = _obj(raw, f"{label} node")
        _strict(node, {"id", "label"}, set(), f"{label} node")
        nodes.append({"id": _id(node["id"], "node id"), "label": _text(node["label"], "node label")})
    ids = [node["id"] for node in nodes]
    if len(ids) != len(set(ids)):
        raise ReportError(f"{label} has duplicate node ids")
    if not isinstance(diagram["edges"], list):
        raise ReportError(f"{label} edges must be a list")
    edges = []
    for raw in diagram["edges"]:
        edge = _obj(raw, f"{label} edge")
        _strict(edge, {"from", "to", "label"}, set(), f"{label} edge")
        if edge["from"] not in ids or edge["to"] not in ids:
            raise ReportError(f"{label} edge names unknown node")
        edges.append({"from": edge["from"], "to": edge["to"], "label": _text(edge["label"], "edge label", empty=True)})
    return {"nodes": nodes, "edges": edges}


def _comparison(value: object) -> dict[str, Any]:
    comparison = _obj(value, "comparison")
    _strict(comparison, {"caption", "before", "after"}, set(), "comparison")
    return {
        "caption": _text(comparison["caption"], "comparison caption"),
        "before": _diagram(comparison["before"], "before diagram"),
        "after": _diagram(comparison["after"], "after diagram"),
    }


def _candidate(value: object, label: str) -> dict[str, Any]:
    x = _obj(value, label)
    identifier = _id(x.get("id"), f"{label}.id")
    label = f"{label} ({identifier})"
    fields = {
        "id", "title", "primary_class", "strength", "finding_ids", "affected_scope",
        "problem", "evidence", "direction", "benefit", "risks", "required_proof",
    }
    required = {"id", "title", "primary_class", "strength", "finding_ids", "direction"}
    _strict(x, required, (fields - required) | {"comparison"}, label)
    primary = _text(x["primary_class"], f"{label}.primary_class")
    strength = _text(x["strength"], f"{label}.strength")
    if primary not in _LENSES:
        raise ReportError(f"{label}.primary_class must be one of: {', '.join(_LENSES)}")
    if strength not in {"strong", "worth exploring", "speculative"}:
        raise ReportError(f"{label}.strength: candidate strength must be strong, worth exploring, or speculative")
    result = {
        "id": identifier,
        "title": _text(x["title"], f"{label}.title"),
        "primary_class": primary,
        "strength": strength,
        "finding_ids": [_id(y, f"{label}.finding_ids[{i}]") for i, y in enumerate(_texts(x["finding_ids"], f"{label}.finding_ids", empty=False))],
        "affected_scope": _texts(x.get("affected_scope", []), f"{label}.affected_scope"),
        "problem": _text(x.get("problem", ""), f"{label}.problem", empty=True),
        "evidence": _texts(x.get("evidence", []), f"{label}.evidence"),
        "direction": _text(x["direction"], f"{label}.direction"),
        "benefit": _text(x.get("benefit", ""), f"{label}.benefit", empty=True),
        "risks": _texts(x.get("risks", []), f"{label}.risks"),
        "required_proof": _texts(x.get("required_proof", []), f"{label}.required_proof"),
        "state": "presented",
    }
    if "comparison" in x:
        result["comparison"] = _comparison(x["comparison"])
    return result


def _audit(raw: dict[str, Any]) -> dict[str, Any]:
    fields = {
        "version",
        "expected_report_sha256",
        "subsystem_id",
        "source_identity",
        "source_trace",
        "lenses",
        "findings",
        "candidates",
        "systemic_findings",
        "coverage",
        "evidence_limits",
        "recommendation",
    }
    required = {"version", "expected_report_sha256", "subsystem_id", "source_identity", "source_trace"}
    _strict(raw, required, fields - required, "audit manifest")
    if raw["version"] != MANIFEST_VERSION:
        raise ReportError(f"audit manifest requires version {MANIFEST_VERSION}")
    subsystem = _id(raw["subsystem_id"], "audit manifest.subsystem_id")
    label = f"audit manifest (subsystem {subsystem})"
    expected = _text(raw["expected_report_sha256"], f"{label}.expected_report_sha256")
    if not _SHA.fullmatch(expected):
        raise ReportError(f"{label}.expected_report_sha256 must be sha256")
    trace = _obj(raw["source_trace"], f"{label}.source_trace")
    tf = {
        "summary",
        "entry_points",
        "callers",
        "dependencies",
        "interfaces",
        "proof_seams",
        "representative_flows",
        "history_signals",
    }
    _strict(trace, {"summary"}, tf - {"summary"}, f"{label}.source_trace")
    trace = {
        k: (_text(trace[k], f"{label}.source_trace.{k}") if k == "summary" else _texts(trace.get(k, []), f"{label}.source_trace.{k}")) for k in sorted(tf)
    }
    for name in ("findings", "candidates", "systemic_findings"):
        if not isinstance(raw.get(name, []), list):
            raise ReportError(f"{label}.{name} must be a list of objects; got {_value_type(raw[name])}")
    findings = [_finding(v, f"{label}.findings[{i}]") for i, v in enumerate(raw.get("findings", []))]
    systemic = [
        _finding(v, f"{label}.systemic_findings[{i}]") for i, v in enumerate(raw.get("systemic_findings", []))
    ]
    candidates = [
        _candidate(v, f"{label}.candidates[{i}]") for i, v in enumerate(raw.get("candidates", []))
    ]
    fids = [x["id"] for x in findings + systemic]
    cids = [x["id"] for x in candidates]
    if len(fids) != len(set(fids)) or len(cids) != len(set(cids)):
        raise ReportError("finding and candidate ids must be unique")
    finding_by_id = {x["id"]: x for x in findings + systemic}
    lenses = _lenses(raw.get("lenses", []), f"{label}.lenses")
    for i, lens in enumerate(lenses):
        for j, finding_id in enumerate(lens["finding_ids"]):
            finding = finding_by_id.get(finding_id)
            if finding is None:
                raise ReportError(f"{label}.lenses[{i}].finding_ids[{j}] names unknown finding {finding_id}; choose a finding id from this packet")
            if finding["primary_class"] != lens["class"]:
                raise ReportError(
                    f"{label}.lenses[{i}].finding_ids[{j}]: lens {lens['class']} names finding {finding_id} "
                    f"from primary_class {finding['primary_class']}; finding_ids may reference only findings whose "
                    f"primary_class equals the lens class; move {finding_id} to lens {finding['primary_class']} "
                    "and record cross-lens observations in evidence"
                )
    for i, c in enumerate(candidates):
        missing = set(c["finding_ids"]) - set(fids)
        if missing:
            raise ReportError(f"{label}.candidates[{i}] ({c['id']}).finding_ids names unknown findings: {', '.join(sorted(missing))}; choose finding ids from this packet")
        if not any(
            finding_by_id[finding_id]["kind"] in {"defect", "opportunity"}
            for finding_id in c["finding_ids"]
        ):
            raise ReportError(
                f"{label}.candidates[{i}] ({c['id']}).finding_ids requires a defect or opportunity finding"
            )
        linked_scope = {sid for fid in c["finding_ids"] for sid in finding_by_id[fid]["affected_scope"]}
        c["affected_scope"] = sorted(set(c["affected_scope"]) | linked_scope)
    return {
        "expected_report_sha256": expected,
        "subsystem_id": subsystem,
        "source_identity": _source_packet(raw["source_identity"], f"{label}.source_identity"),
        "source_trace": trace,
        "lenses": lenses,
        "findings": findings,
        "candidates": candidates,
        "systemic_findings": systemic,
        "coverage": _text(raw.get("coverage", ""), f"{label}.coverage", empty=True),
        "evidence_limits": _text(raw.get("evidence_limits", ""), f"{label}.evidence_limits", empty=True),
        "recommendation": _text(raw.get("recommendation", ""), f"{label}.recommendation", empty=True),
    }


def _audit_source_preflight(packet: dict[str, Any], state: dict[str, Any], *, append: bool = False) -> list[str]:
    """Explain missing owner bindings before a packet can publish incomplete claims."""
    subsystem = packet["subsystem_id"]
    scope = {subsystem}
    known = {sub["id"] for sub in state["subsystems"] + state["retired_subsystems"]}
    for name in ("findings", "systemic_findings", "candidates"):
        for index, record in enumerate(packet[name]):
            unknown = set(record["affected_scope"]) - known
            if unknown:
                raise ReportError(
                    f"audit manifest (subsystem {subsystem}).{name}[{index}] ({record['id']}).affected_scope "
                    f"names unknown owner(s): {', '.join(sorted(unknown))}; choose mapped subsystem ids: {', '.join(sorted(known))}"
                )
            scope.update(record["affected_scope"])
    owners = _current_scope(state, sorted(scope))
    required = sorted({path for owner in state["subsystems"] if owner["id"] in owners for path in owner["owned_paths"]})
    bound = set(packet["source_identity"]["paths"])
    missing = {owner["id"]: sorted(set(owner["owned_paths"]) - bound)
               for owner in state["subsystems"] if owner["id"] in owners and set(owner["owned_paths"]) - bound}
    if missing:
        details = "; ".join(f"{sid} ({', '.join(paths[:5])}{', ...' if len(paths) > 5 else ''})" for sid, paths in sorted(missing.items()))
        extra = "".join(f" --affected-subsystem {sid}" for sid in sorted(owners - {subsystem}))
        raise ReportError(
            f"audit manifest (subsystem {subsystem}).source_identity.paths omits required affected-owner bindings: {details}; "
            f"reprepare with prepare-audit --subsystem {subsystem}{extra}{' --append' if append else ''} --output NEW.json "
            "using the same --repo-root and --report, then transfer the completed judgments"
        )
    return required


def _analysis(raw: dict[str, Any]) -> dict[str, Any]:
    fields = {
        "version",
        "expected_report_sha256",
        "candidate_id",
        "state",
        "question",
        "source_identity",
        "summary",
        "cause",
        "affected_scope",
        "options",
        "recommendation",
        "tradeoffs",
        "proof",
        "evidence_limits",
    }
    optional = {"question", "options", "tradeoffs", "evidence_limits"}
    _strict(raw, fields - optional, optional | {"comparison"}, "analysis manifest")
    if raw["version"] != MANIFEST_VERSION:
        raise ReportError(f"analysis manifest requires version {MANIFEST_VERSION}")
    expected = _text(raw["expected_report_sha256"], "expected report sha")
    if not _SHA.fullmatch(expected):
        raise ReportError("expected report sha must be sha256")
    state = _text(raw["state"], "state")
    question = _text(raw.get("question", ""), "question", empty=True)
    if state not in {"analyzed", "disproved", "blocked"}:
        raise ReportError("analysis state must be analyzed, disproved, or blocked")
    if state == "blocked" and not question:
        raise ReportError("blocked analysis requires an exact question")
    if state != "blocked" and question:
        raise ReportError("only blocked analysis may contain a question")
    if not isinstance(raw.get("options", []), list):
        raise ReportError("options must be a list")
    options = []
    for i, v in enumerate(raw.get("options", [])):
        x = _obj(v, f"options[{i}]")
        _strict(x, {"name", "description", "tradeoffs"}, set(), f"options[{i}]")
        options.append(
            {
                "name": _text(x["name"], "option name"),
                "description": _text(x["description"], "option description"),
                "tradeoffs": _texts(x["tradeoffs"], "option tradeoffs"),
            }
        )
    result = {
        "expected_report_sha256": expected,
        "candidate_id": _id(raw["candidate_id"], "candidate id"),
        "state": state,
        "question": question,
        "source_identity": _source_packet(raw["source_identity"], "source identity"),
        "summary": _text(raw["summary"], "summary"),
        "cause": _text(raw["cause"], "cause"),
        "affected_scope": _texts(raw["affected_scope"], "affected scope", empty=False),
        "options": options,
        "recommendation": _text(
            raw["recommendation"], "recommendation", empty=state != "analyzed"
        ),
        "tradeoffs": _texts(raw.get("tradeoffs", []), "tradeoffs"),
        "proof": _texts(raw["proof"], "proof", empty=False),
        "evidence_limits": _text(raw.get("evidence_limits", ""), "evidence limits", empty=True),
    }
    if "comparison" in raw:
        result["comparison"] = _comparison(raw["comparison"])
    return result


def _source_packet(value: object, label: str) -> dict[str, Any]:
    packet = _obj(value, label)
    _strict(packet, {"paths", "sha256", "fingerprints"}, set(), label)
    paths = [
        _rel(path, f"{label} path")
        for path in _texts(packet["paths"], f"{label} paths", empty=False)
    ]
    sha = _text(packet["sha256"], f"{label} sha256")
    if not _SHA.fullmatch(sha):
        raise ReportError(f"{label} sha256 must be sha256")
    result = {"paths": sorted(paths), "sha256": sha}
    fingerprints = _obj(packet["fingerprints"], f"{label} fingerprints")
    if set(fingerprints) != set(paths) or any(not isinstance(value, str) or not _SHA.fullmatch(value) for value in fingerprints.values()):
        raise ReportError(f"{label} fingerprints must cover its paths with sha256 values")
    result["fingerprints"] = fingerprints
    return result


def _verify_source_packet(
    root: Path, packet: dict[str, Any], required_paths: Sequence[str]
) -> dict[str, Any]:
    missing = sorted(set(required_paths) - set(packet["paths"]))
    if missing:
        raise ReportError("source_identity omits required bound source: " + _bounded_names(missing) + "; reprepare with all affected source paths")
    expected = source_identity(repo_root=root, paths=packet["paths"])
    actual = {"paths": packet["paths"], "sha256": packet["sha256"]}
    current = {"paths": expected["paths"], "sha256": expected["sha256"]}
    if actual != current:
        changed = sorted(path for path in packet["paths"] if packet["fingerprints"][path] != expected["fingerprints"].get(path))
        raise ReportError("source_identity does not match current bound source: " + (_bounded_names(changed) if changed else "snapshot digest changed") + "; inspect the delta and reprepare")
    if packet["fingerprints"] != expected["fingerprints"]:
        raise ReportError("source fingerprints do not match current bound source")
    return {k: expected[k] for k in ("paths", "sha256", "fingerprints")}


def _bounded_names(values: Sequence[str], limit: int = 20) -> str:
    shown = ", ".join(values[:limit])
    return shown + (f" (+{len(values) - limit} more)" if len(values) > limit else "")


def _packet_observation(root: Path, packet: dict[str, Any], *, sources: _SourceObservationCache | None = None) -> dict[str, Any]:
    observed = _observed_source(root, packet, sources)
    return {key: value for key, value in observed.items() if key in {"freshness", "changed_paths", "error"}}


def _map_drift(state: dict[str, Any], root: Path) -> dict[str, Any]:
    tracked = {path.replace("\\", "/") for path in _git(root, "ls-files", "-z", "--").split("\0") if path}
    owned = {path for sub in state["subsystems"] for path in sub["owned_paths"]}
    excluded = {path for path in tracked for item in state["excluded"] if path == item["path"].rstrip("/") or path.startswith(item["path"].rstrip("/") + "/")}
    previous = set(state["map_inventory"]["paths"])
    unowned, missing = sorted(tracked - owned - excluded), sorted(owned - tracked)
    return {
        "added_paths": sorted(tracked - previous),
        "removed_paths": sorted(previous - tracked),
        "unowned_paths": unowned,
        "missing_owned_paths": missing,
        "needs_reconcile": bool(unowned or missing),
    }


_Catalog = tuple[dict[str, Any], dict[str, Any]]


def _catalog(state: dict[str, Any]) -> _Catalog:
    candidates, findings = {}, {}
    audit_indices, prior_audit_indices, analysis_indices = {}, {}, {}
    for index, event in enumerate(state["history"]):
        if event["operation"] == "audit":
            prior_audit_indices[index] = audit_indices.get(event["selection"], -1)
            audit_indices[event["selection"]] = index
        elif event["operation"] == "analyze":
            analysis_indices.setdefault(event["selection"], []).append(index)

    def add(audit: dict[str, Any], origin: str, historical: bool, systemic: Sequence[dict[str, Any]], audit_index: int, cutoff: int,
            bindings: dict[str, Any]) -> None:
        def source(kind: str, identifier: str) -> tuple[dict[str, Any], int]:
            binding = _obj(bindings.get(f"{kind}:{identifier}"), "record source binding")
            _strict(binding, {"source_identity", "history_index"}, set(), "record source binding")
            index = binding["history_index"]
            if type(index) is not int or not audit_index <= index < cutoff:
                raise ReportError("record source binding is outside its audit revision")
            return _obj(binding["source_identity"], "record source identity"), index

        for item in audit.get("candidates", []):
            packet, inspected_index = source("candidate", item["id"])
            analyses = [index for index in analysis_indices.get(item["id"], []) if index < cutoff]
            analysis_index = analyses[-1] if "analysis" in item and analyses else inspected_index
            candidates.setdefault(item["id"], {"record": item, "origin": origin, "historical": historical, "audit_source": packet, "audit_index": inspected_index, "analysis_index": analysis_index})
        for item in audit.get("findings", []) + list(systemic):
            packet, inspected_index = source("finding", item["id"])
            findings.setdefault(item["id"], {"record": item, "origin": origin, "historical": historical, "audit_source": packet, "audit_index": inspected_index})

    active = {sub["id"] for sub in state["subsystems"]}
    for sub in state["subsystems"] + state.get("retired_subsystems", []):
        if "audit" in sub:
            systemic = [item for item in state["systemic_findings"] if item["origin_subsystem_id"] == sub["id"]]
            add(sub["audit"], sub["id"], sub["id"] not in active, systemic, audit_indices.get(sub["id"], -1), len(state["history"]), state["source_bindings"])
    for index, event in reversed(list(enumerate(state["history"]))):
        superseded = event.get("superseded", {})
        if "audit" in superseded:
            add(superseded["audit"], event["selection"], True, superseded.get("systemic_findings", []), prior_audit_indices.get(index, -1), index,
                _obj(superseded.get("source_bindings"), "retained source bindings"))
    return candidates, findings


def _target(value: object, catalog: _Catalog) -> dict[str, str]:
    target = _obj(value, "outcome target")
    _strict(target, {"kind", "id"}, set(), "outcome target")
    kind = _text(target["kind"], "target kind")
    if kind not in {"candidate", "finding"}:
        raise ReportError("target kind must be candidate or finding")
    identifier = _id(target["id"], "target id")
    candidates, findings = catalog
    if identifier not in (candidates if kind == "candidate" else findings):
        raise ReportError(f"unknown {target['kind']} {identifier}")
    return {"kind": kind, "id": identifier}


def _outcome(value: object, state: dict[str, Any], catalog: _Catalog, root: Path | None = None) -> dict[str, Any]:
    raw = _obj(value, "outcome")
    optional = {"source_identity", "reference", "destination", "check_ids"} | ({"recorded_at", "finding_ids", "finding_sha256", "candidate_sha256"} if root is None else set())
    _strict(raw, {"id", "target", "type", "summary", "evidence"}, optional, "outcome")
    kind = _text(raw["type"], "outcome type")
    if kind not in {"implemented", "verified", "deferred", "committed", "deployed", "reopened"}:
        raise ReportError("unsupported outcome type")
    result = {
        "id": _id(raw["id"], "outcome id"), "target": _target(raw["target"], catalog), "type": kind,
        "summary": _text(raw["summary"], "outcome summary"),
        "evidence": _texts(raw["evidence"], "outcome evidence", empty=False),
    }
    if kind in {"implemented", "verified"} and "source_identity" not in raw:
        raise ReportError(f"{kind} outcome requires its observed source identity")
    if result["target"]["kind"] == "candidate":
        ids = catalog[0][result["target"]["id"]]["record"]["finding_ids"] if root is not None else raw.get("finding_ids")
        result["finding_ids"] = _texts(ids, "outcome finding ids", empty=False)
        if set(result["finding_ids"]) - set(catalog[1]):
            raise ReportError("outcome names an unknown finding")
    elif "finding_ids" in raw:
        raise ReportError("only candidate outcomes bind a finding group")
    if kind == "verified":
        ids = result.get("finding_ids", [result["target"]["id"]])
        result["finding_sha256"] = (_finding_digest_map(raw.get("finding_sha256"), ids) if root is None
                                    else _finding_digests(catalog, ids))
        result["candidate_sha256"] = (_candidate_digest_map(raw.get("candidate_sha256"), catalog, [result["target"]]) if root is None
                                      else _check_candidate_digests(catalog, [result["target"]]))
    elif {"finding_sha256", "candidate_sha256"} & set(raw):
        raise ReportError("only verified outcomes bind proof contracts")
    if "source_identity" in raw:
        packet = _source_packet(raw["source_identity"], "outcome source")
        result["source_identity"] = _verify_source_packet(root, packet, _outcome_required_paths(state, result, catalog)) if root is not None else packet
    if "check_ids" in raw:
        if kind != "verified":
            raise ReportError("only verified outcomes reference checks")
        result["check_ids"] = _texts(raw["check_ids"], "outcome checks", empty=False)
        checks = {row["id"]: row for row in state["checks"]}
        checked_paths = set()
        for check_id in result["check_ids"]:
            check = checks.get(check_id)
            if check is None or check["exit_code"] != 0 or check["source_drift"] or result["target"] not in check["targets"]:
                raise ReportError("verified outcome requires a passing, drift-free check for its target")
            if result["target"]["kind"] == "candidate" and check["candidate_findings"].get(result["target"]["id"]) != sorted(result["finding_ids"]):
                raise ReportError("verification receipt candidate membership changed; run a relevant check")
            claims = _obj(check.get("finding_sha256"), "receipt finding claims")
            if any(claims.get(fid) != digest for fid, digest in result["finding_sha256"].items()):
                raise ReportError("verification receipt finding claim changed; run a relevant check")
            candidate_claims = _obj(check.get("candidate_sha256"), "receipt candidate claims")
            if result["target"]["kind"] == "candidate":
                if candidate_claims.get(result["target"]["id"]) != result["candidate_sha256"][result["target"]["id"]]:
                    raise ReportError("verification receipt candidate analysis changed; run a relevant check")
            elif root is not None:
                # Narrow proof stays useful for its finding, but cannot verify a revised group contract.
                result["candidate_sha256"] = {cid: digest for cid, digest in result["candidate_sha256"].items()
                                              if candidate_claims.get(cid) == digest}
            packet = result["source_identity"]
            if any(packet["fingerprints"].get(path) != fingerprint for path, fingerprint in check["source_identity"]["fingerprints"].items()):
                raise ReportError("verified outcome inputs do not match its receipt; run or carry forward the check")
            if root is not None and check["ownership_sha256"] != _check_ownership(state, check["targets"], catalog):
                raise ReportError("verified outcome ownership differs from its receipt")
            if root is not None:
                _check_log(root, check)
            checked_paths.update(check["source_identity"]["paths"])
        if root is not None and set(_outcome_required_paths(state, result, catalog)) - checked_paths:
            raise ReportError("verification receipts omit required bound source")
    if kind == "committed":
        reference = _text(raw.get("reference"), "commit reference")
        if not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", reference):
            raise ReportError("committed outcome requires a full Git commit ID")
        result["reference"] = reference
    elif kind == "deployed":
        result["reference"] = _text(raw.get("reference"), "deployed version or evidence reference")
        result["destination"] = _text(raw.get("destination"), "deployment destination")
    if kind not in {"committed", "deployed"} and ({"reference", "destination"} & set(raw)):
        raise ReportError("delivery references require a committed or deployed outcome")
    if kind == "committed" and "destination" in raw:
        raise ReportError("commit outcome cannot name a deployment destination")
    result["recorded_at"] = _text(raw.get("recorded_at"), "outcome time") if root is None else _now()
    return result


def _delivery(value: object, catalog: _Catalog) -> dict[str, Any]:
    raw = _obj(value, "delivery requirement")
    _strict(raw, {"target", "commit", "deployments", "reason"}, set(), "delivery requirement")
    if not isinstance(raw["commit"], bool):
        raise ReportError("delivery commit requirement must be boolean")
    return {"target": _target(raw["target"], catalog), "commit": raw["commit"],
            "deployments": _texts(raw["deployments"], "deployment destinations"), "reason": _text(raw["reason"], "delivery authority or reason")}


def _target_events(state: dict[str, Any], target: dict[str, str]) -> list[tuple[int, dict[str, Any]]]:
    return [(index, event) for index, event in enumerate(state["outcomes"])
            if event["target"] == target or (target["kind"] == "finding" and event["target"]["kind"] == "candidate" and target["id"] in event["finding_ids"])]


def _work_status(state: dict[str, Any], target: dict[str, str], *, catalog: _Catalog) -> dict[str, Any]:
    candidates, findings = catalog
    item = (candidates if target["kind"] == "candidate" else findings)[target["id"]]
    own_events = _target_events(state, target)
    relevant = dict(own_events)
    linked = []
    linked_work = []
    if target["kind"] == "candidate":
        for fid in item["record"]["finding_ids"]:
            relevant.update(_target_events(state, {"kind": "finding", "id": fid}))
            work = _work_status(state, {"kind": "finding", "id": fid}, catalog=catalog)
            linked_work.append(work)
            linked.append(work["status"])
    epoch = max((index for index, event in relevant.items() if event["type"] in {"implemented", "reopened"}), default=-1)
    current = [event for index, event in own_events if index >= epoch]
    decisions = [event for event in current if event["type"] in {"implemented", "verified", "deferred", "reopened"}]
    status = "historical" if item["historical"] else "open"
    if target["kind"] == "finding" and item["record"]["kind"] not in {"defect", "opportunity"}:
        status = item["record"]["kind"]
    if target["kind"] == "candidate" and item["record"]["state"] == "disproved":
        status = "disproved"
    group_changed = False
    proof_ids = []
    if decisions:
        decision = decisions[-1]
        status = "open" if decision["type"] == "reopened" else decision["type"]
        if decision["type"] == "verified":
            proof_ids = [decision["id"]]
        if status == "verified" and state.get("outcome_freshness", {}).get(decision["id"]) != "fresh":
            status = "verification changed"
        if decision["type"] == "verified" and target["kind"] == "candidate":
            group_changed = set(decision["finding_ids"]) != set(item["record"]["finding_ids"])
            if group_changed:
                status = "verification changed"
    if target["kind"] == "candidate" and (not decisions or status in {"open", "implemented", "verified", "deferred", "verification changed"}) and not group_changed:
        if linked and all(value == "verified" for value in linked):
            status = "verified"
            proof_ids = [identifier for work in linked_work for identifier in work["current_proof_outcome_ids"]]
            verified_paths = set()
            candidate_digest = _candidate_digests(catalog, [target["id"]])[target["id"]]
            for fid in item["record"]["finding_ids"]:
                decisions_for_finding = [event for _, event in _target_events(state, {"kind": "finding", "id": fid}) if event["type"] in {"implemented", "verified", "deferred", "reopened"}]
                proof = decisions_for_finding[-1]
                verified_paths.update(proof["source_identity"]["paths"])
                if proof["candidate_sha256"].get(target["id"]) != candidate_digest:
                    status = "verification changed"
            if set(_required_paths(state, item["record"])) - verified_paths:
                status = "verification changed"
        elif linked and all(value == "deferred" for value in linked):
            status = "deferred"
        elif relevant:
            status = next((value for value in ("open", "verification changed", "implemented") if value in linked), "open")
            proof_ids = [identifier for work in linked_work for identifier in work["current_proof_outcome_ids"]]
    requirement = next((row for row in state.get("delivery_requirements", []) if row["target"] == target), None)
    commits = [event["reference"] for event in current if event["type"] == "committed"]
    deployments = [event["destination"] for event in current if event["type"] == "deployed"]
    outcome_ids = [relevant[index]["id"] for index in sorted(relevant)]
    observed = [state["outcome_freshness"][identifier] for identifier in outcome_ids if identifier in state["outcome_freshness"]]
    # The active proof comes from the same decisions that established status. A
    # prior verification must not survive a later implementation or reopening.
    proof_ids = [identifier for identifier in outcome_ids if identifier in proof_ids] if status in {"verified", "verification changed"} else []
    historical_ids = [identifier for identifier in outcome_ids if identifier not in proof_ids]
    historical = [state["outcome_freshness"][identifier] for identifier in historical_ids if identifier in state["outcome_freshness"]]
    return {"status": status, "commit_pending": bool(requirement and requirement["commit"] and not commits),
            "deployment_pending": sorted(set(requirement["deployments"]) - set(deployments)) if requirement else [],
            "commits": commits, "deployments": deployments, "outcome_ids": outcome_ids,
            "outcome_freshness": "changed" if "changed" in observed else "fresh" if observed else "",
            "current_completion": status,
            "current_proof_freshness": "fresh" if status == "verified" else "changed" if status == "verification changed" else "",
            "current_proof_outcome_ids": proof_ids,
            "historical_outcome_ids": historical_ids,
            "historical_outcome_freshness": "changed" if "changed" in historical else "fresh" if historical else "",
            "implementation_epoch_outcome_id": relevant[epoch]["id"] if epoch >= 0 else ""}


def _current_scope(state: dict[str, Any], ids: Sequence[str]) -> set[str]:
    active = {sub["id"] for sub in state["subsystems"]}
    retired = {sub["id"]: sub for sub in state.get("retired_subsystems", [])}

    def resolve(sid: str, visited: set[str]) -> set[str]:
        if sid in active:
            return {sid}
        if sid not in retired or sid in visited:
            raise ReportError(f"unknown or cyclic retired subsystem: {sid}")
        result = set()
        for replacement in retired[sid]["retirement"]["replacement_ids"]:
            result |= resolve(replacement, visited | {sid})
        return result

    return set().union(*(resolve(sid, set()) for sid in ids))


def _required_paths(state: dict[str, Any], record: dict[str, Any]) -> list[str]:
    scope = set(record["affected_scope"]) | set(record.get("analysis", {}).get("affected_scope", []))
    owners = _current_scope(state, sorted(scope))
    return sorted({path for sub in state["subsystems"] if sub["id"] in owners for path in sub["owned_paths"]} |
                  set(record.get("analysis", {}).get("source_identity", {}).get("paths", [])))


def _outcome_required_paths(state: dict[str, Any], event: dict[str, Any], catalog: _Catalog) -> list[str]:
    candidates, findings = catalog
    target = event["target"]
    item = (candidates if target["kind"] == "candidate" else findings)[target["id"]]
    paths = set(_required_paths(state, item["record"]))
    for fid in event.get("finding_ids", item["record"].get("finding_ids", [])):
        paths.update(_required_paths(state, findings[fid]["record"]))
    return sorted(paths)


def _scope_observation(observation: dict[str, Any], packet: dict[str, Any], required_paths: Sequence[str]) -> dict[str, Any]:
    missing = set(required_paths) - set(packet["paths"])
    if not missing:
        return observation
    return {**observation, "freshness": "changed", "scope_changed": True,
            "changed_paths": sorted(set(observation["changed_paths"]) | missing)}


def _structure_observation(observation: dict[str, Any], owners: Sequence[str], since: int,
                           revisions: dict[int, tuple[dict[str, Any], dict[str, Any]]]) -> dict[str, Any]:
    later = sorted(index for index in revisions if index > since)
    if not later:
        return observation
    before, after = revisions[later[0]][0], revisions[later[-1]][1]
    changes = {}
    for sid in owners:
        prior, current = before.get(sid, {}), after.get(sid, {})
        fields = (set(prior) | set(current)) - {"id", "name", "state"}
        changed = sorted(field for field in fields if
                         (sorted(prior.get(field, [])) != sorted(current.get(field, [])) if field == "owned_paths"
                          else prior.get(field) != current.get(field)))
        if changed:
            changes[sid] = changed
    return {**observation, "freshness": "changed", "structure_changed": True, "structure_changes": changes} if changes else observation


def _candidate_observations(state: dict[str, Any], item: dict[str, Any], root: Path,
                            revisions: dict[int, tuple[dict[str, Any], dict[str, Any]]]) -> dict[str, Any]:
    if not item["historical"]:
        return state["candidate_source_changes"][item["record"]["id"]]
    packet = item["record"].get("analysis", {}).get("source_identity") or item["audit_source"]
    scoped = _scope_observation(_packet_observation(root, packet), packet, _required_paths(state, item["record"]))
    scope = set(item["record"]["affected_scope"]) | set(item["record"].get("analysis", {}).get("affected_scope", [])) | {item["origin"]}
    scoped = _structure_observation(scoped, sorted(scope | _current_scope(state, sorted(scope))), item["analysis_index"], revisions)
    audit = _structure_observation(_packet_observation(root, item["audit_source"]), [item["origin"]], item["audit_index"], revisions)
    return {"audit": audit, "analysis": scoped if "analysis" in item["record"] else None, "scope": scoped}


def _finding_scope_observation(state: dict[str, Any], item: dict[str, Any], observed: dict[str, Any],
                               revisions: dict[int, tuple[dict[str, Any], dict[str, Any]]]) -> dict[str, Any]:
    packet = item["audit_source"]
    scoped = _scope_observation(observed, packet, _required_paths(state, item["record"]))
    scope = set(item["record"]["affected_scope"]) | {item["origin"]}
    owners = scope | _current_scope(state, sorted(scope))
    return _structure_observation(scoped, sorted(owners), item["audit_index"], revisions)


def _finding_observations(state: dict[str, Any], item: dict[str, Any], root: Path,
                          revisions: dict[int, tuple[dict[str, Any], dict[str, Any]]]) -> dict[str, Any]:
    observed = _structure_observation(_packet_observation(root, item["audit_source"]), [item["origin"]], item["audit_index"], revisions)
    return {"audit": observed, "scope": _finding_scope_observation(state, item, observed, revisions)}


def _refresh_observation(state: dict[str, Any], root: Path) -> None:
    cache = {}
    sources = _SourceObservationCache(root)
    revisions = _reconciliation_revisions(state)
    audit_indices = {item["selection"]: index for index, item in enumerate(state["history"]) if item["operation"] == "audit"}

    def observe(packet: dict[str, Any]) -> dict[str, Any]:
        key = _canonical(packet)
        if key not in cache:
            cache[key] = _packet_observation(root, packet, sources=sources)
        return cache[key]

    state["source_changes"] = {sub["id"]: observe(sub.get("audit", {}).get("source_identity") or sub["map_source"]) for sub in state["subsystems"]}
    for sub in state["subsystems"]:
        if "audit" in sub:
            state["source_changes"][sub["id"]] = _structure_observation(state["source_changes"][sub["id"]], [sub["id"]], audit_indices.get(sub["id"], -1), revisions)
            scope_change = sorted(set(sub["owned_paths"]) ^ set(sub["audit_scope"]))
            if scope_change:
                change = dict(state["source_changes"][sub["id"]])
                change.update(freshness="changed", scope_changed=True, changed_paths=sorted(set(change["changed_paths"]) | set(scope_change)))
                state["source_changes"][sub["id"]] = change
    state["freshness"] = {
        sub["id"]: state["source_changes"][sub["id"]]["freshness"]
        for sub in state["subsystems"]
    }
    state["candidate_source_changes"], state["candidate_freshness"] = {}, {}
    catalog = _catalog(state)
    candidates, findings = catalog
    for sub in state["subsystems"]:
        for candidate in sub.get("audit", {}).get("candidates", []):
            item = candidates[candidate["id"]]
            packet = candidate.get("analysis", {}).get("source_identity") or item["audit_source"]
            scoped = _scope_observation(observe(packet), packet, _required_paths(state, candidate))
            scope = set(candidate["affected_scope"]) | set(candidate.get("analysis", {}).get("affected_scope", []))
            owners = scope | _current_scope(state, sorted(scope))
            since = item["analysis_index"]
            scoped = _structure_observation(scoped, sorted(owners), since, revisions)
            audit = _structure_observation(observe(item["audit_source"]), [sub["id"]], item["audit_index"], revisions)
            state["candidate_source_changes"][candidate["id"]] = {"audit": audit, "analysis": scoped if "analysis" in candidate else None, "scope": scoped}
            state["candidate_freshness"][candidate["id"]] = "changed" if audit["freshness"] == "changed" else scoped["freshness"]
    state["outcome_source_changes"] = {}
    checks = {row["id"]: row for row in state["checks"]}
    log_validity = {}
    for event in state["outcomes"]:
        if "source_identity" not in event:
            continue
        packet = event["source_identity"]
        observation = _scope_observation(observe(packet), packet, _outcome_required_paths(state, event, catalog))
        if event["type"] == "verified":
            current = _finding_digests(catalog, sorted(event["finding_sha256"]))
            changed = sorted(fid for fid, digest in event["finding_sha256"].items() if current[fid] != digest)
            if changed:
                observation = {**observation, "freshness": "changed", "changed_findings": changed}
            if event["target"]["kind"] == "candidate":
                current = _candidate_digests(catalog, sorted(event["candidate_sha256"]))
                changed = sorted(cid for cid, digest in event["candidate_sha256"].items() if current[cid] != digest)
                if changed:
                    observation = {**observation, "freshness": "changed", "changed_candidates": changed}
            changed_checks = []
            for check_id in event.get("check_ids", []):
                check = checks[check_id]
                key = (check["log"]["path"], check["log"]["sha256"])
                if key not in log_validity:
                    try:
                        _check_log(root, check)
                    except ReportError:
                        log_validity[key] = False
                    else:
                        log_validity[key] = True
                if not log_validity[key]:
                    changed_checks.append(check_id)
            if changed_checks:
                error = "; ".join(filter(None, [observation.get("error"), "verification log missing or changed"]))
                observation = {**observation, "freshness": "changed", "changed_checks": changed_checks, "error": error}
        state["outcome_source_changes"][event["id"]] = observation
    state["outcome_freshness"] = {eid: observation["freshness"] for eid, observation in state["outcome_source_changes"].items()}
    state["finding_source_changes"] = {}
    for fid, item in findings.items():
        observed = _structure_observation(observe(item["audit_source"]), [item["origin"]], item["audit_index"], revisions)
        state["finding_source_changes"][fid] = {"audit": observed, "scope": _finding_scope_observation(state, item, observed, revisions)}
    gap_indices = {identifier: index for index, entry in enumerate(state["history"]) if entry["operation"] == "gap"
                   for identifier in entry["gap_ids"]}
    state["gap_source_changes"] = {}
    for row in state["gap_dispositions"]:
        target, packet = row["target"], row["source_identity"]
        scope = findings[target["id"]]["record"]["affected_scope"] if target["kind"] == "finding" else [target["subsystem_id"]]
        current = _current_scope(state, scope)
        required = sorted({p for sub in state["subsystems"] if sub["id"] in current for p in sub["owned_paths"]})
        observation = _scope_observation(observe(packet), packet, required)
        state["gap_source_changes"][row["id"]] = _structure_observation(
            observation, sorted(set(scope) | current), gap_indices.get(row["id"], -1), revisions)
    state["map_drift"] = _map_drift(state, root)
    state["observed_at"] = _now()


def _list(values: Sequence[str], empty: str = "None recorded") -> str:
    return "<ul class=\"compact\">" + "".join(f"<li>{escape(v)}</li>" for v in values) + "</ul>" if values else f'<span class="muted">{escape(empty)}</span>'


def _count_text(count: int, noun: str) -> str:
    return f"{count} {noun}{'' if count == 1 else 's'}"


def _badge(value: str, label: str | None = None, *, tone: str = "neutral") -> str:
    cls = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return f'<span class="badge {escape(cls)} tone-{tone}" data-tone="{tone}">{escape(label or value)}</span>'


def _input_badge(freshness: str, owner: str = "Evidence") -> str:
    label = f"{owner} inputs changed" if freshness == "changed" else f"{owner} inputs unchanged"
    if freshness == "changed":
        label = {"Audit": "Needs reassessment", "Outcome": "Earlier work evidence changed"}.get(owner, label)
    return _badge(freshness, label, tone="warning" if freshness == "changed" else "neutral")


def _state_row(label: str, content: str) -> str:
    return f'<div class="state-row"><span class="state-label">{escape(label)}</span><div class="badges">{content}</div></div>'


def _work_tone(work: dict[str, Any], kind: str = "") -> str:
    if work["status"] == "verified":
        return "success"
    if work["status"] in {"implemented", "verification changed"}:
        return "warning"
    if work["status"] == "open" and kind == "defect":
        return "danger"
    return "neutral"


def _subsystem_view(state: dict[str, Any], sub: dict[str, Any], *, catalog: _Catalog,
                    gap_rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Present coverage, related work, and source observations as separate dimensions."""
    audit = sub.get("audit")
    missing = len(_LENSES) - len(audit["lenses"]) if audit else len(_LENSES)
    progress = "partial" if audit and missing else "recorded" if audit else "not-audited"
    label = {"partial": "Partially inspected", "recorded": "Audited", "not-audited": "Not audited"}[progress]
    if audit and state["freshness"][sub["id"]] == "changed":
        label = "Audited previously"
    candidates, findings = catalog
    related = {kind: [item for item in records.values() if not item["historical"] and
                     sub["id"] in _current_scope(state, item["record"]["affected_scope"] + item["record"].get("analysis", {}).get("affected_scope", []))]
               for kind, records in (("candidate", candidates), ("finding", findings))}
    work = {kind: [_work_status(state, {"kind": kind, "id": item["record"]["id"]}, catalog=catalog) for item in items]
            for kind, items in related.items()}
    counts = {status: sum(row["status"] == status for row in work["finding"])
              for status in ("open", "implemented", "verified", "deferred", "verification changed")}
    gaps = [row for row in gap_rows if
            (row["target"]["kind"] == "lens" and row["target"]["subsystem_id"] == sub["id"]) or
            (row["target"]["kind"] == "finding" and sub["id"] in _current_scope(state, findings[row["target"]["id"]]["record"]["affected_scope"]))]
    counts["gaps"] = sum(map(_needs_gap_review, gaps))
    all_work = work["candidate"] + work["finding"]
    counts["delivery"] = sum(bool(row["commit_pending"] or row["deployment_pending"]) for row in all_work)
    coverage = "Not inspected"
    if audit:
        counts_by_lens = {status: sum(row["state"] == status for row in audit["lenses"]) for status in _LENS_STATES}
        coverage = " · ".join(f"{count} {label}" for count, label in
                              ((counts_by_lens["complete"], "inspected"), (counts_by_lens["not applicable"], "not applicable"),
                               (counts_by_lens["evidence gap"], "evidence gap" if counts_by_lens["evidence gap"] == 1 else "evidence gaps"), (missing, "uninspected")) if count)
    return {"progress": progress, "label": label, "affected_candidates": len(related["candidate"]), "coverage": coverage, "counts": counts,
            "work_states": sorted({row["status"] for row in all_work}),
            "outcome_freshness": "changed" if any(row["outcome_freshness"] == "changed" for row in all_work) else "",
            "analysis_states": sorted({item["record"]["state"] for item in related["candidate"]}),
            "outstanding": any(_outstanding(row) for row in all_work) or bool(counts["gaps"]),
            "delivery_pending": bool(counts["delivery"])}


def _live_systemic_findings(state: dict[str, Any]) -> list[dict[str, Any]]:
    active = {sub["id"] for sub in state["subsystems"]}
    return [finding for finding in state["systemic_findings"] if finding["origin_subsystem_id"] in active]


def _systemic_counts(state: dict[str, Any]) -> dict[str, int]:
    counts = {sub["id"]: 0 for sub in state["subsystems"]}
    for finding in _live_systemic_findings(state):
        for sid in _current_scope(state, finding["affected_scope"]):
            counts[sid] += 1
    return counts


def _map_columns(subsystems: Sequence[dict[str, Any]]) -> list[list[str]]:
    """Place callers before their dependencies. Keep map order for ties and break cycles locally."""
    outgoing = {s["id"]: [d["id"] for d in s["dependencies"]] for s in subsystems}
    incoming = dict.fromkeys(outgoing, 0)
    for targets in outgoing.values():
        for target in targets:
            incoming[target] += 1
    isolated = [sid for sid in outgoing if not incoming[sid] and not outgoing[sid]]
    for sid in isolated:
        del incoming[sid]
    columns = []
    while incoming:
        ready = [sid for sid, count in incoming.items() if not count]
        if not ready:
            ready = [min(incoming, key=incoming.get)]
        columns.append(ready)
        for sid in ready:
            del incoming[sid]
            for target in outgoing[sid]:
                if target in incoming:
                    incoming[target] -= 1
    # An unconnected inventory should still fill the canvas instead of one long column.
    for sid in isolated:
        if len(columns) < 3:
            columns.append([])
        min(columns, key=len).append(sid)
    return columns


def _architecture_svg(state: dict[str, Any], views: dict[str, dict[str, Any]] | None = None) -> str:
    if views is None:
        catalog = _catalog(state)
        gaps = _gap_rows(state, catalog)
        views = {sub["id"]: _subsystem_view(state, sub, catalog=catalog, gap_rows=gaps) for sub in state["subsystems"]}
    systemic_counts = _systemic_counts(state)
    systems = {s["id"]: s["name"] for s in state["systems"]}
    subs = {s["id"]: s for s in state["subsystems"]}
    columns = _map_columns(state["subsystems"])
    names = {sid: _display_title(state, "subsystem", sid, sub["name"]) for sid, sub in subs.items()}
    lines = {sid: textwrap.wrap(name, width=22) for sid, name in names.items()}
    w, h = 232, 72 + 19 * max((len(label) for label in lines.values()), default=1)
    dx, dy = w + 100, h + 28
    longest = max(map(len, columns), default=1)
    width = max(1, len(columns)) * dx - 100 + 76
    height = longest * dy + 48
    positions = {sid: (38 + i * dx, 38 + (longest - len(column)) * dy // 2 + j * dy)
                 for i, column in enumerate(columns) for j, sid in enumerate(column)}
    edges, nodes = [], []
    for sid, (x, y) in positions.items():
        sub, view = subs[sid], views[sid]
        audit = sub.get("audit")
        for dep in sub["dependencies"]:
            target = dep["id"]
            tx, ty = positions[target]
            start, end = y + h // 2, ty + h // 2
            # Use a clear outer lane for back edges and jumps over intermediate columns.
            if tx == x + dx:
                mid = (x + w + tx) // 2
                path = f'M{x+w},{start} C{mid},{start} {mid},{end} {tx-2},{end}'
            else:
                lane = 10 + len(edges) % 5 * 5
                turn = -10 if tx <= x else 10
                path = (f'M{x+w},{start} q24,0 24,-18 V{lane+10} q0,-10 {turn},-10'
                        f' H{tx-24-turn} q{turn},0 {turn},10 V{end-18} Q{tx-24},{end} {tx-2},{end}')
            label = f'{names[sid]} → {names[target]} · ' + " ".join(dep["evidence"])
            edges.append(f'<path class="edge" data-from="{escape(sid)}" data-to="{escape(target)}" d="{path}" marker-end="url(#arrow)"><title>{escape(label)}</title></path>')

        systemic = systemic_counts[sid]
        meta = []
        if audit:
            meta = [_count_text(len(audit["findings"]) + systemic, "finding"), _count_text(len(audit["candidates"]), "candidate")]
        elif systemic:
            meta = [_count_text(systemic, "systemic finding")]
        lenses = {row["class"]: row["state"] for row in audit["lenses"]} if audit else {}
        status = "changed" if state["freshness"][sid] == "changed" else view["progress"]
        if status != "changed" and "evidence gap" in lenses.values():
            status = "gap"
        label = {"recorded": "Audited", "partial": "Partial", "gap": "Evidence gap",
                 "changed": "Reassess" if audit else "Map changed", "not-audited": "Not started"}[status]
        title = " · ".join([names[sid], systems[sub["system_id"]], label, view["coverage"], *meta])
        segments = "".join(
            f'<rect class="tick {lenses.get(lens, "missing").replace(" ", "-")}" x="{134+i*14}" y="{h-19}" width="11" height="5" rx="2">'
            f'<title>{lens.title()} · {"Inputs changed" if status == "changed" else lenses.get(lens, "not inspected")}</title></rect>'
            for i, lens in enumerate(_LENSES))
        heading = "".join(f'<text class="name" x="15" y="{43+19*i}">{escape(line)}</text>' for i, line in enumerate(lines[sid]))
        group = systems[sub["system_id"]]
        if len(group) > 27:
            group = group[:26].rstrip() + "…"
        nodes.append(f'''<a href="#subsystem-{escape(sid)}" data-map-node="{escape(sid)}" aria-label="{escape(title, quote=True)}">
<g class="node {status}" transform="translate({x} {y})"><title>{escape(title)}</title>
<rect class="tile" width="{w}" height="{h}" rx="12"/>
<text class="system-name" x="15" y="21">{escape(group)}</text>{heading}
<circle class="signal" cx="19" cy="{h-17}" r="4"/><text class="meta" x="29" y="{h-13}">{label}</text>{segments}</g></a>''')
    markers = "".join(f'<marker id="{marker}" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z"/></marker>'
                      for marker in ("arrow", "to-arrow", "from-arrow"))
    return (f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="group" aria-label="Subsystem dependency map">'
            f'<defs>{markers}</defs>{"".join(edges)}{"".join(nodes)}</svg>')


def _kv(values: Sequence[tuple[str, object]]) -> str:
    return "".join(f'<dt>{escape(label)}</dt><dd>{_list(value) if isinstance(value, list) else escape(str(value))}</dd>'
                   for label, value in values if value)


def _finding_links(ids: Sequence[str]) -> str:
    return ", ".join(f'<a href="#finding-{escape(fid, quote=True)}">{escape(fid)}</a>' for fid in ids)


def _finding_html(x: dict[str, Any], run_id: str, work: dict[str, Any] | None = None, observation: dict[str, Any] | None = None, title: str | None = None, gap: dict[str, Any] | None = None, origin: str = "", links: str = "") -> str:
    extras = "".join(
        f"<dt>{escape(k.replace('_',' ').title())}</dt><dd>{escape(x[k])}</dd>"
        for k in ("severity","scenario","missing_evidence","boundary_reason","reentry","protected_constraint","ceiling","revisit_trigger")
        if k in x
    )
    title = title or x["title"]
    search = " ".join([x["id"], title, x["title"], x["kind"], x["primary_class"], x["impact"], x["direction"], *x["affected_scope"]])
    details = _kv([("Causal owner", x["causal_owner"]), ("Affected", ", ".join(x["affected_scope"])), ("Direction", x["direction"]), ("Confidence", x["confidence"])])
    evidence = _kv([("Expectation", x["expectation"]), ("Locations", x["locations"]), ("Evidence", x["evidence"]), ("Proof", x["proof"])]) + extras
    freshness = observation["freshness"] if observation else "fresh"
    command = f"$audit-codebase inspect finding {x['id']} in atlas run {run_id}"
    warning = '<p class="stale-warning">Finding evidence or affected ownership changed. Inspect changed inputs before reusing this judgment.</p>' if freshness == "changed" else ""
    tone = _gap_tone(gap) if gap else _work_tone(work, x["kind"]) if work else "neutral"
    badges = _state_row("Type", _badge(x["kind"], x["kind"].capitalize()) + _badge(x["primary_class"]))
    badges += _state_row("Evidence", _input_badge(freshness, "Finding") + (_changed_outcome_badge(work) if work else ""))
    if gap:
        badges += _state_row("Gap", _gap_badge(gap))
    elif work:
        badges += _state_row("Work", _work_badges(work, x["kind"]))
    return f'''<article class="card finding tone-{tone}" data-filter-card data-entity="finding" data-discovered="{origin}" data-state="{escape(x["kind"])}" data-kind="{escape(x["kind"])}" data-freshness="{escape(freshness)}" {_work_attributes(work, gap) if work else ''} data-gap-status="{gap['disposition'] if gap else ''}" data-search="{escape(search,quote=True)}" id="finding-{escape(x["id"])}"><h3>{escape(title)}</h3><p class="record-id">Finding <code>{escape(x["id"])}</code> · {links}</p>{badges}<p class="muted">Affects: {escape(", ".join(x["affected_scope"]))}</p><details><summary>Finding details</summary><div class="details-body">{warning}<p>{escape(x["impact"])}</p><dl class="kv">{details}</dl></div></details><details class="evidence"><summary>Evidence and proof</summary><dl class="kv">{evidence}</dl></details><div class="command"><button class="copy" data-copy="{escape(command, quote=True)}">Copy inspect command</button></div></article>'''


def _diagram_svg(diagram: dict[str, Any], label: str, marker: str) -> str:
    labels = {node["id"]: textwrap.wrap(node["label"], width=22) for node in diagram["nodes"]}
    edge_labels = [textwrap.wrap(edge["label"], width=28) for edge in diagram["edges"]]
    lanes = []
    cursor = 20
    for lines in edge_labels:
        lanes.append(cursor)
        cursor += max(28, 16 * len(lines) + 12)
    node_y = max(74, cursor + 24)
    node_height = max(60, 24 + 18 * max(len(lines) for lines in labels.values()))
    width = max(340, 30 + 210 * len(diagram["nodes"]))
    height = node_y + node_height + 26
    positions = {node["id"]: 30 + index * 210 for index, node in enumerate(diagram["nodes"])}
    parts = []
    for edge, lines, lane in zip(diagram["edges"], edge_labels, lanes):
        start, end = positions[edge["from"]] + 90, positions[edge["to"]] + 90
        if start == end:
            start, end = start - 35, end + 35
        middle = (start + end) // 2
        peak = lane + max(0, len(lines) - 1) * 16 + 8
        control_y = round((peak - node_y * .25) / .75)
        parts.append(
            f'<path d="M{start},{node_y} C{start},{control_y} {end},{control_y} {end},{node_y}" fill="none" '
            f'stroke="#67e8f9" marker-end="url(#{marker})"><title>{escape(edge["label"])}</title></path>'
        )
        for row, line in enumerate(lines):
            parts.append(f'<text x="{middle}" y="{lane+row*16}" text-anchor="middle">{escape(line)}</text>')
    for node in diagram["nodes"]:
        x = positions[node["id"]]
        parts.append(f'<rect x="{x}" y="{node_y}" width="180" height="{node_height}" rx="10"/>')
        for row, line in enumerate(labels[node["id"]]):
            parts.append(f'<text x="{x+90}" y="{node_y+24+row*18}" text-anchor="middle">{escape(line)}</text>')
    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{escape(label, quote=True)}">'
        f'<title>{escape(label)}</title><defs><marker id="{marker}" markerWidth="8" markerHeight="8" '
        'refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#67e8f9"/></marker></defs>'
        + "".join(parts) + '</svg>'
    )


def _comparison_html(comparison: dict[str, Any], candidate_id: str) -> str:
    caption = comparison["caption"]
    before = _diagram_svg(comparison["before"], f'Before: {caption}', f'{candidate_id}-before-arrow')
    after = _diagram_svg(comparison["after"], f'Proposed: {caption}', f'{candidate_id}-after-arrow')
    return (
        f'<figure class="comparison"><figcaption>{escape(caption)}</figcaption><div class="compare">'
        f'<div><h4>Before</h4><div class="diagram">{before}</div></div>'
        f'<div><h4>Proposed</h4><div class="diagram">{after}</div></div></div></figure>'
    )


def _work_attributes(work: dict[str, Any], gap: dict[str, Any] | None = None) -> str:
    status = escape(work["status"], quote=True)
    delivery = bool(work["commit_pending"] or work["deployment_pending"])
    outstanding = _outstanding(work) or bool(gap and (gap["disposition"] in {"open", "narrowed"} or (gap.get("source_changes") or {}).get("freshness") == "changed"))
    return f'data-work-status="{status}" data-work-states="{status}" data-outcome-freshness="{work.get("outcome_freshness", "")}" data-outstanding="{str(outstanding).lower()}" data-delivery-pending="{str(delivery).lower()}"'


def _changed_outcome_badge(work: dict[str, Any]) -> str:
    return _input_badge("changed", "Outcome") if work.get("outcome_freshness") == "changed" else ""


def _gap_tone(row: dict[str, Any]) -> str:
    if (row.get("source_changes") or {}).get("freshness") == "changed":
        return "warning"
    return "success" if row["disposition"] == "closed" else "neutral" if row["disposition"] == "deferred" else "warning"


def _gap_badge(row: dict[str, Any]) -> str:
    label = "Gap " + row["disposition"]
    if (row.get("source_changes") or {}).get("freshness") == "changed":
        label += " · inputs changed"
    return _badge(row["disposition"], label, tone=_gap_tone(row))


def _work_badges(work: dict[str, Any], kind: str = "") -> str:
    labels = {"open": "Open", "implemented": "Implemented · needs verification", "verified": "Fix verified", "deferred": "Deferred",
              "verification changed": "Previously verified · fix verification may need refreshing", "historical": "Outcome unrecorded", "disproved": "Proposal disproved",
              "gap": "Evidence gap", "retained complexity": "Retained · no fix proposed"}
    badges = _badge(work["status"], labels.get(work["status"], work["status"]), tone=_work_tone(work, kind))
    if work["commits"]:
        badges += _badge("committed", "Committed")
    if work["commit_pending"]:
        badges += _badge("changed", "Commit pending", tone="warning")
    if work["deployments"]:
        badges += _badge("deployed", "Deployed: " + ", ".join(work["deployments"]))
    if work["deployment_pending"]:
        badges += _badge("changed", "Deployment pending: " + ", ".join(work["deployment_pending"]), tone="warning")
    return badges


def _candidate_commands(x: dict[str, Any], run_id: str, freshness: str, work: dict[str, Any]) -> tuple[str, str]:
    changed = freshness == "changed"
    command = (
        f"$audit-codebase inspect candidate {x['id']} in atlas run {run_id}"
        if changed or work["status"] in {"implemented", "verification changed", "verified", "deferred", "historical", "disproved"}
        else f"$audit-codebase analyze candidate {x['id']} in atlas run {run_id}"
    )
    next_action = ""
    if not changed and x["state"] == "analyzed" and work["status"] == "open":
        next_action = (
            f"Use analyzed audit candidate {x['id']} from atlas run {run_id}. "
            "Help me choose the appropriate next owner among direct implementation, "
            "$codebase-design, $prototype, or $ticketing. Do not start the next workflow yet."
        )
    elif not changed and x["state"] == "blocked" and work["status"] == "open":
        next_action = (
            f"Use blocked audit candidate {x['id']} from atlas run {run_id}. "
            "Help me resolve the exact blocker without starting implementation."
        )
    return command, next_action


def _candidate_html(x: dict[str, Any], run_id: str, freshness: str, audit_id: str, audit_freshness: str, work: dict[str, Any], title: str | None = None) -> str:
    analysis = x.get("analysis")
    changed = freshness == "changed"
    audit_changed = audit_freshness == "changed"
    freshness_cause = "audit" if audit_changed else "analysis" if changed else "none"
    title = title or x["title"]
    search = " ".join([x["id"], title, x["title"], x["primary_class"], x["strength"], x["problem"], x["direction"], *x["affected_scope"]])
    analysis_html = ""
    if analysis:
        options = "".join(
            f'<article class="option"><h5>{escape(o["name"])}</h5><p>{escape(o["description"])}</p>'
            f'<strong>Trade-offs</strong>{_list(o["tradeoffs"])}</article>' for o in analysis["options"]
        )
        heading = "Prior analysis" if changed else "Analysis details"
        analysis_details = _kv([("Cause", analysis["cause"]), ("Recommendation", analysis["recommendation"]),
                                ("Trade-offs", analysis["tradeoffs"]), ("Proof", analysis["proof"]),
                                ("Evidence limits", analysis["evidence_limits"]), ("Blocking question", analysis["question"])])
        analysis_html = f'<details class="analysis"><summary>{heading}</summary><div class="details-body"><p>{escape(analysis["summary"])}</p><dl class="kv">{analysis_details}</dl><div class="option-grid">{options}</div></div></details>'
    command, next_action = _candidate_commands(x, run_id, freshness, work)
    command_label = "Copy inspect command" if " inspect candidate " in command else "Copy analyze command"
    next_button = (
        f'<button class="copy" data-copy="{escape(next_action, quote=True)}">Copy next-action handoff</button>'
        if next_action else ""
    )
    evidence_owner = "Audit" if audit_changed or not analysis else "Analysis"
    freshness_badge = _input_badge(freshness, evidence_owner) + _changed_outcome_badge(work)
    comparison = (analysis or {}).get("comparison") or x.get("comparison")
    visual = _comparison_html(comparison, x["id"]) if comparison else ""
    analysis_labels = {"presented": "Not analyzed", "analyzed": "Analysis recorded", "blocked": "Analysis blocked", "disproved": "Proposal disproved"}
    state_badge = _badge(x["state"], analysis_labels[x["state"]], tone="warning" if x["state"] == "blocked" else "info" if x["state"] == "analyzed" else "neutral")
    problem = f'<div><h4>Additional context</h4><p>{escape(x["problem"])}</p></div>' if x["problem"] else ""
    details = _kv([("Affects", ", ".join(x["affected_scope"])), ("Risks", x["risks"]), ("Required proof", x["required_proof"])])
    evidence = f'<details class="evidence"><summary>Additional evidence</summary>{_list(x["evidence"])}</details>' if x["evidence"] else ""
    return f'''<article class="card candidate" data-filter-card data-entity="candidate" data-state="{escape(x["state"])}" data-analysis-states="{escape(x["state"])}"
data-freshness="{freshness}" data-freshness-cause="{freshness_cause}" {_work_attributes(work)} data-search="{escape(search, quote=True)}" id="candidate-{escape(x["id"])}">
<div class="candidate-heading"><h3>{escape(title)}</h3><div class="strength">{_badge(x["strength"], "Strength: " + x["strength"].title())}</div></div>
<p class="record-id">Candidate <code>{escape(x["id"])}</code> · {escape(x["primary_class"])}</p>
{_state_row("Analysis", state_badge)}{_state_row("Evidence", freshness_badge)}{_state_row("Work", _work_badges(work))}
<p class="muted">Affects: {escape(", ".join(x["affected_scope"]))}</p><p>Findings: {_finding_links(x["finding_ids"])}</p><details class="proposal"><summary>Proposal details</summary><div class="compare candidate-direction">{problem}
<div><h4>Direction</h4><p>{escape(x["direction"])}</p><p class="muted">{escape(x["benefit"])}</p></div></div>
{visual}<dl class="kv">{details}</dl>{evidence}</details>{analysis_html}
<div class="command"><button class="copy" data-copy="{escape(command, quote=True)}">{command_label}</button>{next_button}</div></article>'''


def _coverage_counts(state: dict[str, Any]) -> dict[str, dict[str, int]]:
    coverage = {}
    for lens in _LENSES:
        counts = {name: 0 for name in ("complete", "not applicable", "evidence gap", "not inspected", "changed", "not audited")}
        for sub in state["subsystems"]:
            if "audit" not in sub:
                status = "not audited"
            elif state["freshness"][sub["id"]] == "changed":
                status = "changed"
            else:
                status = next((row["state"] for row in sub["audit"]["lenses"] if row["class"] == lens), "not inspected")
            counts[status] += 1
        coverage[lens] = counts
    return coverage


def _coverage_rows(coverage: dict[str, dict[str, int]]) -> list[str]:
    rows = []
    for lens, counts in coverage.items():
        total = sum(counts.values())
        resolved = counts["complete"] + counts["not applicable"]
        names = {"complete": "inspected", "changed": "inputs changed", "not applicable": "not applicable", "evidence gap": "evidence gaps", "not inspected": "uninspected", "not audited": "not audited"}
        detail = " · ".join(_count_text(count, "evidence gap") if name == "evidence gap" else f'{count} {names[name]}' for name, count in counts.items() if count)
        segments = "".join(
            f'<span class="{name.replace(" ", "-")}" style="width:{count*100/total if total else 0:.2f}%" '
            f'title="{count} {names[name]}"></span>' for name, count in counts.items()
        )
        attributes = " ".join(f'data-{name.replace(" ", "-")}="{count}"' for name, count in counts.items())
        rows.append(
            f'<div class="coverage-row" data-lens="{lens}" data-total="{total}" {attributes}>'
            f'<span>{escape(lens.title())}</span><div><div class="bar" role="img" '
            f'aria-label="{escape(detail, quote=True)}">{segments}</div>'
            f'<div class="coverage-detail">{escape(detail)}</div></div>'
            f'<span title="Inputs unchanged; inspected or not applicable / all mapped subsystems">{resolved}/{total}</span></div>'
        )
    return rows


def _maintenance_html(state: dict[str, Any], catalog: _Catalog) -> str:
    def changed_inputs(observation: dict[str, Any]) -> str:
        metadata = [f"{sid}: {', '.join(fields)} changed" for sid, fields in sorted(observation.get("structure_changes", {}).items())]
        return _list(observation["changed_paths"] + metadata)

    candidates, findings = catalog
    drift = state["map_drift"]
    warnings = []
    if drift["needs_reconcile"]:
        warnings.append(f'<div class="panel stale-warning"><strong>Ownership reconciliation needed</strong><p>{len(drift["unowned_paths"])} unowned tracked paths; {len(drift["missing_owned_paths"])} removed owned paths.</p>{_list((drift["unowned_paths"] + drift["missing_owned_paths"])[:20])}</div>')
    changes = []
    for sid, observation in state["source_changes"].items():
        if observation["freshness"] == "changed":
            changes.append(f'<li><a href="#subsystem-{escape(sid)}">{escape(sid)}</a>: changed inputs{changed_inputs(observation)}{escape(observation.get("error", ""))}</li>')
    for cid, observations in state["candidate_source_changes"].items():
        scoped = observations["scope"]
        if scoped["freshness"] == "changed":
            changes.append(f'<li><a href="#candidate-{escape(cid)}">{escape(cid)}</a>: candidate inputs or affected scope changed{changed_inputs(scoped)}{escape(scoped.get("error", ""))}</li>')
    for eid, observation in state["outcome_source_changes"].items():
        if observation["freshness"] == "changed":
            changes.append(f'<li><a href="#outcome-{escape(eid)}">{escape(eid)}</a>: outcome inputs, proof contract, or evidence changed{_list(observation["changed_paths"] + observation.get("changed_findings", []) + observation.get("changed_candidates", []) + observation.get("changed_checks", []))}{escape(observation.get("error", ""))}</li>')
    for fid, item in findings.items():
        if item["historical"]:
            continue
        observation = state["finding_source_changes"][fid]["scope"]
        if observation["freshness"] == "changed":
            changes.append(f'<li><a href="#finding-{escape(fid)}">{escape(fid)}</a>: finding inputs or affected scope changed{changed_inputs(observation)}{escape(observation.get("error", ""))}</li>')
    if changes:
        warnings.append('<details class="panel"><summary>Changed inputs and ownership</summary><ul class="compact">' + "".join(changes) + '</ul></details>')
    targets = {(_event["target"]["kind"], _event["target"]["id"]) for _event in state["outcomes"] + state["delivery_requirements"]}
    cards = []
    for kind, identifier in sorted(targets):
        target = {"kind": kind, "id": identifier}
        work = _work_status(state, target, catalog=catalog)
        entry = (candidates if kind == "candidate" else findings)[identifier]
        events = []
        applicable_ids = set(work["outcome_ids"])
        for event in state["outcomes"]:
            if event["id"] not in applicable_ids:
                continue
            basis = event.get("source_identity", {}).get("sha256", "")
            reference = event.get("reference", "")
            anchor = f' id="outcome-{escape(event["id"])}"' if event["target"] == target else ""
            origin = "" if anchor else f'<p class="muted"><a href="#outcome-{escape(event["id"])}">Recorded for {escape(event["target"]["kind"])} <code>{escape(event["target"]["id"])}</code></a></p>'
            events.append(f'<li{anchor}><strong>{escape(event["type"])}</strong>: {escape(event["summary"])}{origin}{_list(event["evidence"])}<code>{escape(reference)}</code>' + (f'<p class="muted">Observed source <code>{escape(basis)}</code> · {escape(state["outcome_freshness"][event["id"]])}</p>' if basis else "") + '</li>')
        freshness = work["outcome_freshness"]
        evidence_badge = _state_row("Evidence", _input_badge(freshness, "Outcome")) if freshness else ""
        cards.append(f'<article class="card" id="work-{kind}-{escape(identifier)}" data-filter-card data-entity="outcome" data-state="outcome" data-freshness="{freshness}" {_work_attributes(work)} data-search="{escape(identifier + " " + entry["record"]["title"] + " " + _display_title(state, kind, identifier, entry["record"]["title"]), quote=True)}"><h3>{escape(_display_title(state, kind, identifier, entry["record"]["title"]))}</h3><p class="record-id">{kind.capitalize()} <code>{escape(identifier)}</code></p>{_state_row("Work", _work_badges(work, entry["record"].get("kind", "")))}{evidence_badge}<details><summary>Outcome evidence</summary><ul class="compact">{"".join(events)}</ul></details></article>')
    preview = "".join(f'<li>{escape(record["environment"])} / {escape(record["capability"])}: {escape("pending · rendering unobserved" if record["state"] == "pending" else record["state"])} — {escape(record["reason"])}' + (f'<p>Visually checked report revision <code>{escape(record["report_sha256"])}</code></p>' if record["state"] == "verified" else "") + '</li>' for record in state["preview"])
    archived = []
    for kind, records in (("candidate", candidates), ("finding", findings)):
        for identifier, entry in sorted(records.items()):
            if not entry["historical"]:
                continue
            work = _work_status(state, {"kind": kind, "id": identifier}, catalog=catalog)
            command = f"$audit-codebase inspect {kind} {identifier} in atlas run {state['run_id']}"
            archived.append(f'<article class="card" id="{kind}-{escape(identifier)}" data-filter-card data-entity="historical" data-state="historical" data-kind="{escape(entry["record"].get("kind", ""))}" {_work_attributes(work)} data-search="{escape(identifier + " " + entry["record"]["title"] + " " + _display_title(state, kind, identifier, entry["record"]["title"]), quote=True)}"><h3>{escape(_display_title(state, kind, identifier, entry["record"]["title"]))}</h3><p>Historical {kind} <code>{escape(identifier)}</code> · Original owner <code>{escape(entry["origin"])}</code></p>{_state_row("Work", _work_badges(work, entry["record"].get("kind", "")))}<div class="command"><button class="copy" data-copy="{escape(command, quote=True)}">Copy inspect command</button></div></article>')
    history = '<details class="panel"><summary>Historical candidates and findings</summary><div class="grid">' + "".join(archived) + '</div></details>' if archived else ""
    return '<section class="section" id="outcomes"><div class="section-head"><h2>Verification history and delivery</h2></div>' + "".join(warnings) + '<div class="grid">' + ("".join(cards) or '<div class="panel muted">No work outcomes recorded.</div>') + '</div>' + history + '<details class="panel"><summary>Preview capability and visual verification</summary>' + (_list([]) if not preview else '<ul class="compact">' + preview + '</ul>') + '<p>Static report checks do not establish visual verification.</p></details></section>'


_ICONS = {
    "overview": "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
    "architecture": "M9 3h6v5H9z M3 16h6v5H3z M15 16h6v5h-6z M12 8v4 M6 16v-4h12v4",
    "subsystems": "M12 2 2 7.5 12 13 22 7.5Z M2 12l10 5.5L22 12 M2 16.5 12 22l10-5.5",
    "audits": "M8 5H5v16h14V5h-3 M9 3h6v4H9z M8 14l3 3 5-6",
    "findings": "M12 3 2 21h20Z M12 10v4 M12 17.5v.1",
    "candidates": "M9 18c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9Z M10 21h4",
    "outcomes": "M21 12a9 9 0 1 1-9-9 9 9 0 0 1 9 9 M8 12l3 3 5-6",
    "gaps": "M21 12a9 9 0 1 1-9-9 9 9 0 0 1 9 9 M9 9a3 3 0 1 1 4 3q-1 .5-1 2 M12 17v.1",
    "evidence": "M5 3h9l5 5v13H5z M14 3v6h5 M9 13h6 M9 17h5",
    "history": "M3 4v6h6 M3 10a9 9 0 1 1 2 8 M12 7v5l3 2",
    "changes": "M20 4v6h-6 M4 20v-6h6 M20 10a8 8 0 0 0-15-2 M4 14a8 8 0 0 0 15 2",
    "commit": "M2 12h5 M17 12h5 M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0",
    "calendar": "M4 5h16v16H4z M8 3v4 M16 3v4 M4 10h16",
    "expand": "M9 3H3v6 M15 3h6v6 M3 15v6h6 M15 21h6v-6",
    "fit": "M9 3H3v6 M15 3h6v6 M3 15v6h6 M15 21h6v-6 M9 9h6v6H9z",
    "theme": "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M12 3v18a9 9 0 0 1 0-18",
}


def _icon(name: str) -> str:
    return f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="{_ICONS[name]}"/></svg>'


def _needs_gap_review(row: dict[str, Any]) -> bool:
    return row["disposition"] in {"open", "narrowed"} or (row.get("source_changes") or {}).get("freshness") == "changed"


def _dashboard(state: dict[str, Any], catalog: _Catalog, gaps: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Count active findings once at discovery. Affected owners are a separate projection."""
    rows = {}
    systems = {s["id"]: s["name"] for s in state["systems"]}
    for sub in state["subsystems"]:
        sid = sub["id"]
        rows[sid] = dict(system=systems[sub["system_id"]], name=_display_title(state, "subsystem", sid, sub["name"]),
                         audited="audit" in sub, reassess="audit" in sub and state["freshness"][sid] == "changed",
                         discovered=[], affected=[], pending=[], verified=[], recheck=[], deferred=[], open=[],
                         defects=0, opportunities=0)
    work = {}
    for fid, item in catalog[1].items():
        if item["historical"]:
            continue
        row = rows[item["origin"]]
        row["discovered"].append(fid)
        record = item["record"]
        for sid in _current_scope(state, record["affected_scope"]):
            rows[sid]["affected"].append(fid)
        work[fid] = _work_status(state, {"kind": "finding", "id": fid}, catalog=catalog)
        if record["kind"] not in {"defect", "opportunity"}:
            continue
        row["defects" if record["kind"] == "defect" else "opportunities"] += 1
        status = work[fid]["status"]
        row[status if status in {"verified", "deferred"} else "pending"].append(fid)
        if status == "open":
            row["open"].append(fid)
        if status == "verification changed":
            row["recheck"].append(fid)
    for row in rows.values():
        row["related"] = sorted(set(row["affected"]) - set(row["discovered"]))
    order = list(dict.fromkeys(event["selection"] for event in reversed(state["history"])
                               if event["operation"] == "audit" and event["selection"] in rows))
    focus = next((sid for sid in order if rows[sid]["pending"]), order[0] if order else None)
    counts = {key: sum(len(row[key]) for row in rows.values()) for key in ("pending", "verified", "recheck", "deferred")}
    counts.update(subsystems=len(rows), audited=sum(row["audited"] for row in rows.values()),
                  reassess=sum(row["reassess"] for row in rows.values()), gaps=sum(map(_needs_gap_review, gaps)))
    return dict(rows=rows, work=work, counts=counts, focus=focus, latest=order[0] if order else None)


def _fix_command(state: dict[str, Any], dashboard: dict[str, Any]) -> str:
    sid = dashboard["focus"]
    ids = dashboard["rows"][sid]["open"] if sid else []
    if not ids:
        return ""
    return (f"$audit-codebase In atlas run {state['run_id']}, review the open findings discovered in subsystem {sid} "
            f"({', '.join(ids)}). Recheck current evidence and scope first. Fix and verify only these findings "
            "that remain open and valid. Record results and blockers in the atlas. Do not commit, push or deploy.")


def _sidebar(run: str, systems: str, counts: dict[str, int]) -> str:
    items = []
    for section, links in (
        ("Overview", [("overview", "overview", "Dashboard"), ("subsystems", "subsystems", "Subsystem progress"),
                      ("architecture", "architecture", "Architecture")]),
        ("Work", [("pending", "findings", "Pending findings"), ("verified", "outcomes", "Verified findings"),
                  ("reassess", "changes", "Needs reassessment"), ("gaps", "gaps", "Evidence gaps")]),
        ("History", [("history", "history", "Audit history"), ("outcomes", "audits", "Verification history"),
                     ("evidence", "evidence", "Provenance")]),
    ):
        items.append(f'<span class="nav-label">{section}</span>')
        for key, icon, label in links:
            count = f'<span class="nav-count">{counts[key]}</span>' if key in counts else ""
            items.append(f'<a href="#{key}">{_icon(icon)}<span>{label}</span>{count}</a>')
    return f'''<aside class="sidebar"><div class="brand"><span>{_icon("subsystems")}</span>Audit atlas</div>
<button hidden id="sections-toggle" aria-controls="sections" aria-expanded="false">Sections</button>
<nav id="sections" aria-label="Report sections">{"".join(items)}</nav>
<details class="system-nav"><summary>Systems</summary><nav aria-label="Systems">{systems}</nav></details>
<div class="minor">Atlas run<code>{escape(run)}</code></div></aside>'''


def _overview(state: dict[str, Any], dashboard: dict[str, Any]) -> str:
    counts = dashboard["counts"]
    audited, total = counts["audited"], counts["subsystems"]
    pending, verified = counts["pending"], counts["verified"]
    checks = []
    for name, icon, label, value, size, destination, detail in (
        ("audited", "subsystems", "Subsystems audited", audited, total, "subsystems",
         f'<a href="#unaudited">{total-audited} never audited</a>'),
        ("verified", "outcomes", "Findings verified", verified, verified + pending + counts["deferred"], "verified",
         f'<a href="#pending">{pending} pending</a>' + (f' · {counts["recheck"]} previously verified' if counts["recheck"] else "")
         + (f' · {counts["deferred"]} deferred' if counts["deferred"] else "")),
        ("fresh", "changes", "Audit evidence current", audited - counts["reassess"], audited, "coverage",
         f'<a href="#reassess">{counts["reassess"]} need{"s" if counts["reassess"] == 1 else ""} reassessment</a>'),
    ):
        percent = round(value * 100 / size) if size else 0
        checks.append(f'''<div class="meter {name}" data-progress="{name}" data-value="{value}" data-size="{size}">
<a href="#{destination}">{_icon(icon)}{label}</a><div class="reading"><strong>{value}</strong> / {size}<b>{f"{percent}%" if size else "—"}</b></div>
<div class="track"><i style="width:{percent}%"></i></div><div class="metric-note">{detail}</div></div>''')
    drift = ('<p class="stale-warning">The map no longer covers the tracked files. '
             '<a href="#outcomes">Review ownership changes</a></p>' if state["map_drift"]["needs_reconcile"] else "")
    return f'<div class="meters" aria-label="Audit progress">{"".join(checks)}</div>{drift}'


def _next_steps(state: dict[str, Any], dashboard: dict[str, Any]) -> str:
    rows, sid, counts = dashboard["rows"], dashboard["focus"], dashboard["counts"]
    sections = []
    if sid:
        row = rows[sid]
        label = "Latest audit" if sid == dashboard["latest"] else "Latest audit with pending findings"
        detail = " · ".join([_count_text(row["defects"], "defect"),
                             f'{row["opportunities"]} ' + ("opportunity" if row["opportunities"] == 1 else "opportunities"),
                             f'{len(row["pending"])} pending', f'{len(row["verified"])} verified'])
        action = f'<a class="primary" href="#review-{sid}">Review findings</a>' if row["discovered"] else f'<a href="#audit-{sid}">Review audit</a>'
        command = _fix_command(state, dashboard)
        if command:
            action += f'<button class="copy" data-copy="{escape(command, quote=True)}">Copy fix-all command</button>'
        sections.append(f'<div><small>{label} · {escape(row["system"])}</small><h3>{escape(row["name"])}</h3><p>{detail}</p><div class="actions">{action}</div></div>')
    next_id = next((key for key, row in rows.items() if not row["audited"]), None)
    if next_id:
        command = f"$audit-codebase audit subsystem {next_id} in atlas run {state['run_id']}"
        sections.append(f'<div><small>Next unaudited subsystem · {escape(rows[next_id]["system"])}</small><h3><a href="#subsystem-{next_id}">{escape(rows[next_id]["name"])}</a></h3>'
                        f'<div class="actions"><button class="copy" data-copy="{escape(command, quote=True)}">Copy audit command</button></div></div>')
    elif counts["reassess"] or counts["gaps"]:
        sections.append('<div><small>Follow-up</small><h3>All subsystems audited</h3><div class="actions">' +
                        ('<a href="#reassess">Reassess changed inputs</a>' if counts["reassess"] else "") +
                        ('<a href="#gaps">Review evidence gaps</a>' if counts["gaps"] else "") + '</div></div>')
    return f'''<section class="continue panel"><div class="section-head"><h2>Continue your audit</h2>
<a class="gap-link" href="#gaps">{_icon("gaps")}{_count_text(counts["gaps"], "unresolved evidence gap")}</a></div>
<div class="next-actions">{"".join(sections)}</div></section>'''


def _change_context(state: dict[str, Any], sid: str, row: dict[str, Any]) -> str:
    """Compare observed files to recorded work without inferring intent from overlap."""
    if not row["reassess"]:
        return ""
    paths = set(state["source_changes"][sid]["changed_paths"])
    if not paths:
        return '<p class="stale-warning">Review changes to ownership or audit evidence.</p>'
    related = set(row["discovered"] + row["affected"])
    snapshots = {}
    last_audit = max((i for i, h in enumerate(state["history"]) if h["operation"] == "audit" and h["selection"] == sid), default=-1)
    after = {eid for h in state["history"][last_audit + 1:] for eid in h.get("outcome_ids", [])}
    for event in state["outcomes"]:
        if event["id"] not in after or event["type"] not in {"implemented", "verified"} or related.isdisjoint(event.get("finding_ids", [event["target"]["id"]])):
            continue
        observation = state["outcome_source_changes"][event["id"]]
        if observation.get("error"):
            continue
        for path in paths.intersection(event["source_identity"]["paths"]):
            snapshots[path] = (event["id"], path in observation["changed_paths"])
    details = []
    for path in sorted(paths):
        note = "No linked fix snapshot"
        if path in snapshots:
            eid, later = snapshots[path]
            label = "Changed since" if later else "Matches"
            note = f'{label} <a href="#outcome-{eid}">recorded fix evidence</a>'
        details.append(f'<li><code>{escape(path)}</code> · {note}</li>')
    return '<details><summary>Changes since audit</summary><p>File comparisons show timing. They cannot establish the reason for a change.</p><ul class="compact">' + "".join(details) + '</ul></details>'


def _progress_row(sub: dict[str, Any], system: str, row: dict[str, Any], view: dict[str, Any], detail: str) -> str:
    sid = sub["id"]
    verified, pending = len(row["verified"]), len(row["pending"])
    audit = "Not started" if not row["audited"] else "Audited · partial" if view["progress"] == "partial" else "Audited"
    fixes = []
    if pending:
        fixes.append(_badge("pending", f"{pending} pending", tone="danger" if row["open"] else "warning"))
    if verified:
        fixes.append(_badge("verified", f"{verified} verified", tone="success"))
    if row["deferred"]:
        fixes.append(_badge("deferred", f'{len(row["deferred"])} deferred'))
    follow = []
    if row["reassess"]:
        follow.append("Reassess")
    if row["recheck"]:
        follow.append(f'{len(row["recheck"])} previously verified · recheck')
    if view["counts"]["gaps"]:
        follow.append(_count_text(view["counts"]["gaps"], "gap"))
    if row["related"]:
        follow.append(_count_text(len(row["related"]), "related finding"))
    if view["delivery_pending"]:
        follow.append("Delivery pending")
    if not row["audited"]:
        follow.append("Audit")
    elif row["open"]:
        follow.append("Review fixes")
    elif pending and not row["recheck"]:
        follow.append("Verify fixes")
    elif view["progress"] == "partial":
        follow.append("Review coverage")
    return f'''<tbody data-progress-row="{sid}" data-name="{escape(row["name"], quote=True)}" data-audit="{int(row["audited"])}"
 data-fixes="{pending}" data-verified="{verified}" data-follow="{escape(" · ".join(follow))}">
<tr class="synopsis"><th scope="row"><button class="disclose" aria-expanded="true" aria-controls="detail-{sid}">
<span>{escape(row["name"])}<small>{escape(system)}</small></span></button></th>
<td><span class="audit-state"><i class="dot {'info' if row["audited"] else 'neutral'}"></i>{audit}</span></td>
<td><div class="badges">{"".join(fixes) or "—"}</div></td>
<td><a class="follow" href="#subsystem-{sid}">{" · ".join(follow) or "View details"}</a></td></tr>
<tr id="detail-{sid}" class="expanded-row"><td colspan="4">{detail}</td></tr></tbody>'''


def _activity(state: dict[str, Any], dashboard: dict[str, Any], catalog: _Catalog) -> str:
    events = {event["id"]: event for event in state["outcomes"]}
    rows = dashboard["rows"]
    # Bind each audit to its own original findings, even after appends or replacement.
    discovered = {}
    bindings = [state["source_bindings"]] + [h["superseded"]["source_bindings"] for h in state["history"]
                                             if "audit" in h.get("superseded", {})]
    for group in bindings:
        for key, binding in group.items():
            if key.startswith("finding:"):
                discovered.setdefault(binding["history_index"], set()).add(key)
    items = []
    seen = set()
    for index, entry in reversed(list(enumerate(state["history"]))):
        op, selection = entry["operation"], entry["selection"]
        target = f"record-{index}"
        if op in {"audit", "append"}:
            name = rows[selection]["name"] if selection in rows else selection
            if selection in rows and rows[selection]["audited"] and selection not in seen and op == "audit":
                target = f"audit-{selection}"
            if op == "audit":
                seen.add(selection)
            label = ("Audited " if op == "audit" else "Added findings to ") + name
            label += " · " + _count_text(len(discovered.get(index, ())), "finding")
            items.append((index, "audits", label, target))
        elif op == "outcome":
            groups = []
            for eid in entry.get("outcome_ids", []):
                event = events[eid]
                if not groups or groups[-1][0]["type"] != event["type"]:
                    groups.append([])
                groups[-1].append(event)
            for group in reversed(groups):
                kind = group[0]["type"]
                targets = [e["target"] for e in group]
                origins = dict.fromkeys((catalog[1] if t["kind"] == "finding" else catalog[0])[t["id"]]["origin"] for t in targets)
                names = ", ".join(rows[key]["name"] if key in rows else key for key in origins)
                verb = {"verified": "Fix verification", "committed": "Git commit", "deployed": "Deployment"}.get(kind, kind.title())
                label = f'{verb} · {names} · {_count_text(len(group), "record")}'
                if len(group) == 1:
                    label += " · " + group[0]["summary"]
                items.append((index, "commit" if kind in {"committed", "deployed"} else "outcomes", label,
                              "outcome-" + group[0]["id"] if len(group) == 1 else f"events-{index}"))
            if entry.get("delivery_requirements"):
                items.append((index, "commit", "Delivery requirements updated", target))
        elif op in {"map", "reconcile", "analyze", "gap", "check"}:
            label = {"map": "Mapped repository", "reconcile": "Updated ownership", "analyze": "Analyzed improvement",
                     "gap": "Updated evidence gaps", "check": "Recorded check"}[op]
            items.append((index, "history", label + (" · " + selection if selection != "repository" else ""), target))
    return "".join(f'<li>{_icon(icon)}<a href="#{target}">{escape(label)}</a><a href="#record-{index}" class="muted">#{index+1}</a></li>'
                   for index, icon, label, target in items)


def _map_panel(state: dict[str, Any], views: dict[str, dict[str, Any]]) -> str:
    subs = state["subsystems"]
    options = "".join(f'<option value="{escape(sub["id"])}">{escape(_display_title(state, "subsystem", sub["id"], sub["name"]))} ({escape(sub["id"])})</option>'
                      for sub in subs)
    connections = sum(len(sub["dependencies"]) for sub in subs)
    return f'''<section class="section panel architecture" id="architecture" aria-label="Architecture map">
<div class="section-head"><div><h2>Architecture map</h2>
<p>{_count_text(len(subs), "subsystem")} · {_count_text(connections, "connection")}</p></div>
<div class="map-actions" hidden><select id="map-select" aria-label="Focus subsystem"><option value="">All subsystems</option>{options}</select></div>
<div class="map-tools" hidden><button id="zoom-out" aria-label="Zoom out">−</button>
<button id="zoom-reset" aria-label="Reset zoom" title="Reset zoom">100%</button><button id="zoom-in" aria-label="Zoom in">+</button>
<button id="map-fit" aria-label="Fit entire map" title="Fit entire map">{_icon("fit")}</button></div>
<button hidden id="expand-map" aria-label="Expand map" title="Expand map" aria-pressed="false">{_icon("expand")}</button></div>
<div class="canvas"><div class="map-scroll" tabindex="0" role="region" aria-label="Scrollable architecture map">{_architecture_svg(state, views)}</div></div>
<div class="map-footer"><div class="legend"><span><i class="dot info"></i>Audited</span><span><i class="dot partial"></i>Partial</span>
<span><i class="dot warning"></i>Changed or gap</span><span><i class="dot neutral"></i>Not audited</span></div>
<span>Arrows point to dependencies. Select a subsystem to trace connections.</span></div>
<div id="connections" aria-live="polite" hidden>
<div class="focus-heading"><a id="map-open"></a><button class="quiet-button" id="clear-map">Clear selection</button></div>
<div class="neighbors"><div><b>Used by</b><div id="map-in"></div></div><div><b>Depends on</b><div id="map-out"></div></div></div>
</div></section>'''


def _render(state: dict[str, Any]) -> bytes:
    # Match dictionary order after embedded-state decoding; preserve list order.
    state = json.loads(_canonical(state))
    identity, subsystems = state["observation_identity"], state["subsystems"]
    audited = [sub for sub in subsystems if "audit" in sub]
    systemic = _live_systemic_findings(state)
    findings = [x for sub in audited for x in sub["audit"]["findings"]] + systemic
    candidates = [x for sub in audited for x in sub["audit"]["candidates"]]
    candidate_owners = {x["id"]: sub["id"] for sub in audited for x in sub["audit"]["candidates"]}
    catalog = _catalog(state)
    gaps = _gap_rows(state, catalog)
    views = {sub["id"]: _subsystem_view(state, sub, catalog=catalog, gap_rows=gaps) for sub in subsystems}
    dashboard = _dashboard(state, catalog, gaps)
    finding_gaps = {row["target"]["id"]: row for row in gaps if row["target"]["kind"] == "finding"}
    work_by_candidate = {x["id"]: _work_status(state, {"kind": "candidate", "id": x["id"]}, catalog=catalog) for x in candidates}
    candidate_work = work_by_candidate.values()
    changed = sum(state["freshness"][sub["id"]] == "changed" for sub in subsystems)
    outstanding = sum(_outstanding(work) for work in candidate_work)
    metrics = [
        ("Exploration", [("Subsystems", len(subsystems)), ("With audit records", len(audited)),
                         ("Not audited", len(subsystems) - len(audited)),
                         ("Subsystem inputs changed", changed)]),
        ("Recorded findings", [(label, sum(x["kind"] == kind for x in findings)) for kind, label in
                               (("defect", "Defects"), ("opportunity", "Opportunities"), ("retained complexity", "Retained complexity"), ("gap", "Finding gaps"))]),
        ("Proposed fixes", [("Improvements", len(candidates)), ("Pending improvements", outstanding),
                            ("Candidates verified", sum(work["status"] == "verified" for work in candidate_work)), ("Candidates deferred", sum(work["status"] == "deferred" for work in candidate_work))])]
    metric_html = "".join(f'<div class="metric-group"><h2>{escape(title)}</h2><div class="metrics">' +
                          "".join(f'<div class="metric"><strong>{count}</strong><span>{escape(label)}</span></div>' for label, count in rows) + '</div></div>'
                          for title, rows in metrics)
    coverage = _coverage_counts(state)
    resolved = sum(c["complete"] + c["not applicable"] for c in coverage.values())
    quick_summary = _overview(state, dashboard) + _next_steps(state, dashboard)
    legend = '<div class="legend" aria-label="Status color meanings"><span><i class="dot info"></i>Inspection / analysis</span><span><i class="dot success"></i>Verified / gap closed</span><span><i class="dot warning"></i>Needs attention</span><span><i class="dot danger"></i>Open defect / failed check</span><span><i class="dot neutral"></i>Other states</span></div>'
    cards = []
    systems = {system["id"]: system["name"] for system in state["systems"]}
    by_system = {sid: [] for sid in systems}
    for sub in subsystems:
        by_system[sub["system_id"]].append(sub["id"])
    for sub in subsystems:
        audit, view = sub.get("audit"), views[sub["id"]]
        sid = sub["id"]
        row = dashboard["rows"][sid]
        fc = len(row["discovered"])
        cc = len(audit["candidates"]) if audit else 0
        fresh = state["freshness"][sub["id"]]
        deps = [d["id"] for d in sub["dependencies"]]
        title = row["name"]
        search = " ".join([sub["id"], title, sub["name"], sub["purpose"], sub["ownership"], sub["system_id"], systems[sub["system_id"]], *deps])
        command = f"$audit-codebase audit subsystem {sub['id']} in atlas run {state['run_id']}"
        dep_detail = "".join(f'<li><a href="#subsystem-{escape(d["id"])}">{escape(d["id"])}</a>: {escape("; ".join(d["evidence"]))}</li>' for d in sub["dependencies"]) or '<li class="muted">None recorded</li>'
        counts = view["counts"]
        work_summary = " · ".join(f'{count} {label}' for count, label in
                                 ((counts["open"], "open finding" if counts["open"] == 1 else "open findings"), (counts["implemented"], "awaiting verification"),
                                  (counts["verified"], "verified finding" if counts["verified"] == 1 else "verified findings"), (counts["deferred"], "deferred finding" if counts["deferred"] == 1 else "deferred findings"),
                                  (counts["verification changed"], "verification inputs changed"), (counts["gaps"], "unresolved gap" if counts["gaps"] == 1 else "unresolved gaps")) if count)
        work_summary = work_summary or ("No related fix or gap work recorded" if not audit else "No related fix or gap work outstanding")
        if view["delivery_pending"]:
            work_summary += " · requested delivery pending"
        badges = _state_row("Audit", _badge(view["progress"], view["label"], tone="info" if audit else "neutral"))
        badges += _state_row("Evidence", _input_badge(fresh, "Audit" if audit else "Map") + _changed_outcome_badge(view))
        attributes = f'data-audit-status="{view["progress"]}" data-work-states="{escape("|".join(view["work_states"]))}" data-outcome-freshness="{view["outcome_freshness"]}" data-analysis-states="{escape("|".join(view["analysis_states"]))}" data-outstanding="{str(view["outstanding"]).lower()}" data-delivery-pending="{str(view["delivery_pending"]).lower()}"'
        proposals = ", ".join(f'<a href="#candidate-{c["id"]}">{escape(_display_title(state, "candidate", c["id"], c["title"]))}</a>'
                              for c in sub.get("audit", {}).get("candidates", []))
        change_context = _change_context(state, sid, row)
        fixes = " · ".join(f'{len(row[k])} {label}' for k, label in (("verified", "verified"), ("pending", "pending"),
                            ("recheck", "previously verified, need rechecking"), ("deferred", "deferred")) if row[k])
        card = f'''<article class="card" id="subsystem-{escape(sub["id"])}" data-filter-card data-entity="subsystem" data-state="{sub["state"]}" data-freshness="{fresh}" {attributes} data-search="{escape(search, quote=True)}">
<h3>{escape(title)}</h3><p class="record-id">Subsystem <code>{escape(sub["id"])}</code> · {escape(sub["system_id"])}</p>{badges}
<dl class="kv"><dt>{'Prior coverage' if fresh == 'changed' and audit else 'Coverage'}</dt><dd>{escape(view["coverage"])}</dd>
<dt>Findings discovered here</dt><dd>{_count_text(fc, "finding")} · {"1 proposed fix" if cc == 1 else f"{cc} proposed fixes"}<br>{escape(fixes)}</dd>
<dt>Findings affecting this subsystem</dt><dd>{_count_text(len(row["affected"]), "finding")} · {_count_text(view["affected_candidates"], "candidate")}<br>{escape(work_summary)}<br>{_finding_links(row["affected"])}</dd>
{f'<dt>Proposed fixes</dt><dd>{proposals}</dd>' if proposals else ""}</dl>{change_context}
<details><summary>Purpose and ownership</summary><div class="details-body"><p>{escape(sub["purpose"])}</p><dl class="kv"><dt>Ownership</dt><dd>{escape(sub["ownership"])}</dd><dt>Dependencies</dt><dd>{escape(", ".join(deps)) if deps else '<span class="muted">None</span>'}</dd></dl></div></details>
<details class="evidence"><summary>Architecture evidence</summary><dl class="kv"><dt>Authority</dt><dd>{_list(sub["authority"])}</dd><dt>Callers</dt><dd>{_list(sub["callers"])}</dd><dt>Dependencies</dt><dd><ul class="compact">{dep_detail}</ul></dd><dt>Interfaces</dt><dd>{_list(sub["interfaces"])}</dd><dt>Proof seams</dt><dd>{_list(sub["proof_seams"])}</dd><dt>Owned paths</dt><dd>{_list(sub["owned_paths"])}</dd><dt>Exclusions</dt><dd>{_list(sub["exclusions"])}</dd></dl></details>
<div class="command"><button class="copy" data-copy="{escape(command, quote=True)}">Copy audit command</button>
<a href="#architecture" data-locate="{escape(sub["id"])}">{_icon("architecture")}Show on map</a>{f'<a href="#audit-{escape(sub["id"])}">View audit</a>' if audit else ""}</div></article>'''
        record = ""
        if audit:
            trace = audit["source_trace"]
            by_lens = {row["class"]: row for row in audit["lenses"]}
            rows = []
            for lens in _LENSES:
                assessment = by_lens.get(lens, {"state": "not inspected", "reason": "", "evidence": [], "finding_ids": []})
                label = "Inspected" if assessment["state"] == "complete" else assessment["state"].capitalize()
                tone = "info" if assessment["state"] == "complete" else "warning" if assessment["state"] == "evidence gap" else "neutral"
                rows.append(f'<tr><td>{escape(lens.title())}</td><td>{_badge(assessment["state"], label, tone=tone)}</td><td>{escape(assessment["reason"])}</td><td>{_list(assessment["evidence"]) if assessment["evidence"] else ""}{_finding_links(assessment["finding_ids"])}</td></tr>')
            table = '<div class="table-scroll"><table class="lens-table"><caption>Recorded coverage</caption><thead><tr><th>Lens</th><th>Coverage</th><th>Reason</th><th>Evidence</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>'
            trace_detail = _kv([(key.replace("_", " ").title(), value) for key, value in trace.items() if key != "summary"] + [("Evidence limits", audit["evidence_limits"])])
            detail = f'<details class="evidence"><summary>Source trace</summary><dl class="kv">{trace_detail}</dl></details>' if trace_detail else ""
            recommendation = f'<p><strong>Audit recommendation:</strong> {escape(audit["recommendation"])}</p>' if audit["recommendation"] else ""
            record = f'''<details class="panel audit-record" id="audit-{escape(sub["id"])}"><summary>{escape(title)}<span class="badges">{_badge("audited", view["label"], tone="info")}{_input_badge(fresh, "Audit")}</span></summary><div class="details-body"><p>{escape(trace["summary"])}</p>{table}{detail}{recommendation}</div></details>'''
        review = f'<a href="#review-{sid}">Review findings discovered here ({fc})</a>' if fc else ""
        cards.append(_progress_row(sub, systems[sub["system_id"]], row, view, card + review + record))
    table_headers = "".join(f'<th scope="col"><button data-sort="{key}">{label}</button></th>'
                            for key, label in (("name", "Subsystem"), ("audit", "Audit"), ("fixes", "Fixes"), ("follow", "Follow-up")))
    progress_table = f'<table class="progress-table" aria-label="Subsystem progress"><thead><tr>{table_headers}</tr></thead>{"".join(cards)}</table>'
    candidates = sorted(candidates, key=lambda x: ({"strong": 0, "worth exploring": 1, "speculative": 2}[x["strength"]], x["title"]))
    candidate_html = "".join(_candidate_html(x, state["run_id"], state["candidate_freshness"][x["id"]], candidate_owners[x["id"]], state["candidate_source_changes"][x["id"]]["audit"]["freshness"], work_by_candidate[x["id"]], _display_title(state, "candidate", x["id"], x["title"])) for x in candidates)
    finding_cards = []
    for x in findings:
        fid = x["id"]
        work = dashboard["work"][fid]
        origin = catalog[1][fid]["origin"]
        links = f'<a href="#subsystem-{origin}">{escape(dashboard["rows"][origin]["name"])}</a>'
        if work["outcome_ids"]:
            links += f' · <a href="#outcome-{work["outcome_ids"][-1]}">Work evidence</a>'
        finding_cards.append(_finding_html(x, state["run_id"], work, state["finding_source_changes"][fid]["scope"],
                                           _display_title(state, "finding", fid, x["title"]), finding_gaps.get(fid), origin, links))
    finding_html = "".join(finding_cards)
    excluded = "".join(f'<li><code>{escape(x["path"])}</code>: {escape(x["reason"])}</li>' for x in state["excluded"]) or '<li class="muted">None</li>'
    records = []
    for index, entry in enumerate(state["history"]):
        links = ""
        if entry.get("outcome_ids"):
            links = " · ".join(f'<a href="#outcome-{eid}">{escape(eid)}</a>' for eid in entry["outcome_ids"])
            links = f'<div id="events-{index}">{links}</div>'
        records.append(f'<li><details id="record-{index}" data-history-index="{index}"><summary>{escape(entry["operation"])} · {escape(entry["selection"])}</summary>{links}<pre class="history-record"></pre></details></li>')
    history = "".join(records)
    maintenance = _maintenance_html(state, catalog) + _progress_html(state, gaps)
    nav_systems = "".join(f'<a href="#system-{sid}">{escape(name)}</a>' for sid, name in systems.items())
    system_links = "".join(f'<span id="system-{sid}"><b>{escape(name)}</b> ' +
                           ", ".join(f'<a href="#subsystem-{key}">{escape(dashboard["rows"][key]["name"])}</a>' for key in by_system[sid]) +
                           '</span>' for sid, name in systems.items())
    raw = _canonical(_pack_state(state))
    embedded = raw.decode().replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    toolbar = '''<div class="toolbar"><label class="search-control" for="search">Search<input id="search" type="search" placeholder="Name, ID, or purpose..."></label>
<label for="entity-filter">Show<select id="entity-filter"><option value="all">All card types</option><option value="subsystem">Subsystems</option><option value="finding">Findings</option><option value="candidate">Candidates</option><option value="outcome">Outcomes</option><option value="gap">Evidence gaps</option><option value="historical">Historical records</option></select></label>
<label for="state-filter">Filter<select id="state-filter"><option value="all">All states</option>
<optgroup label="Audit coverage"><option value="audit:not-audited">Not audited</option><option value="audit:partial">Partially inspected</option><option value="audit:recorded">All dimensions assessed</option><option value="map:changed">Subsystem inputs changed</option><option value="reassess">Needs reassessment</option><option value="pending">Pending findings</option></optgroup>
<optgroup label="Candidate analysis"><option value="analysis:presented">Not analyzed</option><option value="analysis:analyzed">Analysis recorded</option><option value="analysis:blocked">Analysis blocked</option><option value="analysis:disproved">Proposal disproved</option></optgroup>
<optgroup label="Work and delivery"><option value="outstanding">Work outstanding</option><option value="work:open">Open work</option><option value="work:implemented">Implemented · needs verification</option><option value="work:verified">Fix verified</option><option value="work:verification changed">Fix verification may need refreshing</option><option value="work:deferred">Deferred</option><option value="delivery">Requested delivery pending</option></optgroup>
<optgroup label="Evidence"><option value="inputs:changed">Inputs changed</option><option value="gap:open">Gap open</option><option value="gap:narrowed">Gap narrowed</option><option value="gap:closed">Gap closed</option><option value="gap:deferred">Gap deferred</option></optgroup>
<optgroup label="Finding type"><option value="kind:defect">Defect</option><option value="kind:opportunity">Opportunity</option><option value="kind:retained complexity">Retained complexity</option><option value="kind:gap">Evidence gap finding</option></optgroup></select></label></div>
<div class="filter-context"><p id="filter-count" class="filter-count" role="status" aria-live="polite"></p><button type="button" id="reset-filters" class="quiet-button" hidden>Reset filters</button></div>
<p id="empty-filter" class="empty-filter" hidden>No matching records. Try another search or reset the filters.</p>'''
    html = f'''<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="audit-codebase-report-version" content="{REPORT_VERSION}"><title>{escape(state["title"])}</title><style>{_STYLE}</style></head><body>
<div class="shell">{_sidebar(state["run_id"], nav_systems, dashboard["counts"])}
<main class="content"><header class="hero" id="overview"><div><h1>{escape(state["title"])}</h1>
<div class="hero-meta"><span>{_icon("commit")}<code title="Commit {escape(identity["commit"])} · Tree {escape(identity["tree"])}">{escape(identity["commit"][:12])}</code></span>
<span>{_icon("calendar")}Observed <time datetime="{escape(state["observed_at"], quote=True)}">{escape(state["observed_at"][:10])}</time></span></div></div>
<button hidden id="theme" aria-label="Toggle dark mode" title="Toggle color theme">{_icon("theme")}</button></header>
<nav class="views" aria-label="Views"><a href="#overview">{_icon("overview")}Dashboard</a><a href="#architecture">{_icon("architecture")}Architecture</a></nav>
{quick_summary}
<details class="panel overview-details" id="coverage" data-resolved="{resolved}" data-total="{len(subsystems)*len(coverage)}"><summary>Detailed audit coverage · {resolved} / {len(subsystems)*len(coverage)} current dimensions</summary>
<p class="muted">Each audit counts once per mapped subsystem, even with partial coverage. Fixes count unique defects and opportunities by discovery. Pending includes fixes awaiting verification and previously verified fixes whose proof has changed. Deferred findings remain in the total. Evidence freshness compares audited subsystems with their saved inputs.</p>
<p class="muted">Each mapped subsystem has six audit dimensions. Coverage counts current inspections and dimensions marked not applicable. Changed inputs and recorded gaps stay uncovered until reassessed.</p>
{"".join(_coverage_rows(coverage))}<div class="overview-grid">{metric_html}</div>{legend}</details>
{_map_panel(state, views)}
<section class="section" id="subsystems"><div class="section-head" id="reassess"><h2 id="unaudited">Subsystem progress</h2>
<div class="shortcuts"><a href="#audits">Systems</a><a href="#coverage">Detailed audit coverage</a><a href="#history">Activity ↓</a></div></div>
{toolbar}<div class="origin-filter" hidden></div>
{progress_table}<details id="audits"><summary>Browse by system</summary><div class="system-index">{system_links}</div></details>
<nav class="shortcuts"><a href="#findings">All findings</a><a href="#candidates">Proposed fixes</a><a href="#outcomes">Verification history</a></nav></section>
<section class="section" id="history"><div class="section-head"><h2>Audit history</h2><p>Latest activity first</p></div>
<div class="panel"><ol class="activity">{_activity(state, dashboard, catalog)}</ol>
<details><summary>{_count_text(len(state["history"]), "saved record")}</summary><ol class="history">{history}</ol></details></div></section>
<section class="section" id="findings">{"".join(f'<span id="review-{key}" data-origin="{key}"></span>' for key in dashboard["rows"])}<div class="section-head" id="pending"><h2 id="verified">Findings</h2></div><p class="empty-filter" data-empty-section hidden>No matching findings. <a href="#subsystems">Adjust filters</a></p><div class="grid">{finding_html or '<div class="panel muted">No findings recorded.</div>'}</div></section>
<section class="section" id="candidates"><div class="section-head"><h2>Proposed fixes</h2></div><p class="empty-filter" data-empty-section hidden>No matching improvement candidates. <a href="#subsystems">Adjust filters</a></p><div class="grid">{candidate_html or '<div class="panel muted">No improvement candidates recorded.</div>'}</div></section>
{maintenance}<section class="section" id="evidence"><div class="section-head"><h2>Evidence and provenance</h2></div><details class="panel"><summary>Source identity and exclusions</summary><dl class="kv"><dt>Tracked content</dt><dd><code>{escape(identity["tracked_content_sha256"])}</code></dd><dt>Evidence limits</dt><dd>{escape(state["evidence_limits"]) or '<span class="muted">None</span>'}</dd><dt>Excluded paths</dt><dd><ul class="compact">{excluded}</ul></dd></dl></details></section>
<footer>Audit-codebase workbench format {REPORT_VERSION}. Copy commands to continue with the agent.</footer></main></div>
<script id="audit-codebase-state" type="application/json" data-sha256="{_digest(raw)}">{embedded}</script><script>{_SCRIPT}</script></body></html>'''
    return html.encode()



def _validate_state(state: dict[str, Any]) -> None:
    if state.get("state_version") != STATE_VERSION:
        raise ReportError(f"report state requires version {STATE_VERSION}")
    if not isinstance(state.get("run_id"), str) or not _RUN.fullmatch(state["run_id"]):
        raise ReportError("report state has invalid run id")
    if not isinstance(state.get("observed_at"), str) or not state["observed_at"]:
        raise ReportError("report state has no observation time")
    sids=[x.get("id") for x in state.get("subsystems",[])]
    fids=[x.get("id") for x in state.get("systemic_findings",[])]
    cids=[]
    if len(sids)!=len(set(sids)): raise ReportError("duplicate subsystem ids")
    if set(state.get("freshness",{}))!=set(sids): raise ReportError("freshness must cover every subsystem")
    for sub in state.get("subsystems",[]):
        _source_packet(sub.get("map_source"), f"{sub.get('id')} map source")
        if sub.get("state") != ("audited" if "audit" in sub else "mapped"):
            raise ReportError("subsystem state does not match its audit record")
        if state["freshness"][sub["id"]] not in {"fresh","changed"}: raise ReportError("invalid subsystem freshness")
        if "audit" in sub:
            if sub.get("state")!="audited": raise ReportError("audit requires audited state")
            scope = _texts(sub.get("audit_scope"), "original audit ownership", empty=False)
            if set(scope) - set(sub["audit"]["source_identity"]["paths"]):
                raise ReportError("audit source omits its recorded ownership scope")
            _lenses(sub["audit"].get("lenses"))
            fids += [x.get("id") for x in sub["audit"].get("findings",[])]
            cids += [x.get("id") for x in sub["audit"].get("candidates",[])]
            for candidate in sub["audit"].get("candidates", []):
                if "comparison" in candidate:
                    _comparison(candidate["comparison"])
                if "analysis" in candidate:
                    _source_packet(candidate["analysis"].get("source_identity"), "analysis source")
                    if "comparison" in candidate["analysis"]:
                        _comparison(candidate["analysis"]["comparison"])
    if len(fids)!=len(set(fids)) or len(cids)!=len(set(cids)): raise ReportError("duplicate finding or candidate ids")
    candidate_freshness = _obj(state.get("candidate_freshness"), "candidate freshness")
    if set(candidate_freshness) != set(cids):
        raise ReportError("freshness must cover every candidate")
    if any(value not in {"fresh", "changed"} for value in candidate_freshness.values()):
        raise ReportError("invalid candidate freshness")
    required = {"retired_subsystems", "outcomes", "delivery_requirements", "preview", "presentation", "map_inventory", "map_drift", "source_changes", "candidate_source_changes", "outcome_freshness", "outcome_source_changes", "source_bindings", "batches", "checks", "gap_dispositions"}
    if required - set(state):
        raise ReportError("report is missing maintained workbench records")
    for name in ("retired_subsystems", "outcomes", "delivery_requirements", "preview", "history"):
        if not isinstance(state[name], list):
            raise ReportError(f"report {name} must be a list")
    _reconciliation_revisions(state)
    retired_ids = [sub["id"] for sub in state["retired_subsystems"]]
    if len(retired_ids) != len(set(retired_ids)) or set(retired_ids) & set(sids):
        raise ReportError("retired subsystem ids must remain unique and separate")
    known = set(sids + retired_ids)
    system_ids = [system["id"] for system in state["systems"]]
    if len(system_ids) != len(set(system_ids)):
        raise ReportError("duplicate system ids")
    owned = []
    for sub in state["subsystems"] + state["retired_subsystems"]:
        specification = {key: value for key, value in sub.items() if key not in {"audit", "state", "map_source", "retirement", "audit_scope"}}
        _subsystem(specification, "stored subsystem")
        if sub["id"] in sids:
            if sub["system_id"] not in system_ids or any(dep["id"] not in sids for dep in sub["dependencies"]):
                raise ReportError("current subsystem has an unknown system or dependency")
            owned += sub["owned_paths"]
        else:
            retirement = _obj(sub.get("retirement"), "retirement")
            _strict(retirement, {"replacement_ids", "reason"}, set(), "retirement")
            _text(retirement["reason"], "retirement reason")
            replacements = _texts(retirement["replacement_ids"], "retirement replacements")
            if set(replacements) - known:
                raise ReportError("retirement names an unknown replacement")
            _current_scope(state, [sub["id"]])
        if "audit" in sub:
            audit = sub["audit"]
            packet = {key: audit[key] for key in ("source_identity", "source_trace", "lenses", "findings", "coverage", "evidence_limits", "recommendation")}
            packet.update(version=MANIFEST_VERSION, expected_report_sha256="0" * 64, subsystem_id=sub["id"], systemic_findings=[{key: value for key, value in item.items() if key != "origin_subsystem_id"} for item in state["systemic_findings"] if item["origin_subsystem_id"] == sub["id"]])
            packet["candidates"] = [{key: value for key, value in candidate.items() if key not in {"analysis", "state"}} for candidate in audit["candidates"]]
            normalized_audit = _audit(packet)
            normalized_scopes = {candidate["id"]: candidate["affected_scope"] for candidate in normalized_audit["candidates"]}
            if any(set(candidate["affected_scope"]) != set(normalized_scopes[candidate["id"]]) for candidate in audit["candidates"]):
                raise ReportError("stored candidate scope omits linked finding scope")
            _source_packet(audit["source_identity"], "stored audit source")
            if any(set(finding["affected_scope"]) - known for finding in audit["findings"]):
                raise ReportError("finding names an unknown affected subsystem")
            for candidate in audit["candidates"]:
                if candidate.get("state") not in {"presented", "analyzed", "blocked", "disproved"} or (candidate["state"] != "presented") != ("analysis" in candidate):
                    raise ReportError("candidate state does not match its analysis record")
                if set(candidate["affected_scope"]) - known:
                    raise ReportError("candidate names an unknown affected subsystem")
                if "analysis" in candidate:
                    analysis = dict(candidate["analysis"])
                    analysis.update(version=MANIFEST_VERSION, expected_report_sha256="0" * 64, candidate_id=candidate["id"], state=candidate["state"])
                    _analysis(analysis)
                    if set(analysis["affected_scope"]) - known:
                        raise ReportError("analysis names an unknown affected subsystem")
    if len(owned) != len(set(owned)):
        raise ReportError("stored paths have multiple owners")
    for item in state["systemic_findings"]:
        if item["origin_subsystem_id"] not in known or set(item["affected_scope"]) - known:
            raise ReportError("systemic finding names an unknown subsystem")
    catalog = _catalog(state)
    ids = []
    for event in state["outcomes"]:
        _outcome(event, state, catalog)
        ids.append(event["id"])
    if len(ids) != len(set(ids)):
        raise ReportError("duplicate outcome ids")
    bound_outcomes = {event["id"] for event in state["outcomes"] if "source_identity" in event}
    if set(state["outcome_source_changes"]) != bound_outcomes or set(state["outcome_freshness"]) != bound_outcomes:
        raise ReportError("source observations must cover all bound outcomes")
    targets = []
    for requirement in state["delivery_requirements"]:
        targets.append(_canonical(_delivery(requirement, catalog)["target"]))
    if len(targets) != len(set(targets)):
        raise ReportError("duplicate delivery requirements")
    for record in state["preview"]:
        _preview_record(record, stored=True)
    _validate_presentation(state, catalog)
    preview_keys = [(record["environment"], record["capability"]) for record in state["preview"]]
    if len(preview_keys) != len(set(preview_keys)):
        raise ReportError("duplicate preview capability records")
    candidates, findings = catalog
    for stored in state["history"]:
        prior = stored.get("superseded", {})
        if "audit" in prior:
            bindings = _obj(prior.get("source_bindings"), "retained source bindings")
            expected = {f"candidate:{row['id']}" for row in prior["audit"].get("candidates", [])}
            expected.update(f"finding:{row['id']}" for row in prior["audit"].get("findings", []) + prior.get("systemic_findings", []))
            if set(bindings) != expected:
                raise ReportError("retained source bindings must cover the superseded audit records")
            for binding in bindings.values():
                _source_packet(binding["source_identity"], "retained record source")
    for key, binding in _obj(state["source_bindings"], "source bindings").items():
        kind, _, identifier = key.partition(":")
        if kind not in {"candidate", "finding"} or identifier not in (candidates if kind == "candidate" else findings):
            raise ReportError("source binding names an unknown target")
        _strict(_obj(binding, "source binding"), {"source_identity", "history_index"}, set(), "source binding")
        _source_packet(binding["source_identity"], "bound finding source")
        if type(binding["history_index"]) is not int or not 0 <= binding["history_index"] < len(state["history"]):
            raise ReportError("source binding has an invalid history index")
    for name in ("checks", "gap_dispositions", "batches"):
        if not isinstance(state[name], list) or len({row["id"] for row in state[name]}) != len(state[name]):
            raise ReportError(f"{name} must contain unique records")
    seen_checks = set()
    for row in state["checks"]:
        _check_record(row, catalog)
        if "reused_from" in row and row["reused_from"] not in seen_checks:
            raise ReportError("reused check must reference an earlier receipt")
        seen_checks.add(row["id"])
    for row in state["gap_dispositions"]:
        _gap_disposition(row, state, catalog)
    for row in state["batches"]:
        _strict(_obj(row, "batch receipt"), {"id", "sha256", "packets", "recorded_at"}, set(), "batch receipt")
        _id(row["id"], "batch receipt id")
        if not isinstance(row["sha256"], str) or not _SHA.fullmatch(row["sha256"]) or type(row["packets"]) is not int or row["packets"] < 1:
            raise ReportError("invalid batch receipt")
        _text(row["recorded_at"], "batch receipt time")
    baseline = _obj(state["map_inventory"], "map inventory")
    _strict(baseline, {"paths", "fingerprints"}, set(), "map inventory")
    baseline_paths = [_rel(path, "inventory path") for path in _texts(baseline["paths"], "inventory paths")]
    fingerprints = _obj(baseline["fingerprints"], "inventory fingerprints")
    if set(fingerprints) != set(baseline_paths) or any(not isinstance(value, str) or not _SHA.fullmatch(value) for value in fingerprints.values()):
        raise ReportError("map inventory fingerprints must cover all paths")
    exclusions = []
    for item in state["excluded"]:
        item = _obj(item, "stored exclusion")
        _strict(item, {"path", "reason"}, set(), "stored exclusion")
        exclusions.append(_rel(item["path"], "excluded path").rstrip("/"))
        _text(item["reason"], "exclusion reason")
    excluded_paths = {path for path in baseline_paths for prefix in exclusions if path == prefix or path.startswith(prefix + "/")}
    if set(owned) & excluded_paths or set(owned) | excluded_paths != set(baseline_paths):
        raise ReportError("stored ownership does not cover its map inventory exactly once")


def _preview_record(value: object, *, stored: bool = False) -> dict[str, Any]:
    raw = _obj(value, "preview record")
    _strict(raw, {"environment", "capability", "state", "reason", "evidence"}, {"report_sha256"} | ({"recorded_at"} if stored else set()), "preview record")
    preview_state = _text(raw["state"], "preview state")
    if preview_state not in {"pending", "unavailable", "verified"}:
        raise ReportError("preview state must be pending, unavailable or verified")
    result = {key: _text(raw[key], f"preview {key}") for key in ("environment", "capability", "state", "reason")}
    result["evidence"] = _texts(raw["evidence"], "preview evidence", empty=False)
    if preview_state == "verified":
        digest = _text(raw.get("report_sha256"), "visually checked report digest")
        if not _SHA.fullmatch(digest):
            raise ReportError("visual verification requires the checked report digest")
        result["report_sha256"] = digest
    elif "report_sha256" in raw:
        raise ReportError("unobserved previews and environment limitations do not claim report verification")
    result["recorded_at"] = _text(raw.get("recorded_at"), "preview time") if stored else _now()
    return result


def _reconcile(raw: dict[str, Any], state: dict[str, Any], root: Path) -> dict[str, Any]:
    _strict(raw, {"version", "expected_report_sha256", "observation_identity"}, {"title", "systems", "subsystems", "ownership_changes", "excluded", "retirements", "coverage", "evidence_limits"}, "reconciliation manifest")
    for name in ("subsystems", "ownership_changes", "retirements"):
        if name in raw and not isinstance(raw[name], list):
            raise ReportError(f"reconciliation {name} must be a list")
    structural_keys = {"id", "system_id", "name", "purpose", "ownership", "authority", "callers", "dependencies", "interfaces", "proof_seams", "owned_paths", "exclusions"}
    definitions = {sub["id"]: {key: value for key, value in sub.items() if key in structural_keys} for sub in state["subsystems"]}
    previous_ids = set(definitions)
    retired_ids = {sub["id"] for sub in state["retired_subsystems"]}
    patched = set()
    for patch in raw.get("subsystems", []):
        patch = _obj(patch, "subsystem patch")
        _strict(patch, {"id"}, structural_keys - {"id"}, "subsystem patch")
        sid = _id(patch["id"], "subsystem patch id")
        if sid in patched:
            raise ReportError("subsystem patches repeat an id")
        patched.add(sid)
        if sid in retired_ids:
            raise ReportError("retired subsystem ids cannot be reused")
        definitions[sid] = {**definitions.get(sid, {}), **patch}
    retirements = {}
    for value in raw.get("retirements", []):
        value = _obj(value, "retirement")
        _strict(value, {"id", "replacement_ids", "reason"}, set(), "retirement")
        sid = _id(value["id"], "retired subsystem id")
        if sid not in previous_ids or sid in retirements:
            raise ReportError("retirements must name distinct current subsystems")
        retirements[sid] = {"replacement_ids": _texts(value["replacement_ids"], "replacement ids"), "reason": _text(value["reason"], "retirement reason")}
        definitions.pop(sid, None)
    excluded = _exclusions(raw.get("excluded", state["excluded"]))
    for sid, definition in definitions.items():
        definition["owned_paths"] = [_rel(path, f"{sid} owned path") for path in
                                     _texts(definition.get("owned_paths", []), f"{sid} owned_paths")]
    tracked = set(inventory(repo_root=root)["tracked_paths"])
    changes = []
    changed_paths = set()
    for value in raw.get("ownership_changes", []):
        change = _obj(value, "ownership change")
        _strict(change, {"path", "owner", "reason"}, set(), "ownership change")
        path, reason = _rel(change["path"], "ownership path"), _text(change["reason"], "ownership reason")
        if path in changed_paths:
            raise ReportError("ownership changes repeat a path")
        changed_paths.add(path)
        owner = _id(change["owner"], "new owner id") if change["owner"] is not None else None
        if owner is not None and owner not in definitions:
            raise ReportError("ownership change names an unknown current subsystem")
        for definition in definitions.values():
            definition["owned_paths"] = [item for item in definition.get("owned_paths", []) if item != path]
        if owner is not None:
            definitions[owner].setdefault("owned_paths", []).append(path)
            excluded = [item for item in excluded if item["path"] != path]
        elif path in tracked and not any(path == item["path"] or path.startswith(item["path"].rstrip("/") + "/") for item in excluded):
            excluded.append({"path": path, "reason": reason})
        changes.append({"path": path, "owner": owner, "reason": reason})
    mapped = _map({"version": MANIFEST_VERSION, "expected_report_sha256": "absent", "title": raw.get("title", state["title"]),
                   "observation_identity": raw["observation_identity"], "systems": raw.get("systems", state["systems"]),
                   "subsystems": list(definitions.values()), "excluded": excluded, "coverage": raw.get("coverage", state["coverage"]),
                   "evidence_limits": raw.get("evidence_limits", state["evidence_limits"])}, root)
    old = {sub["id"]: sub for sub in state["subsystems"]}
    for sub in mapped["subsystems"]:
        if "audit" in old.get(sub["id"], {}):
            sub["audit"] = old[sub["id"]]["audit"]
            sub["state"] = "audited"
            sub["audit_scope"] = old[sub["id"]]["audit_scope"]
    history = {"operation": "reconcile", "selection": "repository", "ownership_changes": changes, "retirements": retirements,
               "superseded": {"map": {key: state[key] for key in ("observation_identity", "systems", "excluded", "map_inventory")}}}
    history["superseded"]["map"]["subsystems"] = [{key: value for key, value in sub.items() if key != "audit"} for sub in state["subsystems"]]
    for sid, retirement in retirements.items():
        state["retired_subsystems"].append({**old[sid], "retirement": retirement})
    for key in ("title", "observation_identity", "systems", "subsystems", "excluded", "coverage", "evidence_limits", "map_inventory"):
        state[key] = mapped[key]
    state["history"].append(history)
    return state


def _record_outcomes(raw: dict[str, Any], state: dict[str, Any], root: Path) -> dict[str, Any]:
    _strict(raw, {"version", "expected_report_sha256"}, {"events", "delivery_requirements"}, "outcome manifest")
    events, requirements = raw.get("events", []), raw.get("delivery_requirements", [])
    if not isinstance(events, list) or not isinstance(requirements, list) or not (events or requirements):
        raise ReportError("record-outcome requires events or delivery requirements")
    catalog = _catalog(state)
    normalized = [_outcome(value, state, catalog, root) for value in events]
    existing = {event["id"] for event in state["outcomes"]}
    ids = [event["id"] for event in normalized]
    if existing & set(ids) or len(ids) != len(set(ids)):
        raise ReportError("outcome ids must be new and unique")
    normalized_requirements = [_delivery(value, catalog) for value in requirements]
    targets = [_canonical(row["target"]) for row in normalized_requirements]
    if len(targets) != len(set(targets)):
        raise ReportError("delivery requirements repeat a target")
    previous = [row for row in state["delivery_requirements"] if _canonical(row["target"]) in targets]
    state["delivery_requirements"] = [row for row in state["delivery_requirements"] if _canonical(row["target"]) not in targets] + normalized_requirements
    state["outcomes"] += normalized
    state["history"].append({"operation": "outcome", "selection": ", ".join(f"{event['target']['kind']}:{event['target']['id']}" for event in normalized) or "delivery requirements",
                             "outcome_ids": ids, "delivery_requirements": normalized_requirements,
                             "superseded": {"delivery_requirements": previous}})
    return state


def _gap_claim(target: object, state: dict[str, Any], *, catalog: _Catalog) -> tuple[dict[str, str], dict[str, Any], list[str]]:
    target = _obj(target, "gap target")
    if target.get("kind") == "finding":
        selected = _target(target, catalog)
        item = catalog[1][selected["id"]]
        if item["record"]["kind"] != "gap" or item["historical"]:
            raise ReportError("gap disposition requires a current gap finding")
        return selected, {"record": item["record"], "source_identity": item["audit_source"]}, _required_paths(state, item["record"])
    _strict(target, {"kind", "subsystem_id", "class"}, set(), "lens gap target")
    if target["kind"] != "lens":
        raise ReportError("gap target must be a finding or lens")
    sub = next((sub for sub in state["subsystems"] if sub["id"] == target["subsystem_id"]), None)
    lens = next((row for row in sub.get("audit", {}).get("lenses", []) if row["class"] == target["class"]), None) if sub else None
    if lens is None or lens["state"] != "evidence gap":
        raise ReportError("gap target does not name a current lens evidence gap")
    return target, {"record": lens, "source_identity": sub["audit"]["source_identity"]}, sub["owned_paths"]


def _gap_disposition(value: object, state: dict[str, Any], catalog: _Catalog, root: Path | None = None) -> dict[str, Any]:
    row = _obj(value, "gap disposition")
    _strict(row, {"id", "target", "disposition", "summary", "evidence", "remaining_question", "revisit_when", "source_identity"},
            {"claim_sha256", "recorded_at"} if root is None else set(), "gap disposition")
    disposition = _text(row["disposition"], "gap disposition")
    if disposition not in {"closed", "narrowed", "deferred"}:
        raise ReportError("gap disposition must be closed, narrowed, or deferred")
    question = _text(row["remaining_question"], "remaining gap question", empty=disposition == "closed")
    if disposition == "closed" and question:
        raise ReportError("closed gap cannot retain an unsettled question")
    revisit = _text(row["revisit_when"], "gap revisit condition", empty=disposition == "closed")
    packet = _source_packet(row["source_identity"], "gap source")
    if root is not None:
        target, claim, required = _gap_claim(row["target"], state, catalog=catalog)
        _verify_source_packet(root, packet, required)
        claim_sha = _digest(_canonical(claim))
    else:
        target, claim_sha = row["target"], _text(row.get("claim_sha256"), "gap claim sha")
        if not _SHA.fullmatch(claim_sha):
            raise ReportError("invalid gap claim sha")
        # Historical lens claims may have been replaced by later audits.
        target = _obj(target, "stored gap target")
        if target.get("kind") == "finding":
            _target(target, catalog)
        else:
            _strict(target, {"kind", "subsystem_id", "class"}, set(), "stored lens target")
            if target["kind"] != "lens" or target["class"] not in _LENSES or target["subsystem_id"] not in {sub["id"] for sub in state["subsystems"] + state["retired_subsystems"]}:
                raise ReportError("invalid stored lens gap target")
    return {"id": _id(row["id"], "gap event id"), "target": target, "disposition": disposition,
            "summary": _text(row["summary"], "gap summary"), "evidence": _texts(row["evidence"], "gap evidence", empty=False),
            "remaining_question": question, "revisit_when": revisit, "source_identity": packet,
            "claim_sha256": claim_sha, "recorded_at": _now() if root else _text(row.get("recorded_at"), "gap observation time")}


def _record_gaps(raw: dict[str, Any], state: dict[str, Any], root: Path) -> None:
    _strict(raw, {"version", "expected_report_sha256", "gaps"}, set(), "gap manifest")
    if not isinstance(raw["gaps"], list) or not raw["gaps"]:
        raise ReportError("record-gaps requires dispositions")
    catalog = _catalog(state)
    rows = [_gap_disposition(row, state, catalog, root) for row in raw["gaps"]]
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)) or set(ids) & {row["id"] for row in state["gap_dispositions"]}:
        raise ReportError("gap disposition ids must be new and unique")
    state["gap_dispositions"] += rows
    state["history"].append({"operation": "gap", "selection": ", ".join(ids), "gap_ids": ids})


def _gap_rows(state: dict[str, Any], catalog: _Catalog) -> list[dict[str, Any]]:
    targets = [{"kind": "finding", "id": fid} for fid, item in catalog[1].items() if item["record"]["kind"] == "gap" and not item["historical"]]
    targets += [{"kind": "lens", "subsystem_id": sub["id"], "class": lens["class"]} for sub in state["subsystems"]
                for lens in sub.get("audit", {}).get("lenses", []) if lens["state"] == "evidence gap"]
    rows = []
    for target in targets:
        _, claim, _ = _gap_claim(target, state, catalog=catalog)
        latest = next((row for row in reversed(state["gap_dispositions"])
                       if row["target"] == target and row["claim_sha256"] == _digest(_canonical(claim))), None)
        rows.append({"target": target, "disposition": latest["disposition"] if latest else "open",
                     "summary": latest["summary"] if latest else claim["record"].get("title", claim["record"].get("reason", "")),
                     "remaining_question": latest["remaining_question"] if latest else claim["record"].get("missing_evidence", claim["record"].get("reason", "")),
                     "revisit_when": latest["revisit_when"] if latest else claim["record"].get("reentry", ""),
                     "evidence": latest["evidence"] if latest else claim["record"]["evidence"],
                     "event_id": latest["id"] if latest else None,
                     "source_changes": state.get("gap_source_changes", {}).get(latest["id"]) if latest else None})
    return rows


def _progress_html(state: dict[str, Any], gap_rows: Sequence[dict[str, Any]]) -> str:
    gaps = []
    for row in gap_rows:
        target = row["target"]
        label = target["id"] if target["kind"] == "finding" else f"{target['subsystem_id']} / {target['class']}"
        anchor = f"finding-{target['id']}" if target["kind"] == "finding" else f"audit-{target['subsystem_id']}"
        change = row["source_changes"]
        freshness = _state_row("Evidence", _input_badge(change["freshness"], "Disposition")) if change else ""
        outstanding = _needs_gap_review(row)
        gaps.append(f'<article class="card" data-filter-card data-entity="gap" data-gap-status="{row["disposition"]}" data-freshness="{change["freshness"] if change else ""}" data-outstanding="{str(outstanding).lower()}" data-search="{escape(label + " " + row["summary"] + " " + row["remaining_question"], quote=True)}"><h3><a href="#{escape(anchor)}">{escape(label)}</a></h3>{_state_row("Gap", _gap_badge(row))}{freshness}<details><summary>Gap details</summary><p>{escape(row["summary"])}</p><dl class="kv">' +
                    _kv([("Remaining question", row["remaining_question"]), ("Revisit when", row["revisit_when"])]) + f'</dl>{_list(row["evidence"])}</details></article>')
    checks = ''.join(f'<li><code>{escape(row["id"])}</code>: {_badge("check", "Failed when run" if row["exit_code"] else "Inputs changed during check" if row["source_drift"] else "Passed when run", tone="danger" if row["exit_code"] else "warning" if row["source_drift"] else "neutral")} · {escape(row["environment"])} · exit {row["exit_code"]}'
                     f'<p><code>{escape(" ".join(row["command"]))}</code></p><p>Log <code>{escape(row["log"]["path"])}</code> · SHA-256 <code>{row["log"]["sha256"]}</code></p>' +
                     (f'<p>Carried from <code>{escape(row["reused_from"])}</code></p>' if "reused_from" in row else '') + '</li>' for row in state["checks"])
    return '<section class="section" id="gaps"><div class="section-head"><h2>Evidence gaps</h2></div><div class="grid">' + (''.join(gaps) or '<div class="panel muted">No current evidence gaps.</div>') + '</div><details class="panel"><summary>Verification receipts</summary><ul class="compact">' + checks + '</ul></details></section>'


def _content_identity(root: Path, paths: Sequence[str]) -> dict[str, Any]:
    entries = _index_entries(root, paths)
    fingerprints = {path: _source_digest(root, path, entries, content_only=True).hex() for path in sorted(paths)}
    h = hashlib.sha256()
    for path, fingerprint in fingerprints.items():
        h.update(path.encode() + b"\0" + bytes.fromhex(fingerprint))
    return {"paths": sorted(paths), "fingerprints": fingerprints, "sha256": h.hexdigest()}


def _verification_reuse_differences(previous: dict[str, Any], current: dict[str, Any]) -> list[str]:
    """Explain exact equality refusals without disclosing command or environment values."""
    labels = {
        "targets": "targets changed", "command": "command changed", "environment": "environment changed (label)",
        "candidate_findings": "candidate membership changed", "finding_sha256": "finding claims changed",
        "candidate_sha256": "candidate contracts changed", "environment_sha256": "process environment changed (or executable/runtime identity)",
        "ownership_sha256": "ownership changed",
    }
    differences = []
    for field, label in labels.items():
        if previous[field] != current[field]:
            if field in {"candidate_findings", "finding_sha256", "candidate_sha256"}:
                changed = sorted(key for key in set(previous[field]) | set(current[field])
                                 if previous[field].get(key) != current[field].get(key))
                label += ": " + _bounded_names(changed)
            differences.append(label)
    old, new = previous["content_identity"], current["content_identity"]
    if old["paths"] != new["paths"]:
        differences.append("proof path membership changed: " + _bounded_names(sorted(set(old["paths"]) ^ set(new["paths"]))))
    if old != new:
        changed = sorted(path for path in set(old["paths"]) & set(new["paths"])
                         if old["fingerprints"][path] != new["fingerprints"][path])
        if changed:
            differences.append("proof content changed: " + _bounded_names(changed))
        elif old["paths"] == new["paths"]:
            differences.append("proof content identity changed")
    return differences


def _check_ownership(state: dict[str, Any], targets: Sequence[dict[str, str]], catalog: _Catalog) -> str:
    scopes = set()
    for target in targets:
        record = catalog[0 if target["kind"] == "candidate" else 1][target["id"]]["record"]
        scopes |= set(record["affected_scope"]) | set(record.get("analysis", {}).get("affected_scope", []))
    owners = _current_scope(state, sorted(scopes))
    return _digest(_canonical([{key: value for key, value in sub.items() if key not in {"audit", "state", "map_source", "audit_scope"}}
                              for sub in state["subsystems"] if sub["id"] in owners]))


def _candidate_membership(catalog: _Catalog, targets: Sequence[dict[str, str]]) -> dict[str, list[str]]:
    candidates, _ = catalog
    return {target["id"]: sorted(candidates[target["id"]]["record"]["finding_ids"])
            for target in targets if target["kind"] == "candidate"}


def _finding_digests(catalog: _Catalog, ids: Sequence[str]) -> dict[str, str]:
    findings = catalog[1]
    return {fid: _digest(_canonical(findings[fid]["record"])) for fid in sorted(set(ids))}


def _finding_digest_map(value: object, ids: Sequence[str]) -> dict[str, str]:
    digests = _obj(value, "verified finding claims")
    if set(digests) != set(ids) or any(not isinstance(digest, str) or not _SHA.fullmatch(digest) for digest in digests.values()):
        raise ReportError("finding claim digests must match the verified findings")
    return digests


def _check_finding_digests(catalog: _Catalog, targets: Sequence[dict[str, str]]) -> dict[str, str]:
    ids = {target["id"] for target in targets if target["kind"] == "finding"}
    ids.update(fid for group in _candidate_membership(catalog, targets).values() for fid in group)
    return _finding_digests(catalog, sorted(ids))


def _candidate_digests(catalog: _Catalog, ids: Sequence[str]) -> dict[str, str]:
    candidates = catalog[0]
    result = {}
    for cid in sorted(set(ids)):
        record = dict(candidates[cid]["record"])
        if "analysis" in record:
            analysis = record["analysis"]
            record["analysis"] = {key: value for key, value in analysis.items() if key != "source_identity"}
            record["analysis"]["source_paths"] = sorted(analysis["source_identity"]["paths"])
        result[cid] = _digest(_canonical(record))
    return result


def _check_candidate_digests(catalog: _Catalog, targets: Sequence[dict[str, str]]) -> dict[str, str]:
    candidates = catalog[0]
    ids = {target["id"] for target in targets if target["kind"] == "candidate"}
    findings = {target["id"] for target in targets if target["kind"] == "finding"}
    ids.update(cid for cid, item in candidates.items() if not item["historical"] and findings & set(item["record"]["finding_ids"]))
    return _candidate_digests(catalog, sorted(ids))


def _candidate_digest_map(value: object, catalog: _Catalog, targets: Sequence[dict[str, str]]) -> dict[str, str]:
    digests = _obj(value, "verified candidate contracts")
    required = {target["id"] for target in targets if target["kind"] == "candidate"}
    if not required <= set(digests) or set(digests) - set(catalog[0]) or any(not isinstance(digest, str) or not _SHA.fullmatch(digest) for digest in digests.values()):
        raise ReportError("invalid verified candidate contract digests")
    return digests


def _check_log(root: Path, check: dict[str, Any]) -> Path:
    log = check["log"]
    try:
        path = (root / log["path"]).resolve()
        valid = path.is_relative_to(root) and path.is_file() and _digest(path.read_bytes()) == log["sha256"]
    except (OSError, RuntimeError):
        valid = False
    if not valid:
        raise ReportError("verification log is missing or changed")
    return path


def _verification_executable(root: Path, command: str) -> str | None:
    if os.path.dirname(command):
        return shutil.which(str(root / command))
    # Resolve each search directory explicitly so caller cwd cannot affect identity.
    search = os.environ.get("PATH", os.defpath)
    if os.name == "nt" and "NoDefaultCurrentDirectoryInExePath" not in os.environ:
        current = shutil.which(str(root / command))
        if current:
            return current
    for entry in search.split(os.pathsep) if search else []:
        directory = Path(entry.strip('"')) if os.name == "nt" else Path(entry)
        resolved = shutil.which(str(root / directory / command))
        if resolved:
            return resolved
    return None


def _check_record(value: object, catalog: _Catalog) -> dict[str, Any]:
    row = _obj(value, "verification receipt")
    _strict(row, {"id", "targets", "candidate_findings", "finding_sha256", "candidate_sha256", "command", "environment", "environment_sha256", "exit_code", "log", "source_identity", "source_before", "content_identity", "ownership_sha256", "source_drift", "recorded_at"}, {"reused_from"}, "verification receipt")
    _id(row["id"], "check id")
    if not isinstance(row["targets"], list) or not row["targets"]:
        raise ReportError("check requires targets")
    for target in row["targets"]:
        _target(target, catalog)
    membership = _obj(row["candidate_findings"], "receipt candidate membership")
    if set(membership) != {target["id"] for target in row["targets"] if target["kind"] == "candidate"}:
        raise ReportError("receipt candidate membership must match its targets")
    findings = catalog[1]
    for ids in membership.values():
        ids = _texts(ids, "receipt finding ids", empty=False)
        if ids != sorted(set(ids)) or set(ids) - set(findings):
            raise ReportError("invalid receipt finding membership")
    claim_ids = {target["id"] for target in row["targets"] if target["kind"] == "finding"}
    claim_ids.update(fid for ids in membership.values() for fid in ids)
    _finding_digest_map(row["finding_sha256"], sorted(claim_ids))
    _candidate_digest_map(row["candidate_sha256"], catalog, row["targets"])
    if not isinstance(row["command"], list) or not row["command"] or any(not isinstance(arg, str) or not arg for arg in row["command"]):
        raise ReportError("check command must contain non-empty arguments")
    _text(row["environment"], "check environment")
    if type(row["exit_code"]) is not int:
        raise ReportError("check exit code must be an integer")
    for field in ("environment_sha256", "ownership_sha256"):
        if not isinstance(row[field], str) or not _SHA.fullmatch(row[field]):
            raise ReportError("invalid check identity")
    before = _source_packet(row["source_before"], "check before source")
    after = _source_packet(row["source_identity"], "check after source")
    content = _source_packet(row["content_identity"], "check content inputs")
    drift = sorted(p for p in before["paths"] if before["fingerprints"][p] != after["fingerprints"].get(p))
    if before["paths"] != after["paths"] or content["paths"] != after["paths"] or row["source_drift"] != drift:
        raise ReportError("check source drift does not match its snapshots")
    log = _obj(row["log"], "check log")
    _strict(log, {"path", "sha256"}, set(), "check log")
    _rel(log["path"], "check log path")
    if not isinstance(log["sha256"], str) or not _SHA.fullmatch(log["sha256"]):
        raise ReportError("invalid check log digest")
    _text(row["recorded_at"], "check time")
    if "reused_from" in row:
        _id(row["reused_from"], "reused check id")
    return row


def _record_check(raw: dict[str, Any], state: dict[str, Any], root: Path) -> None:
    _strict(raw, {"version", "expected_report_sha256", "check"}, set(), "check manifest")
    catalog = _catalog(state)
    row = _check_record(raw["check"], catalog)
    if row["id"] in {check["id"] for check in state["checks"]}:
        raise ReportError("check id already exists")
    if row["candidate_findings"] != _candidate_membership(catalog, row["targets"]):
        raise ReportError("verification receipt candidate membership changed")
    if row["finding_sha256"] != _check_finding_digests(catalog, row["targets"]):
        raise ReportError("verification receipt finding claim changed")
    if row["candidate_sha256"] != _check_candidate_digests(catalog, row["targets"]):
        raise ReportError("verification receipt candidate analysis changed")
    _check_log(root, row)
    required = {p for target in row["targets"] for p in _outcome_required_paths(state, {"target": target}, catalog)}
    _verify_source_packet(root, row["source_identity"], sorted(required))
    state["checks"].append(row)
    state["history"].append({"operation": "check", "selection": row["id"], "check_id": row["id"]})


def verify(*, repo_root: Path, report: Path, identifier: str, targets: Sequence[str], command: Sequence[str],
           environment: str, paths: Sequence[str] = (), reuse: str | None = None) -> dict[str, Any]:
    root = repo_root.resolve()
    path = _report_path(root, report, exists=True)
    data, state = _load(root, path)
    catalog = _catalog(state)
    identifier = _id(identifier, "check id")
    if identifier in {check["id"] for check in state["checks"]}:
        raise ReportError("check id already exists")
    selected = sorted([_parse_target(value, catalog) for value in targets], key=lambda target: _canonical(target))
    if not selected or len({_canonical(target) for target in selected}) != len(selected):
        raise ReportError("verify requires distinct targets")
    command = list(command)
    if not command or any(not isinstance(arg, str) or not arg for arg in command):
        raise ReportError("verify requires a command and non-empty arguments")
    environment = _text(environment, "verification environment")
    try:
        executable = _verification_executable(root, command[0])
        executable_sha = _digest(Path(executable).read_bytes()) if executable else None
    except OSError as exc:
        raise ReportError(f"cannot capture verification executable identity: {exc}") from exc
    environment_sha = _digest(_canonical({"environment": dict(os.environ), "platform": sys.platform, "cwd": str(root),
                                         "executable": executable, "executable_sha256": executable_sha}))
    bound = sorted({p for target in selected for p in _outcome_required_paths(state, {"target": target}, catalog)} | {_rel(p, "proof input") for p in paths})
    before = _source_packet_view(root, bound)
    content = _content_identity(root, bound)
    ownership = _check_ownership(state, selected, catalog)
    membership = _candidate_membership(catalog, selected)
    finding_digests = _check_finding_digests(catalog, selected)
    candidate_digests = _check_candidate_digests(catalog, selected)
    created_log = False
    try:
        if reuse:
            previous = next((row for row in state["checks"] if row["id"] == reuse), None)
            if previous is None or previous["exit_code"] != 0 or previous["source_drift"]:
                reason = ("receipt missing" if previous is None else "original check failed" if previous["exit_code"] != 0
                          else "original check source drift: " + _bounded_names(previous["source_drift"]))
                raise ReportError("verification reuse refused: " + reason + "; reuse requires a passing, drift-free receipt; run the check", stage="verification-reuse")
            differences = _verification_reuse_differences(previous, {
                "targets": selected, "command": command, "environment": environment, "candidate_findings": membership,
                "finding_sha256": finding_digests, "candidate_sha256": candidate_digests, "environment_sha256": environment_sha,
                "content_identity": content, "ownership_sha256": ownership,
            })
            if differences:
                if "ownership changed" in differences:
                    scopes = set()
                    for target in selected:
                        record = catalog[0 if target["kind"] == "candidate" else 1][target["id"]]["record"]
                        scopes.update(record["affected_scope"])
                        scopes.update(record.get("analysis", {}).get("affected_scope", []))
                    index = differences.index("ownership changed")
                    differences[index] += ": " + _bounded_names(sorted(_current_scope(state, sorted(scopes))))
                raise ReportError("verification reuse refused: " + "; ".join(differences) + "; run the check", stage="verification-reuse")
            log = previous["log"]
            try:
                log_path = _check_log(root, previous)
            except ReportError as exc:
                raise ReportError("verification reuse refused: verification log missing or changed; run the check", stage="verification-reuse") from exc
            code = 0
        else:
            log_path = path.with_name(f"check-{identifier}.log")
            try:
                with log_path.open("xb") as stream:
                    created_log = True
                    if executable is None:
                        raise OSError(f"verification executable not found: {command[0]}")
                    completed = subprocess.run([executable, *command[1:]], cwd=root, stdout=stream, stderr=subprocess.STDOUT, check=False)
                code = completed.returncode
            except OSError as exc:
                raise ReportError(f"cannot run verification: {exc}") from exc
            try:
                log_sha = _digest(log_path.read_bytes())
            except OSError as exc:
                raise ReportError(f"cannot finalize verification log: {exc}") from exc
            log = {"path": log_path.relative_to(root).as_posix(), "sha256": log_sha}
        after = _source_packet_view(root, bound)
        receipt = {"id": identifier, "targets": selected, "candidate_findings": membership, "finding_sha256": finding_digests, "candidate_sha256": candidate_digests, "command": command, "environment": environment, "environment_sha256": environment_sha,
                   "exit_code": code, "log": log, "source_before": before, "source_identity": after, "content_identity": content,
                   "ownership_sha256": ownership, "source_drift": sorted(p for p in bound if before["fingerprints"][p] != after["fingerprints"][p]), "recorded_at": _now()}
        if reuse:
            receipt["reused_from"] = reuse
        raw = {"version": MANIFEST_VERSION, "expected_report_sha256": _digest(data), "check": receipt}
        result = _finish_mutation(_prepare_raw("record-check", root, path, raw), "record-check", root, False)
        return {**result, "check": receipt, "passed": code == 0 and not receipt["source_drift"], "reused": bool(reuse)}
    except Exception as exc:
        if created_log:
            try:
                _, published = _load(root, path)
            except (OSError, ReportError):
                pass  # Keep evidence when publication cannot be established.
            else:
                log_name = log_path.relative_to(root).as_posix()
                if not any(row["log"]["path"] == log_name for row in published["checks"]):
                    try:
                        log_path.unlink(missing_ok=True)
                    except OSError as cleanup_error:
                        if isinstance(exc, ReportError):
                            raise ReportError(f"{exc}; cannot remove unused verification log: {cleanup_error}") from exc
        raise


def _embedded_state(data: bytes) -> dict[str, Any]:
    try:
        text = data.decode()
    except UnicodeDecodeError as exc:
        raise ReportError("report must be UTF-8") from exc
    versions = re.findall(
        r'<meta name="audit-codebase-report-version" content="([0-9]+)">', text
    )
    if versions != [str(REPORT_VERSION)]:
        raise ReportError(f"report version {REPORT_VERSION} required; create a new current-format map")
    match = _STATE.findall(text)
    if len(match) != 1:
        raise ReportError("report must contain one embedded state")
    claimed, encoded = match[0]
    try:
        wire = _obj(json.loads(unescape(encoded)), "report storage")
    except json.JSONDecodeError as exc:
        raise ReportError("invalid report state") from exc
    if _digest(_canonical(wire)) != claimed:
        raise ReportError("report state digest mismatch")
    state = _unpack_state(wire)
    _validate_state(state)
    return state


def _load(root: Path, report: Path) -> tuple[bytes, dict[str, Any]]:
    path = _report_path(root, report, exists=True)
    data = path.read_bytes()
    state = _embedded_state(data)
    if _render(state) != data:
        raise ReportError("report is not canonical; use rebuild-view for a trusted current-format atlas after a renderer update")
    return data, state


def _prepare(
    objective: str, root: Path, report: Path, manifest: Path
) -> dict[str, Any]:
    return _prepare_raw(objective, root, report, _json(manifest, f"{objective} manifest"))


def _row_targets(raw: dict[str, Any], name: str) -> list[dict[str, Any]]:
    rows = raw.get(name, [])
    if not isinstance(rows, list):
        raise ReportError(f"{name} must be a list")
    return [_obj(_obj(row, f"{name} row").get("target"), f"{name} target") for row in rows]


def _guard_view(operation: str, raw: dict[str, Any], state: dict[str, Any], *, catalog: _Catalog | None = None) -> dict[str, str]:
    context = [{key: value for key, value in sub.items() if key not in {"audit", "state", "map_source", "audit_scope"}}
               for sub in state["subsystems"] + state["retired_subsystems"]]
    if catalog is None:
        catalog = _catalog(state)
    candidates, findings = catalog
    if operation in {"audit-subsystem", "append-findings"}:
        sid = _id(raw.get("subsystem_id"), "subsystem id")
        selected = next((sub for sub in state["subsystems"] if sub["id"] == sid), None)
        if selected is None:
            raise ReportError(f"unknown subsystem {sid}")
        target = [sid, selected.get("audit"), [f for f in state["systemic_findings"] if f["origin_subsystem_id"] == sid]]
        if operation == "audit-subsystem":
            related = [{"kind": kind, "id": identifier} for kind, catalog in (("candidate", candidates), ("finding", findings))
                       for identifier, entry in catalog.items() if entry["origin"] == sid]
            finding_ids = {item["id"] for item in related if item["kind"] == "finding"}
            effective = {event["id"] for item in related for _, event in _target_events(state, item)}
            target += [[event for event in state["outcomes"] if event["id"] in effective],
                       [row for row in state["delivery_requirements"] if row["target"] in related],
                       [row for row in state["checks"] if any(item in related for item in row["targets"]) or
                        any(finding_ids & set(ids) for ids in row["candidate_findings"].values())],
                       [row for row in state["gap_dispositions"] if row["target"] in related or
                        row["target"].get("subsystem_id") == sid]]
    elif operation == "record-gaps":
        target = []
        for selected_target in _row_targets(raw, "gaps"):
            selected, claim, _ = _gap_claim(selected_target, state, catalog=catalog)
            target.append([selected, claim, [event for event in state["gap_dispositions"] if event["target"] == selected]])
        if not target:
            raise ReportError("prepared gap publication requires targets")
    else:
        targets = [{"kind": "candidate", "id": _id(raw.get("candidate_id"), "candidate id")}] if operation == "analyze-candidate" else (
            _row_targets(raw, "events") + _row_targets(raw, "delivery_requirements"))
        if operation not in {"analyze-candidate", "record-outcome"} or not targets:
            raise ReportError("this operation does not support prepared publication")
        target = []
        for selected in sorted({_canonical(_target(value, catalog)) for value in targets}):
            item = json.loads(selected)
            record = (candidates if item["kind"] == "candidate" else findings)[item["id"]]
            linked = [findings[fid] for fid in record["record"].get("finding_ids", [])]
            related = [item] + [{"kind": "finding", "id": fid} for fid in record["record"].get("finding_ids", [])]
            effective = {event["id"] for related_target in related for _, event in _target_events(state, related_target)}
            target.append([record, linked, [event for event in state["outcomes"] if event["id"] in effective],
                           [row for row in state["delivery_requirements"] if row["target"] in related]])
        if operation == "record-outcome":
            ordered = [{"target": _target(row["target"], catalog), "type": row.get("type")}
                       for row in raw.get("events", [])]
            transitions = {"outcome_types": sorted(ordered, key=_canonical)}
            # Retain single-type prepared guards; lifecycle order affects the implementation epoch.
            if len({row["type"] for row in ordered}) > 1:
                transitions["outcome_order"] = ordered
            target.append(transitions)
    return {"operation": operation, "context_sha256": _digest(_canonical([state["systems"], context, state["excluded"]])),
            "target_sha256": _digest(_canonical(target)),
            "source_sha256": _digest(_canonical(sorted(_bound_packets(raw), key=_canonical)))}


def _publication_guard(operation: str, raw: dict[str, Any], state: dict[str, Any], current: str) -> dict[str, Any]:
    raw = dict(raw)
    prepared = raw.pop("prepared", None)
    if prepared is not None:
        if not isinstance(raw.get("expected_report_sha256"), str) or not _SHA.fullmatch(raw["expected_report_sha256"]):
            raise ReportError("prepared publication requires its original report guard")
        # Comparing semantic targets excludes freshness observations and unrelated publications.
        if prepared != _guard_view(operation, raw, state):
            raise ReportError("prepared publication conflicts with changed ownership or target")
        raw["expected_report_sha256"] = current
    return raw


def _bound_packets(value: Any) -> list[dict[str, Any]]:
    packets = []
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "source_identity":
                packets.append(_source_packet(item, "publication source"))
            else:
                packets.extend(_bound_packets(item))
    elif isinstance(value, list):
        for item in value:
            packets.extend(_bound_packets(item))
    return list({_canonical(packet): packet for packet in packets}.values())


def _append_findings(raw: dict[str, Any], state: dict[str, Any], root: Path) -> None:
    packet = _audit(raw)
    if packet["lenses"] or packet["coverage"] or packet["recommendation"]:
        raise ReportError("append-findings cannot replace lens coverage or audit conclusions")
    sub = next((item for item in state["subsystems"] if item["id"] == packet["subsystem_id"]), None)
    if sub is None or "audit" not in sub:
        raise ReportError("append-findings requires a previously audited subsystem")
    if not (packet["findings"] or packet["systemic_findings"]):
        raise ReportError("append-findings requires new findings")
    candidates, findings = _catalog(state)
    if any(row["id"] in findings for row in packet["findings"] + packet["systemic_findings"]) or any(row["id"] in candidates for row in packet["candidates"]):
        raise ReportError("follow-up IDs must be new, including historical IDs")
    required = _audit_source_preflight(packet, state, append=True)
    _verify_source_packet(root, packet["source_identity"], required)
    sub["audit"]["findings"] += packet["findings"]
    sub["audit"]["candidates"] += packet["candidates"]
    state["systemic_findings"] += [{**row, "origin_subsystem_id": sub["id"]} for row in packet["systemic_findings"]]
    for kind, records in (("candidate", packet["candidates"]), ("finding", packet["findings"] + packet["systemic_findings"])):
        for record in records:
            state["source_bindings"][f"{kind}:{record['id']}"] = {"source_identity": packet["source_identity"], "history_index": len(state["history"])}
    state["history"].append({"operation": "append", "selection": sub["id"], "packet": {key: value for key, value in packet.items() if key != "expected_report_sha256"}})


def publish_batch(*, repo_root: Path, report: Path, batch_id: str, packets: Sequence[dict[str, Any]], validate_only: bool = False) -> dict[str, Any]:
    """One guarded write and an embedded receipt make an interrupted retry unambiguous."""
    root = repo_root.resolve()
    path = _report_path(root, report, exists=True)
    data, state = _load(root, path)
    batch_id = _id(batch_id, "batch id")
    if not packets:
        raise ReportError("publication batch is empty")
    digest = _digest(_canonical(packets))
    previous = next((row for row in state["batches"] if row["id"] == batch_id), None)
    if previous:
        if previous["sha256"] != digest:
            raise ReportError("batch id already names different packets")
        return {"response_version": RESPONSE_VERSION, "published": False, "already_published": True, "receipt": previous, "report_sha256": _digest(data)}
    prior = _digest(data)
    source_guards = []
    for row in packets:
        _strict(_obj(row, "batch packet"), {"operation", "manifest"}, set(), "batch packet")
        if row["operation"] not in {"audit-subsystem", "analyze-candidate", "append-findings", "record-outcome", "record-gaps"}:
            raise ReportError("unsupported batch operation")
        prepared = _prepare_raw(row["operation"], root, path, _obj(row["manifest"], "batch manifest"), base=(data, state), in_batch=True)
        data, state = prepared["rendered"], prepared["_state"]
        source_guards += prepared["source_guards"]
    receipt = {"id": batch_id, "sha256": digest, "packets": len(packets), "recorded_at": _now()}
    state["batches"].append(receipt)
    _refresh_observation(state, root)
    _validate_state(state)
    rendered = _render(state)
    result = _finish_mutation({"path": path, "prior": prior, "rendered": rendered,
                               "report_sha256": _digest(rendered), "state_sha256": _digest(_canonical(_pack_state(state))), "source_guards": source_guards}, "publish-batch", root, validate_only)
    return {**result, "receipt": receipt}


def _prepare_raw(objective: str, root: Path, report: Path, raw: dict[str, Any], *, base: tuple[bytes, dict[str, Any]] | None = None, in_batch: bool = False) -> dict[str, Any]:
    root = root.resolve()
    path = _report_path(root, report, exists=objective != "render-report")
    if objective != "render-report":
        base = base or _load(root, path)
        raw = _publication_guard(objective, raw, base[1], _digest(base[0]))
    if objective == "render-report":
        if path.exists():
            raise ReportError("render-report refuses existing report")
        state = _map(raw, root)
        state["run_id"] = path.parent.name
        _refresh_observation(state, root)
        prior = "absent"
    elif objective in {"reconcile-map", "record-outcome", "record-preview", "edit-presentation", "append-findings", "record-gaps", "record-check"}:
        data, state = base
        prior = _digest(data)
        if raw.get("version") != MANIFEST_VERSION or raw.get("expected_report_sha256") != prior:
            raise ReportError("manifest version or expected_report_sha256 does not match current report")
        state = json.loads(json.dumps(state))
        if objective == "reconcile-map":
            state = _reconcile(raw, state, root)
        elif objective == "record-outcome":
            state = _record_outcomes(raw, state, root)
        elif objective == "append-findings":
            _append_findings(raw, state, root)
        elif objective == "record-gaps":
            _record_gaps(raw, state, root)
        elif objective == "record-check":
            _record_check(raw, state, root)
        elif objective == "edit-presentation":
            _strict(raw, {"version", "expected_report_sha256", "kind", "id", "title"}, set(), "presentation edit")
            kind, identifier = raw["kind"], raw["id"]
            _presentation_target(state, kind, identifier, _catalog(state))
            title = _text(raw["title"], "display title") if raw["title"] is not None else None
            labels = state["presentation"].get(kind, {})
            previous = labels.get(identifier)
            if title == previous:
                return {"path": path, "prior": prior, "rendered": data, "report_sha256": prior, "state_sha256": _digest(_canonical(_pack_state(state))), "unchanged": True}
            if title is None:
                labels.pop(identifier, None)
            else:
                state["presentation"][kind] = labels
                labels[identifier] = title
            state["history"].append({"operation": "presentation", "selection": identifier, "kind": kind, "before": previous, "after": title})
        else:
            _strict(raw, {"version", "expected_report_sha256", "preview"}, set(), "preview manifest")
            record = _preview_record(raw["preview"])
            if record["state"] == "verified" and record["report_sha256"] != prior:
                raise ReportError("visual verification does not name the current report revision")
            key = (record["environment"], record["capability"])
            previous = next((item for item in state["preview"] if (item["environment"], item["capability"]) == key), None)
            if previous and {k: v for k, v in previous.items() if k != "recorded_at"} == {k: v for k, v in record.items() if k != "recorded_at"}:
                return {"path": path, "prior": prior, "rendered": data, "report_sha256": prior, "state_sha256": _digest(_canonical(_pack_state(state))), "unchanged": True}
            state["preview"] = [item for item in state["preview"] if (item["environment"], item["capability"]) != key] + [record]
            state["history"].append({"operation": "preview", "selection": record["environment"], "superseded": {"preview": previous}})
        if not in_batch:
            _refresh_observation(state, root)
            _validate_state(state)
    else:
        data, state = base
        prior = _digest(data)
        packet = _audit(raw) if objective == "audit-subsystem" else _analysis(raw)
        if packet["expected_report_sha256"] != prior:
            raise ReportError("expected_report_sha256 does not match current report")
        state = json.loads(json.dumps(state))
        if objective == "audit-subsystem":
            selected = next(
                (x for x in state["subsystems"] if x["id"] == packet["subsystem_id"]),
                None,
            )
            if selected is None:
                raise ReportError(
                    f"unknown subsystem {packet['subsystem_id']}; choose one of: {', '.join(x['id'] for x in state['subsystems'])}"
                )
            packet["source_identity"] = _verify_source_packet(
                root, packet["source_identity"], _audit_source_preflight(packet, state)
            )
            historical_candidates, historical_findings = _catalog(state)
            if any(item["id"] in historical_candidates and historical_candidates[item["id"]]["origin"] != selected["id"] for item in packet["candidates"]):
                raise ReportError("audit reuses a candidate id from another owner")
            if any(item["id"] in historical_findings and historical_findings[item["id"]]["origin"] != selected["id"] for item in packet["findings"] + packet["systemic_findings"]):
                raise ReportError("audit reuses a finding id from another owner")
            previous_audit = selected.get("audit")
            previous_systemic = [
                x
                for x in state["systemic_findings"]
                if x.get("origin_subsystem_id") == selected["id"]
            ]
            previous_bindings = {
                f"{kind}:{row['id']}": state["source_bindings"][f"{kind}:{row['id']}"]
                for kind, records in (("candidate", previous_audit.get("candidates", []) if previous_audit else []),
                                      ("finding", (previous_audit.get("findings", []) if previous_audit else []) + previous_systemic))
                for row in records
            }
            state["systemic_findings"] = [
                x
                for x in state["systemic_findings"]
                if x.get("origin_subsystem_id") != selected["id"]
            ]
            known = {x["id"] for x in state["systemic_findings"]}
            known |= {
                x["id"]
                for s in state["subsystems"]
                if s["id"] != selected["id"]
                for x in s.get("audit", {}).get("findings", [])
            }
            incoming = {
                x["id"] for x in packet["findings"] + packet["systemic_findings"]
            }
            if known & incoming:
                raise ReportError("audit reuses finding ids")
            selected["state"] = "audited"
            selected["audit_scope"] = list(selected["owned_paths"])
            selected["audit"] = {
                k: v
                for k, v in packet.items()
                if k
                not in {"expected_report_sha256", "subsystem_id", "systemic_findings"}
            }
            state["systemic_findings"] += [
                {**finding, "origin_subsystem_id": selected["id"]}
                for finding in packet["systemic_findings"]
            ]
            for kind, records in (("candidate", packet["candidates"]), ("finding", packet["findings"] + packet["systemic_findings"])):
                for record in records:
                    state["source_bindings"][f"{kind}:{record['id']}"] = {"source_identity": packet["source_identity"], "history_index": len(state["history"])}
        else:
            choices = [
                x
                for s in state["subsystems"]
                for x in s.get("audit", {}).get("candidates", [])
            ]
            selected = next(
                (x for x in choices if x["id"] == packet["candidate_id"]), None
            )
            if selected is None:
                raise ReportError(
                    f"unknown candidate {packet['candidate_id']}; choose one of: {', '.join(x['id'] for x in choices) or 'none'}"
                )
            affected_ids = _current_scope(state, list(set(selected["affected_scope"]) | set(packet["affected_scope"])))
            affected_paths = sorted(
                {
                    path
                    for subsystem in state["subsystems"]
                    if subsystem["id"] in affected_ids
                    for path in subsystem["owned_paths"]
                }
            )
            if not affected_paths:
                raise ReportError("candidate affected_scope names no mapped subsystem")
            packet["source_identity"] = _verify_source_packet(root, packet["source_identity"], affected_paths)
            previous_analysis = selected.get("analysis")
            selected["state"] = packet["state"]
            selected["analysis"] = {
                k: v
                for k, v in packet.items()
                if k not in {"expected_report_sha256", "candidate_id", "state"}
            }
        history = {
            "operation": "audit" if objective == "audit-subsystem" else "analyze",
            "selection": packet["subsystem_id"]
            if objective == "audit-subsystem"
            else packet["candidate_id"],
        }
        if objective == "audit-subsystem" and previous_audit is not None:
            history["superseded"] = {
                "audit": previous_audit,
                "systemic_findings": previous_systemic,
                "source_bindings": previous_bindings,
            }
        if objective == "analyze-candidate" and previous_analysis is not None:
            history["superseded"] = {"analysis": previous_analysis}
        state["history"].append(history)
        if not in_batch:
            _refresh_observation(state, root)
            _validate_state(state)
    # Intermediate batches need a revision guard, not another full HTML rendering.
    rendered = _canonical(state) if in_batch else _render(state)
    result = {
        "path": path,
        "prior": prior,
        "rendered": rendered,
        "report_sha256": _digest(rendered),
        "state_sha256": _digest(_canonical(_pack_state(state))),
        "_state": state,
        "source_guards": _bound_packets(raw),
    }
    return result


def mutate_report(
    *,
    objective: str,
    repo_root: Path,
    report: Path,
    manifest: Path,
    validate_only: bool = False,
) -> dict[str, Any]:
    p = _prepare(objective, repo_root, report, manifest)
    return _finish_mutation(p, objective, repo_root, validate_only)


def _finish_mutation(p: dict[str, Any], objective: str, repo_root: Path, validate_only: bool) -> dict[str, Any]:
    result = {
        "response_version": RESPONSE_VERSION,
        "objective": objective,
        "validated": True,
        "published": False,
        "report": str(p["path"]),
        "report_sha256": p["report_sha256"],
        "state_sha256": p["state_sha256"],
    }
    if p.get("unchanged"):
        result["unchanged"] = True
    if validate_only or p.get("unchanged"):
        return result
    _publish_prepared(p, repo_root)
    result["published"] = True
    return result


def prepare_map(*, repo_root: Path, report: Path, output: Path | None = None) -> dict[str, Any]:
    """Prepare inventory mechanics; blank judgments keep the provisional owner unpublished."""
    root = repo_root.resolve()
    path = _report_path(root, report, exists=False)
    if path.exists():
        raise ReportError("prepare-map requires an absent report; use reconcile-map for an existing atlas")
    observed = inventory(repo_root=root)
    packet = {
        "version": MANIFEST_VERSION, "expected_report_sha256": "absent", "title": "",
        "observation_identity": observed["identity"],
        "systems": [{"id": "system", "name": ""}],
        "subsystems": [{"id": "subsystem", "system_id": "system", "name": "", "purpose": "",
                        "ownership": "", "authority": [], "callers": [], "dependencies": [], "interfaces": [],
                        "proof_seams": [], "owned_paths": observed["tracked_paths"]}],
        "excluded": [], "coverage": "", "evidence_limits": "",
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    return _write_packet(root, path, packet, output or Path("map.json"),
                         tracked_path_count=len(observed["tracked_paths"]),
                         required_fields=["title", "systems[0].name", "subsystems[0].name", "subsystems[0].purpose"])


def prepare_audit(*, repo_root: Path, report: Path, subsystem: str | Sequence[str],
                  affected_subsystems: Sequence[str] = (), paths: Sequence[str] = (),
                  output: Path | None = None, append: bool = False) -> dict[str, Any]:
    return _prepare_selections(repo_root, report, subsystem, "append-findings" if append else "audit-subsystem",
                               affected_subsystems, paths, output)


def prepare_analysis(*, repo_root: Path, report: Path, candidate: str | Sequence[str], paths: Sequence[str] = (),
                     affected_subsystems: Sequence[str] = (), output: Path | None = None) -> dict[str, Any]:
    return _prepare_selections(repo_root, report, candidate, "analyze-candidate", affected_subsystems, paths, output)


def _prepare_selections(repo_root: Path, report: Path, selections: Sequence[str], operation: str,
                        affected: Sequence[str], paths: Sequence[str], output: Path | None) -> dict[str, Any]:
    """Prepare all drafts against one revision before creating any files."""
    if isinstance(selections, str):
        selections = [selections]
    if not selections or len(set(selections)) != len(selections) or (len(selections) > 1 and output):
        raise ReportError("preparation requires distinct selections and --output only for one selection")
    root = repo_root.resolve()
    path = _report_path(root, report, exists=True)
    data, state = _load(root, path)
    revision = _digest(data)
    catalog = _catalog(state)
    subs = {sub["id"]: sub for sub in state["subsystems"]}
    extra_paths = {_rel(p, "proof path") for p in paths}
    drafts = {}
    for selection in selections:
        if operation == "analyze-candidate":
            target = _target({"kind": "candidate", "id": selection}, catalog)
            item = catalog[0][target["id"]]
            if item["historical"]:
                raise ReportError("prepare-analysis requires a current candidate")
            record = item["record"]
            scope = sorted(set(record["affected_scope"]) | set(record.get("analysis", {}).get("affected_scope", [])) | set(affected))
            owners = _current_scope(state, scope)
            prefix, key = "analysis", "candidate_id"
            fields = {"affected_scope": scope, "state": "analyzed", "summary": "", "cause": "", "recommendation": "", "proof": []}
        else:
            owners = {_id(selection, "subsystem id"), *(_id(sid, "affected subsystem id") for sid in affected)}
            if owners - set(subs):
                raise ReportError("prepare-audit names an unknown or retired subsystem")
            prefix, key = ("followup" if operation == "append-findings" else "audit"), "subsystem_id"
            fields = {"source_trace": {"summary": ""}, "lenses": [], "findings": [], "candidates": []}
        bound = sorted({p for sid in owners for p in subs[sid]["owned_paths"]} | extra_paths)
        packet = {"version": MANIFEST_VERSION, "expected_report_sha256": revision, key: selection,
                  "source_identity": _source_packet_view(root, bound), **fields}
        packet["prepared"] = _guard_view(operation, packet, state, catalog=catalog)
        destination = _packet_destination(root, path, output or Path(f"{prefix}-{selection}.json"))
        if destination in drafts or destination.exists():
            raise ReportError("prepared packet already exists; choose another output to preserve its judgments")
        drafts[destination] = packet, {key: selection, "source_paths": bound}
    prepared = [_write_packet(root, path, packet, dest, **info) for dest, (packet, info) in drafts.items()]
    return prepared[0] if len(prepared) == 1 else {"response_version": RESPONSE_VERSION, "packets": prepared}


def _packet_destination(root: Path, report_path: Path, destination: Path) -> Path:
    if not destination.is_absolute():
        destination = (report_path.parent if len(destination.parts) == 1 else root) / destination
    destination = destination.resolve()
    if destination.parent != report_path.parent or destination.suffix != ".json":
        raise ReportError("prepared packet must be a JSON file in the report directory")
    return destination


def _write_packet(root: Path, report_path: Path, packet: dict[str, Any], destination: Path, **selection: Any) -> dict[str, Any]:
    destination = _packet_destination(root, report_path, destination)
    try:
        with destination.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(packet, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    except FileExistsError as exc:
        raise ReportError("prepared packet already exists; choose another output to preserve its judgments") from exc
    return {"response_version": RESPONSE_VERSION, "prepared": True, "published": False,
            "packet": str(destination), "report_sha256": packet["expected_report_sha256"], **selection}


def _parse_target(value: str, catalog: _Catalog) -> dict[str, str]:
    kind, separator, identifier = value.partition(":")
    if not separator:
        raise ReportError("target must be candidate:ID or finding:ID")
    return _target({"kind": kind, "id": identifier}, catalog)


def _source_packet_view(root: Path, paths: Sequence[str]) -> dict[str, Any]:
    return {key: value for key, value in source_identity(repo_root=root, paths=paths).items() if key != "response_version"}


def prepare_outcomes(*, repo_root: Path, report: Path, targets: Sequence[str], outcome_type: str | None = None,
                     outcome_types: Sequence[str] = (), paths: Sequence[str] = (), output: Path | None = None,
                     check_ids: Sequence[str] = ()) -> dict[str, Any]:
    """Prepare one guarded lifecycle packet in requested type order, then target order."""
    root = repo_root.resolve()
    path = _report_path(root, report, exists=True)
    data, state = _load(root, path)
    catalog = _catalog(state)
    selected = [_parse_target(value, catalog) for value in targets]
    if not selected or len({_canonical(target) for target in selected}) != len(selected):
        raise ReportError("prepare-outcomes requires distinct targets")
    if outcome_type is not None and outcome_types:
        raise ReportError("prepare-outcomes accepts outcome_type or outcome_types, not both")
    if isinstance(outcome_types, str) or not isinstance(outcome_types, Sequence):
        raise ReportError("outcome_types must be a sequence of outcome type strings")
    kinds = [outcome_type] if outcome_type is not None else list(outcome_types)
    supported = {"implemented", "verified", "deferred", "reopened", "committed", "deployed"}
    if not kinds or any(not isinstance(kind, str) or kind not in supported for kind in kinds):
        raise ReportError(f"prepare-outcomes requires supported outcome types; choose one or more of: {', '.join(sorted(supported))}")
    if len(kinds) != len(set(kinds)):
        raise ReportError("prepare-outcomes requires distinct outcome types in lifecycle order")
    checks = {row["id"]: row for row in state["checks"]}
    if check_ids and ("verified" not in kinds or len(set(check_ids)) != len(check_ids) or set(check_ids) - set(checks)):
        raise ReportError("--check requires known, distinct receipts and verified outcomes")
    shared_paths = {_rel(p, "proof path") for p in paths}
    bound = set()
    rows = [(kind, target) for kind in kinds for target in selected]
    packet = {"version": MANIFEST_VERSION, "expected_report_sha256": _digest(data), "events": [
        {"id": f"{target['kind']}-{target['id']}-{kind}-{len(state['outcomes']) + index + 1}", "target": target,
         "type": kind, "summary": "", "evidence": []} for index, (kind, target) in enumerate(rows)]}
    for event in packet["events"]:
        kind = event["type"]
        event_paths = set(_outcome_required_paths(state, event, catalog)) | shared_paths
        if check_ids and kind == "verified":
            applicable = [check_id for check_id in check_ids if event["target"] in checks[check_id]["targets"]]
            if not applicable:
                raise ReportError(f"verified event for {event['target']['kind']}:{event['target']['id']} has no supplied verification receipt")
            event["check_ids"] = applicable
            event["evidence"] = [f"Check {check_id}: {checks[check_id]['log']['path']}" for check_id in applicable]
            event_paths.update(p for check_id in applicable for p in checks[check_id]["source_identity"]["paths"])
        if kind in {"implemented", "verified"} or shared_paths:
            bound.update(event_paths)
            event["source_identity"] = _source_packet_view(root, sorted(event_paths))
        if kind in {"committed", "deployed"}:
            event["reference"] = ""
        if kind == "deployed":
            event["destination"] = ""
    packet["prepared"] = _guard_view("record-outcome", packet, state, catalog=catalog)
    return _write_packet(root, path, packet, output or Path(f"outcomes-{'-'.join(kinds)}.json"),
                         targets=selected, outcome_types=kinds, source_paths=sorted(bound))


def prepare_gaps(*, repo_root: Path, report: Path, findings: Sequence[str] = (), lenses: Sequence[str] = (),
                 paths: Sequence[str] = (), output: Path | None = None) -> dict[str, Any]:
    root = repo_root.resolve()
    path = _report_path(root, report, exists=True)
    data, state = _load(root, path)
    catalog = _catalog(state)
    targets = [{"kind": "finding", "id": identifier} for identifier in findings]
    for value in lenses:
        sid, separator, lens = value.partition(":")
        if not separator:
            raise ReportError("--lens requires SUBSYSTEM:CLASS")
        targets.append({"kind": "lens", "subsystem_id": sid, "class": lens})
    if not targets or len({_canonical(target) for target in targets}) != len(targets):
        raise ReportError("prepare-gaps requires distinct gap targets")
    shared_paths = {_rel(p, "proof input") for p in paths}
    bound = set()
    packet = {"version": MANIFEST_VERSION, "expected_report_sha256": _digest(data), "gaps": [
        {"id": f"gap-{_digest(_canonical(target))[:16]}-{len(state['gap_dispositions']) + index + 1}", "target": target, "disposition": "narrowed",
         "summary": "", "evidence": [], "remaining_question": "", "revisit_when": ""} for index, target in enumerate(targets)]}
    for row in packet["gaps"]:
        row_paths = set(_gap_claim(row["target"], state, catalog=catalog)[2]) | shared_paths
        bound.update(row_paths)
        row["source_identity"] = _source_packet_view(root, sorted(row_paths))
    packet["prepared"] = _guard_view("record-gaps", packet, state, catalog=catalog)
    return _write_packet(root, path, packet, output or Path("gaps.json"), targets=targets, source_paths=sorted(bound))


def _presentation_target(state: dict[str, Any], kind: object, identifier: object, catalog: _Catalog) -> None:
    kind = _text(kind, "presentation kind")
    identifier = _id(identifier, "presentation id")
    if kind == "subsystem":
        ids = {sub["id"] for sub in state["subsystems"] + state["retired_subsystems"]}
    elif kind in {"candidate", "finding"}:
        ids = set(catalog[0 if kind == "candidate" else 1])
    else:
        raise ReportError("presentation kind must be subsystem, candidate, or finding")
    if identifier not in ids:
        raise ReportError("presentation edit names an unknown id")


def _validate_presentation(state: dict[str, Any], catalog: _Catalog) -> None:
    presentation = _obj(state["presentation"], "presentation labels")
    if set(presentation) - {"subsystem", "candidate", "finding"}:
        raise ReportError("unknown presentation kind")
    for record in state["history"]:
        if record.get("operation") == "presentation":
            _strict(record, {"operation", "selection", "kind", "before", "after"}, set(), "presentation history")
            _presentation_target(state, record["kind"], record["selection"], catalog)
            for key in ("before", "after"):
                if record[key] is not None:
                    _text(record[key], "presentation history title")
    for kind, entries in presentation.items():
        for identifier, title in _obj(entries, "presentation entries").items():
            _presentation_target(state, kind, identifier, catalog)
            _text(title, "display title")


def _display_title(state: dict[str, Any], kind: str, identifier: str, original: str) -> str:
    return state["presentation"].get(kind, {}).get(identifier, original)


def edit_presentation(*, repo_root: Path, report: Path, kind: str, identifier: str,
                      title: str | None, validate_only: bool = False) -> dict[str, Any]:
    data, _ = _load(repo_root.resolve(), report)
    raw = {"version": MANIFEST_VERSION, "expected_report_sha256": _digest(data), "kind": kind, "id": identifier, "title": title}
    return _finish_mutation(_prepare_raw("edit-presentation", repo_root, report, raw), "edit-presentation", repo_root, validate_only)


def record_preview(*, repo_root: Path, report: Path, environment: str, capability: str,
                   state: str, reason: str, evidence: Sequence[str], viewed_report_sha256: str | None = None,
                   validate_only: bool = False) -> dict[str, Any]:
    data, _ = _load(repo_root.resolve(), report)
    preview = {"environment": environment, "capability": capability, "state": state, "reason": reason, "evidence": list(evidence)}
    if viewed_report_sha256 is not None:
        preview["report_sha256"] = viewed_report_sha256
    raw = {"version": MANIFEST_VERSION, "expected_report_sha256": _digest(data), "preview": preview}
    result = _finish_mutation(_prepare_raw("record-preview", repo_root, report, raw), "record-preview", repo_root, validate_only)
    result["preview_state"] = state
    return result


def _publish_prepared(p: dict[str, Any], repo_root: Path) -> None:
    path = p["path"]
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_name("report.lock")
    try:
        lock_fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as exc:
        raise ReportError("another report writer is active", stage="publish") from exc
    try:
        os.close(lock_fd)
        if (p["prior"] == "absent" and path.exists()) or (
            p["prior"] != "absent"
            and (not path.is_file() or _digest(path.read_bytes()) != p["prior"])
        ):
            raise ReportError("report changed before publication", stage="publish")
        for packet in p.get("source_guards", []):
            _verify_source_packet(repo_root.resolve(), packet, packet["paths"])
        fd, temp = tempfile.mkstemp(prefix="report-", suffix=".tmp", dir=path.parent)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(p["rendered"])
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
        if _digest(path.read_bytes()) != p["report_sha256"]:
            raise ReportError("published report failed read-back", stage="read-back")
        _load(repo_root.resolve(), path)
    finally:
        lock.unlink(missing_ok=True)


def refresh_report(*, repo_root: Path, report: Path) -> dict[str, Any]:
    root = repo_root.resolve()
    data, state = _load(root, report)
    _refresh_observation(state, root)
    _validate_state(state)
    rendered = _render(state)
    path = _report_path(root, report, exists=True)
    _publish_prepared({"path": path, "prior": _digest(data), "rendered": rendered, "report_sha256": _digest(rendered)}, root)
    return {"response_version": RESPONSE_VERSION, "refreshed": True, "report": str(path), "report_sha256": _digest(rendered), "state_sha256": _digest(_canonical(_pack_state(state))), "freshness": state["freshness"], "map_drift": state["map_drift"]}


def rebuild_view(*, repo_root: Path, report: Path) -> dict[str, Any]:
    """Regenerate a trusted current-format report's HTML from its saved state."""
    root = repo_root.resolve()
    path = _report_path(root, report, exists=True)
    data = path.read_bytes()
    state = _embedded_state(data)
    rendered = _render(state)
    report_sha = _digest(rendered)
    changed = rendered != data
    if changed:
        _publish_prepared({"path": path, "prior": _digest(data), "rendered": rendered, "report_sha256": report_sha}, root)
    return {"response_version": RESPONSE_VERSION, "rebuilt": changed, "report": str(path),
            "report_sha256": report_sha, "state_sha256": _digest(_canonical(_pack_state(state)))}


def _outstanding(work: dict[str, Any]) -> bool:
    return work["status"] in {"open", "implemented", "verification changed"} or work["commit_pending"] or bool(work["deployment_pending"])


def _summary(state: dict[str, Any], catalog: _Catalog, gap_rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    candidates, findings = catalog
    works = [_work_status(state, {"kind": "candidate", "id": cid}, catalog=catalog) for cid in candidates]
    finding_works = [_work_status(state, {"kind": "finding", "id": fid}, catalog=catalog) for fid in findings]
    deliveries = [_work_status(state, row["target"], catalog=catalog) for row in state["delivery_requirements"]]
    dispositions = dict.fromkeys(("open", "closed", "narrowed", "deferred"), 0)
    for row in gap_rows:
        dispositions[row["disposition"]] += 1
    return {
        "mapped_subsystems": len(state["subsystems"]), "retired_subsystems": len(state["retired_subsystems"]),
        "previously_audited": sum("audit" in sub for sub in state["subsystems"]),
        "current_audits": sum("audit" in sub and state["freshness"][sub["id"]] == "fresh" for sub in state["subsystems"]),
        "changed_subsystems": sum(value == "changed" for value in state["freshness"].values()),
        "candidate_ids": len(candidates), "historical_candidates": sum(item["historical"] for item in candidates.values()),
        "outstanding_candidates": sum(_outstanding(work) for work in works),
        "verified_candidates": sum(work["status"] == "verified" for work in works),
        "deferred_candidates": sum(work["status"] == "deferred" for work in works),
        "outstanding_findings": sum(_outstanding(work) for work in finding_works),
        "verified_findings": sum(work["status"] == "verified" for work in finding_works),
        "delivery_pending": sum(work["commit_pending"] or bool(work["deployment_pending"]) for work in deliveries),
        "finding_counts": {kind: sum(not item["historical"] and item["record"]["kind"] == kind for item in findings.values()) for kind in ("defect", "opportunity", "retained complexity", "gap")},
        "coverage": _coverage_counts(state),
        "gap_dispositions": dispositions,
    }


def _reconciliation_revisions(state: dict[str, Any]) -> dict[int, tuple[dict[str, Any], dict[str, Any]]]:
    def definitions(values: object) -> dict[str, Any]:
        if not isinstance(values, list):
            raise ReportError("retained map subsystems must be a list")
        records = [_subsystem({key: value for key, value in _obj(record, "retained subsystem").items()
                               if key not in {"state", "audit", "map_source", "audit_scope"}}, "retained subsystem") for record in values]
        result = {record["id"]: record for record in records}
        if len(result) != len(records):
            raise ReportError("retained map has duplicate subsystem ids")
        return result

    after = definitions(state["subsystems"])
    revisions = {}
    # Every reconciliation retains the complete map immediately before its change.
    # The next retained map (or current map for the last change) is its result.
    for index in range(len(state["history"]) - 1, -1, -1):
        stored = _obj(state["history"][index], "history record")
        _text(stored.get("operation"), "history operation")
        _text(stored.get("selection"), "history selection")
        if stored["operation"] != "reconcile":
            continue
        prior = _obj(stored.get("superseded"), "retained reconciliation")
        before = definitions(_obj(prior.get("map"), "retained map").get("subsystems"))
        if not isinstance(stored.get("ownership_changes"), list):
            raise ReportError("retained ownership changes must be a list")
        for change in stored["ownership_changes"]:
            change = _obj(change, "retained ownership change")
            _strict(change, {"path", "owner", "reason"}, set(), "retained ownership change")
            _rel(change["path"], "retained ownership path")
            _text(change["reason"], "retained ownership reason")
            if change["owner"] is not None:
                _id(change["owner"], "retained owner")
        for sid, retirement in _obj(stored.get("retirements"), "retained retirements").items():
            _id(sid, "retained retirement id")
            retirement = _obj(retirement, "retained retirement")
            _strict(retirement, {"replacement_ids", "reason"}, set(), "retained retirement")
            _texts(retirement["replacement_ids"], "retained replacements")
            _text(retirement["reason"], "retained retirement reason")
        revisions[index] = (before, after)
        after = before
    return revisions


def _inspection_history(state: dict[str, Any], rows: list[dict[str, Any]], *, subsystem: str | None,
                        candidate: str | None, finding: str | None, paths: Sequence[str],
                        outstanding: bool, detail: bool, matched_subsystems: Sequence[str] = ()) -> list[dict[str, Any]]:
    candidates, findings = _catalog(state)
    targets = {(row["target"]["kind"], row["target"]["id"]) for row in rows}
    if candidate:
        targets.add(("candidate", candidate))
    if finding:
        targets.add(("finding", finding))
    for kind, identifier in list(targets):
        if kind == "candidate":
            targets.update(("finding", fid) for fid in candidates[identifier]["record"]["finding_ids"])
    selected_subsystems = set(matched_subsystems) | ({subsystem} if subsystem else set())
    owners = set(selected_subsystems)
    bound_paths = set()
    for kind, identifier in targets:
        item = (candidates if kind == "candidate" else findings)[identifier]
        owners.add(item["origin"])
        owners.update(item["record"]["affected_scope"])
        owners.update(item["record"].get("analysis", {}).get("affected_scope", []))
        bound_paths.update(item["audit_source"]["paths"])
        bound_paths.update(_required_paths(state, item["record"]))
    # Keep every retired boundary in a selected target's replacement chain relevant.
    retired = {sub["id"]: sub["retirement"]["replacement_ids"] for sub in state["retired_subsystems"]}
    pending = list(owners)
    while pending:
        for replacement in retired.get(pending.pop(), []):
            if replacement not in owners:
                owners.add(replacement)
                pending.append(replacement)
    filtered = bool(subsystem or candidate or finding or paths or outstanding)

    def path_matches(path: str) -> bool:
        return path in bound_paths or any(path == prefix or path.startswith(prefix.rstrip("/") + "/") for prefix in paths)

    def owner_matches(record: dict[str, Any]) -> bool:
        return record["id"] in owners or any(path_matches(path) for path in record.get("owned_paths", []))

    map_revisions = _reconciliation_revisions(state)
    entries = []
    for index, stored in enumerate(state["history"]):
        prior = stored.get("superseded", {})
        old_findings = prior.get("audit", {}).get("findings", []) + prior.get("systemic_findings", [])
        related = {("candidate", item["id"]) for item in prior.get("audit", {}).get("candidates", [])}
        related.update(("finding", item["id"]) for item in old_findings)
        appended = stored.get("packet", {}) if stored["operation"] == "append" else {}
        related.update(("finding", item["id"]) for item in appended.get("findings", []) + appended.get("systemic_findings", []))
        related.update(("candidate", item["id"]) for item in appended.get("candidates", []))
        checks = [row for row in state["checks"] if row["id"] == stored.get("check_id")]
        for check in checks:
            for target in check["targets"]:
                related.add((target["kind"], target["id"]))
                if target["kind"] == "candidate":
                    related.update(("finding", identifier) for identifier in check["candidate_findings"][target["id"]])
        gap_events = [row for row in state["gap_dispositions"] if row["id"] in stored.get("gap_ids", [])]
        gap_related = any(row["target"].get("subsystem_id") in owners for row in gap_events)
        related.update(("finding", row["target"]["id"]) for row in gap_events if row["target"]["kind"] == "finding")
        for event in state["outcomes"]:
            if event["id"] in stored.get("outcome_ids", []):
                related.add((event["target"]["kind"], event["target"]["id"]))
                related.update(("finding", identifier) for identifier in event.get("finding_ids", []))
        requirements = stored.get("delivery_requirements", []) + prior.get("delivery_requirements", [])
        related.update((row["target"]["kind"], row["target"]["id"]) for row in requirements)
        affected_owners = set()
        if index in map_revisions:
            before, after = map_revisions[index]
            affected_owners = {sid for sid in before.keys() | after.keys() if before.get(sid) != after.get(sid)}
        reconciliation = stored["operation"] == "reconcile" and (
            bool(affected_owners & owners) or any(path_matches(change["path"]) for change in stored["ownership_changes"]))
        presentation = stored["operation"] == "presentation"
        selected_label = presentation and ((stored["kind"], stored["selection"]) in targets or
                                            stored["kind"] == "subsystem" and stored["selection"] in owners)
        if filtered and presentation and not selected_label:
            continue
        selection_match = (stored["operation"] == "analyze" and ("candidate", stored["selection"]) in targets) or (
            stored["operation"] in {"audit", "append"} and stored["selection"] in selected_subsystems)
        if filtered and not selection_match and not related & targets and not reconciliation and not selected_label and not gap_related:
            continue
        entry = dict(stored)
        if filtered and detail:
            entry.pop("superseded", None)
            if appended:
                entry["packet"] = {**appended, **{key: [row for row in appended[key] if ("candidate" if key == "candidates" else "finding", row["id"]) in targets]
                                                    for key in ("findings", "systemic_findings", "candidates")}}
            if checks:
                entry["checks"] = checks
            if gap_events:
                entry["gap_dispositions"] = [row for row in gap_events if (row["target"]["kind"] == "finding" and ("finding", row["target"]["id"]) in targets) or row["target"].get("subsystem_id") in owners]
            revision = next((item for item in prior.get("audit", {}).get("candidates", []) if item["id"] == candidate), None)
            if revision is not None:
                entry["candidate_revision"] = {**revision, "source_identity": prior["source_bindings"][f"candidate:{revision['id']}"]["source_identity"]}
            if "analysis" in prior:
                entry["prior_analysis"] = prior["analysis"]
            relevant_findings = [item for item in old_findings if ("finding", item["id"]) in targets]
            if relevant_findings:
                entry["finding_revisions"] = [{**item, "source_identity": prior["source_bindings"][f"finding:{item['id']}"]["source_identity"]}
                                              for item in relevant_findings]
            if requirements:
                entry["delivery_requirements"] = [row for row in stored.get("delivery_requirements", []) if (row["target"]["kind"], row["target"]["id"]) in targets]
                entry["prior_delivery_requirements"] = [row for row in prior.get("delivery_requirements", []) if (row["target"]["kind"], row["target"]["id"]) in targets]
            if stored["operation"] == "reconcile":
                entry["affected_subsystems"] = sorted(affected_owners & owners)
                entry["subsystems"] = [record for sid, record in after.items() if sid in affected_owners and owner_matches(record)]
                entry["prior_subsystems"] = [record for record in before.values() if owner_matches(record)]
                entry["ownership_changes"] = [change for change in stored["ownership_changes"] if change["owner"] in owners or path_matches(change["path"])]
                entry["retirements"] = {sid: record for sid, record in stored["retirements"].items() if sid in owners}
        elif not detail:
            entry.pop("superseded", None)
            entry.pop("packet", None)
        entries.append(entry)
    return entries


def _inspection_sources(value: Any, *, include_fingerprints: bool, limit: int, offset: int) -> Any:
    """Project source evidence without changing stored packets or proof inputs."""
    if isinstance(value, list):
        return [_inspection_sources(item, include_fingerprints=include_fingerprints, limit=limit, offset=offset) for item in value]
    if not isinstance(value, dict):
        return value
    if {"paths", "fingerprints"} <= value.keys():
        paths = value["paths"]
        page = paths[offset:offset + limit]
        if include_fingerprints and offset == 0 and len(paths) <= limit:
            return dict(value)
        result = {key: _inspection_sources(item, include_fingerprints=include_fingerprints, limit=limit, offset=offset)
                  for key, item in value.items() if key not in {"paths", "fingerprints"}}
        result.update(paths=page, paths_total=len(paths), paths_offset=offset, paths_limit=limit,
                      paths_has_more=offset + limit < len(paths), fingerprints_total=len(value["fingerprints"]),
                      fingerprints_included=include_fingerprints)
        if include_fingerprints:
            result["fingerprints"] = {path: value["fingerprints"][path] for path in page}
        return result
    result = {key: _inspection_sources(item, include_fingerprints=include_fingerprints, limit=limit, offset=offset)
              for key, item in value.items()}
    for key in {"changed_paths", "owned_paths", "audit_scope", "matching_paths", "added_paths", "removed_paths", "unowned_paths", "missing_owned_paths"} & value.keys():
        paths = value[key]
        if isinstance(paths, list) and f"{key}_total" not in value and not (include_fingerprints and offset == 0 and len(paths) <= limit):
            result.update({key: paths[offset:offset + limit], f"{key}_total": len(paths), f"{key}_offset": offset,
                           f"{key}_limit": limit, f"{key}_has_more": offset + limit < len(paths)})
    return result


def _subsystem_inspection(state: dict[str, Any], sub: dict[str, Any], root: Path, paths: Sequence[str], limit: int,
                          revisions: dict[int, tuple[dict[str, Any], dict[str, Any]]], *, source_offset: int = 0) -> dict[str, Any] | None:
    packet = sub.get("audit", {}).get("source_identity") or sub["map_source"]
    bound = set(packet["paths"]) | set(sub["owned_paths"])
    matching = sorted(path for path in bound if not paths or any(path == prefix or path.startswith(prefix.rstrip("/") + "/") for prefix in paths))
    if paths and not matching:
        return None
    historical = sub["id"] not in state["source_changes"]
    observed = state["source_changes"].get(sub["id"])
    if observed is None:
        since = max((index for index, item in enumerate(state["history"]) if item["operation"] == "audit" and item["selection"] == sub["id"]), default=-1)
        owners = {sub["id"]} | _current_scope(state, [sub["id"]])
        observed = _structure_observation(_packet_observation(root, packet), sorted(owners), since, revisions)
    changed = observed["changed_paths"]
    return {"subsystem_id": sub["id"], "name": sub["name"], "display_name": _display_title(state, "subsystem", sub["id"], sub["name"]), "state": sub["state"], "historical": historical,
            "source_sha256": packet["sha256"], "matching_paths": matching[source_offset:source_offset + limit],
            "matching_paths_total": len(matching), "matching_paths_offset": source_offset, "matching_paths_limit": limit,
            "matching_paths_has_more": source_offset + limit < len(matching),
            "source_changes": {**observed, "changed_paths": changed[source_offset:source_offset + limit],
                               "changed_paths_total": len(changed), "changed_paths_offset": source_offset,
                               "changed_paths_limit": limit, "changed_paths_has_more": source_offset + limit < len(changed)}}


def inspect_report(*, repo_root: Path, report: Path, full: bool = False,
                   subsystem: str | None = None, candidate: str | None = None, finding: str | None = None,
                   changed_paths: Sequence[str] = (), outstanding: bool = False, history: bool = False,
                   limit: int = 20, offset: int = 0, detail: bool = True, gaps: bool = False,
                   include_fingerprints: bool = False, source_limit: int | None = None, source_offset: int = 0) -> dict[str, Any]:
    data, state = _load(repo_root.resolve(), report)
    result = {
        "response_version": RESPONSE_VERSION,
        "report_version": REPORT_VERSION,
        "state_version": STATE_VERSION,
        "report_sha256": _digest(data),
        "state_sha256": _digest(_canonical(_pack_state(state))),
    }
    selected = bool(subsystem or candidate or finding or changed_paths or outstanding or history or gaps)
    if gaps and (candidate or changed_paths or outstanding or history):
        raise ReportError("gap view supports subsystem/finding filters and pagination")
    if full:
        if selected:
            raise ReportError("--full cannot be combined with selection filters")
        result["state"] = state
        return result
    if limit < 1 or limit > 100 or offset < 0:
        raise ReportError("inspection limit must be 1..100 and offset nonnegative")
    source_page_limit = 20 if source_limit is None else source_limit
    if type(source_page_limit) is not int or source_page_limit < 1 or source_page_limit > 100 or source_offset < 0:
        raise ReportError("inspection source limit must be 1..100 and source offset nonnegative")
    observation_path_limit = limit if source_limit is None else source_page_limit
    root = repo_root.resolve()
    _refresh_observation(state, root)
    catalog = _catalog(state)
    candidates, findings = catalog
    all_gaps = _gap_rows(state, catalog)
    revisions = _reconciliation_revisions(state)
    subs = {sub["id"]: sub for sub in state["subsystems"] + state["retired_subsystems"]}
    if subsystem is not None and subsystem not in subs:
        raise ReportError(f"unknown subsystem {subsystem}")
    if candidate is not None and candidate not in candidates:
        raise ReportError(f"unknown candidate {candidate}")
    if finding is not None and finding not in findings:
        raise ReportError(f"unknown finding {finding}")
    paths = [_rel(path, "changed path") for path in changed_paths]
    rows = []
    for kind, records in (("candidate", candidates), ("finding", findings)):
        for identifier, item in sorted(records.items()):
            if candidate is not None and (kind != "candidate" or identifier != candidate):
                continue
            if finding is not None and (kind != "finding" or identifier != finding):
                continue
            scope = set(item["record"]["affected_scope"]) | set(item["record"].get("analysis", {}).get("affected_scope", []))
            if subsystem is not None and item["origin"] != subsystem and subsystem not in scope | _current_scope(state, sorted(scope)):
                continue
            if item["historical"] and not (history or candidate or finding or subsystem or outstanding):
                continue
            bound = set(item.get("audit_source", {}).get("paths", []))
            bound |= set(item["record"].get("analysis", {}).get("source_identity", {}).get("paths", []))
            bound |= set(_required_paths(state, item["record"]))
            if item["origin"] in subs:
                bound |= set(subs[item["origin"]]["owned_paths"])
            target = {"kind": kind, "id": identifier}
            work = _work_status(state, target, catalog=catalog)
            applicable_outcomes = [event for event in reversed(state["outcomes"]) if event["id"] in work["outcome_ids"]]
            bound |= {path for event in applicable_outcomes for path in event.get("source_identity", {}).get("paths", [])}
            if paths and not any(bound_path == path or bound_path.startswith(path.rstrip("/") + "/") for path in paths for bound_path in bound):
                continue
            if outstanding and not _outstanding(work):
                continue
            row = {"target": target, "title": item["record"]["title"], "display_title": _display_title(state, kind, identifier, item["record"]["title"]), "subsystem_id": item["origin"], "historical": item["historical"], "work": work}
            observed_outcomes = [event for event in applicable_outcomes if event["id"] in state["outcome_source_changes"] and (not paths or any(bound_path == path or bound_path.startswith(path.rstrip("/") + "/") for path in paths for bound_path in set(event["source_identity"]["paths"]) | set(state["outcome_source_changes"][event["id"]]["changed_paths"])))]
            row["outcome_source_changes"] = {event["id"]: state["outcome_source_changes"][event["id"]] for event in observed_outcomes[:limit]}
            row.update(outcome_observations_total=len(observed_outcomes), outcome_observations_has_more=len(observed_outcomes) > limit)
            if kind == "candidate":
                row.update(analysis_state=item["record"]["state"], source_changes=state["candidate_source_changes"].get(identifier))
                if row["source_changes"] is None:
                    row["source_changes"] = _candidate_observations(state, item, root, revisions)
            else:
                packet = item["audit_source"]
                row["source_changes"] = _finding_observations(state, item, root, revisions)
                if detail and (finding or subsystem):
                    row["audit_source_identity"] = packet
            if detail and (candidate or finding or subsystem):
                row["record"] = item["record"]
                row.update(outcomes=applicable_outcomes[:limit], outcomes_total=len(applicable_outcomes), outcomes_has_more=len(applicable_outcomes) > limit)
                if kind == "candidate":
                    row["findings"] = [findings[fid]["record"] for fid in item["record"]["finding_ids"]]
            rows.append(row)
    subsystem_rows = []
    if not selected:
        for sub in state["subsystems"]:
            view = _subsystem_view(state, sub, catalog=catalog, gap_rows=all_gaps)
            subsystem_rows.append({"subsystem_id": sub["id"], "display_name": _display_title(state, "subsystem", sub["id"], sub["name"]),
                                   "audit_status": view["progress"], "freshness": state["freshness"][sub["id"]],
                                   "work_counts": {key: count for key, count in view["counts"].items() if count}})
    if paths or subsystem is not None:
        selected_owners = None
        if candidate or finding:
            item = (candidates if candidate else findings)[candidate or finding]
            scope = set(item["record"]["affected_scope"]) | set(item["record"].get("analysis", {}).get("affected_scope", [])) | {item["origin"]}
            selected_owners = scope | _current_scope(state, sorted(scope))
        for sid, sub in sorted(subs.items()):
            if subsystem is not None and sid != subsystem:
                continue
            if sid not in state["source_changes"] and not (history or subsystem is not None):
                continue
            if selected_owners is not None and sid not in selected_owners:
                continue
            observed_subsystem = _subsystem_inspection(state, sub, root, paths, observation_path_limit, revisions, source_offset=source_offset)
            if observed_subsystem is not None:
                subsystem_rows.append(observed_subsystem)
    result.update(summary=_summary(state, catalog, all_gaps), observed_at=state["observed_at"], rows=rows[offset:offset + limit], total=len(rows), offset=offset, limit=limit, has_more=offset + limit < len(rows),
                  subsystems=subsystem_rows[offset:offset + limit], subsystems_total=len(subsystem_rows), subsystems_has_more=offset + limit < len(subsystem_rows))
    result["map_drift"] = dict(state["map_drift"])
    result["map_drift"]["totals"] = {key: len(value) for key, value in state["map_drift"].items() if isinstance(value, list)}
    result["preview"] = state["preview"]
    if gaps:
        gap_rows = [row for row in all_gaps if
                    (not finding or row["target"] == {"kind": "finding", "id": finding}) and
                    (not subsystem or row["target"].get("subsystem_id") == subsystem or
                     (row["target"]["kind"] == "finding" and subsystem in _current_scope(state, findings[row["target"]["id"]]["record"]["affected_scope"])))]
        if not detail:
            gap_rows = [{**{key: value for key, value in row.items() if key != "evidence"},
                         "evidence_count": len(row["evidence"])} for row in gap_rows]
        result.update(gaps=gap_rows[offset:offset + limit], gaps_total=len(gap_rows), gaps_has_more=offset + limit < len(gap_rows))
    if subsystem and detail:
        result["subsystem"] = subs[subsystem]
        selected_subsystem = _subsystem_inspection(state, subs[subsystem], root, [], observation_path_limit, revisions, source_offset=source_offset)
        result["source_changes"] = selected_subsystem["source_changes"]
    if history:
        entries = _inspection_history(state, rows, subsystem=subsystem, candidate=candidate, finding=finding,
                                      paths=paths, outstanding=outstanding, detail=detail, matched_subsystems=[sub["subsystem_id"] for sub in subsystem_rows])
        result.update(history=entries[offset:offset + limit], history_total=len(entries), history_has_more=offset + limit < len(entries))
    result["source_projection"] = {"include_fingerprints": include_fingerprints, "limit": source_page_limit, "offset": source_offset,
                                   "complete_state_available": "--full"}
    return _inspection_sources(result, include_fingerprints=include_fingerprints, limit=source_page_limit, offset=source_offset)


def status_report(*, repo_root: Path, report: Path, **filters: Any) -> dict[str, Any]:
    return inspect_report(repo_root=repo_root, report=report, full=False, detail=False, **filters)


def check_report(*, repo_root: Path, report: Path) -> dict[str, Any]:
    data, state = _load(repo_root.resolve(), report)
    ids, references, commands = [], [], []

    class Surface(HTMLParser):
        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            attributes = dict(attrs)
            if attributes.get("id"):
                ids.append(attributes["id"])
            if attributes.get("href", "").startswith("#"):
                references.append(attributes["href"][1:])
            for value in attributes.values():
                if value:
                    references.extend(re.findall(r"url\(#([^)]*)\)", value))
            if attributes.get("data-copy"):
                commands.append(attributes["data-copy"])

    Surface().feed(data.decode("utf-8"))
    if len(ids) != len(set(ids)) or set(references) - set(ids):
        raise ReportError("report has duplicate ids or unresolved anchors", stage="check-report")
    catalog = _catalog(state)
    candidates, findings = catalog
    navigation = {"overview", "architecture", "subsystems", "audits", "findings", "candidates", "outcomes", "gaps", "evidence", "history"}
    navigation |= {"coverage", "pending", "verified", "reassess", "unaudited"}
    navigation |= {f"system-{system['id']}" for system in state["systems"]}
    navigation |= {f"subsystem-{sub['id']}" for sub in state["subsystems"]}
    required_ids = navigation | {"search", "entity-filter", "state-filter", "filter-count", "audit-codebase-state", "arrow"}
    required_ids |= {f"audit-{sub['id']}" for sub in state["subsystems"] if "audit" in sub}
    required_ids |= {f"candidate-{cid}" for cid in candidates} | {f"finding-{fid}" for fid in findings}
    required_ids |= {f"work-{item['target']['kind']}-{item['target']['id']}" for item in state["outcomes"] + state["delivery_requirements"]}
    required_ids |= {f"outcome-{event['id']}" for event in state["outcomes"]}
    navigation |= {f"candidate-{cid}" for cid, change in state["candidate_source_changes"].items() if change["scope"]["freshness"] == "changed"}
    navigation |= {f"outcome-{eid}" for eid, change in state["outcome_source_changes"].items() if change["freshness"] == "changed"}
    revisions = _reconciliation_revisions(state)
    navigation |= {f"finding-{fid}" for fid, item in findings.items() if not item["historical"] and
                   state["finding_source_changes"][fid]["scope"]["freshness"] == "changed"}
    for cid, item in candidates.items():
        comparison = item["record"].get("analysis", {}).get("comparison") or item["record"].get("comparison")
        if comparison and not item["historical"]:
            for side in ("before", "after"):
                marker = f"{cid}-{side}-arrow"
                required_ids.add(marker)
                if comparison[side]["edges"]:
                    navigation.add(marker)
    if required_ids - set(ids) or navigation - set(references):
        raise ReportError("report is missing required anchors or navigation references", stage="check-report")
    required = {f"$audit-codebase audit subsystem {sub['id']} in atlas run {state['run_id']}" for sub in state["subsystems"]}
    required |= {f"$audit-codebase inspect finding {fid} in atlas run {state['run_id']}" for fid in findings}
    for cid, item in candidates.items():
        if item["historical"]:
            required.add(f"$audit-codebase inspect candidate {cid} in atlas run {state['run_id']}")
        else:
            command, next_action = _candidate_commands(item["record"], state["run_id"], state["candidate_freshness"][cid],
                                                      _work_status(state, {"kind": "candidate", "id": cid}, catalog=catalog))
            required.add(command)
            if next_action:
                required.add(next_action)
    fix_command = _fix_command(state, _dashboard(state, catalog, _gap_rows(state, catalog)))
    if fix_command:
        required.add(fix_command)
    if set(commands) - required:
        raise ReportError("report has an invalid selection command", stage="check-report")
    if required - set(commands):
        raise ReportError("report is missing a required selection command", stage="check-report")
    _refresh_observation(state, repo_root.resolve())
    revisions = _reconciliation_revisions(state)
    candidate_changes = {cid: _candidate_observations(state, item, repo_root.resolve(), revisions) for cid, item in candidates.items()}
    candidate_freshness = {cid: "changed" if change["audit"]["freshness"] == "changed" else change["scope"]["freshness"] for cid, change in candidate_changes.items()}
    finding_changes = {fid: _finding_observations(state, item, repo_root.resolve(), revisions) for fid, item in findings.items()}
    drift = state["map_drift"]
    return {"response_version": RESPONSE_VERSION, "valid": True, "report_sha256": _digest(data),
            "checks": {"canonical_state": True, "relationships": True, "anchors": True, "ids": True, "selection_commands": True},
            "ownership_current": not drift["needs_reconcile"], "map_drift": drift,
            "freshness": state["freshness"], "candidate_freshness": candidate_freshness,
            "outcome_freshness": state["outcome_freshness"], "finding_freshness": {fid: change["scope"]["freshness"] for fid, change in finding_changes.items()},
            "source_changes": {sid: change for sid, change in state["source_changes"].items() if change["freshness"] == "changed"},
            "candidate_source_changes": {cid: change for cid, change in candidate_changes.items() if candidate_freshness[cid] == "changed"},
            "outcome_source_changes": {eid: change for eid, change in state["outcome_source_changes"].items() if change["freshness"] == "changed"},
            "finding_source_changes": {fid: change for fid, change in finding_changes.items() if change["scope"]["freshness"] == "changed"},
            "visual_verification": {"performed_by_check_report": False, "records": state["preview"]}}


def _cli_paths(root: Path, paths: Sequence[str], files: Sequence[Path]) -> list[str]:
    """Read additive UTF-8 path lists without expanding shell arguments."""
    selected = list(paths)
    for filename in files:
        path = filename if filename.is_absolute() else root / filename
        try:
            values = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ReportError(f"--paths-file {filename}: cannot read UTF-8 JSON path list: {exc}", stage="arguments") from exc
        if not isinstance(values, list):
            raise ReportError(f"--paths-file {filename}: expected a JSON array of repository-relative file paths", stage="arguments")
        selected.extend(_rel(value, f"--paths-file {filename}[{index}]") for index, value in enumerate(values))
    return sorted({_rel(value, "--path") for value in selected})


def _add_path_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--path", action="append", default=[], dest="paths", help="Exact repository-relative proof file; repeat as needed")
    parser.add_argument("--paths-file", action="append", default=[], type=Path, dest="paths_files",
                        help="UTF-8 JSON array of proof paths; list filename is relative to --repo-root; additive and repeatable")


def _parser() -> argparse.ArgumentParser:
    parser = JsonArgumentParser(description="Prepare, inspect and safely publish a self-contained codebase atlas.")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("inventory")
    p.add_argument("--repo-root", type=Path, required=True)
    p = commands.add_parser("source-identity", help="Capture exact file identity or compare a saved source packet")
    p.add_argument("--repo-root", type=Path, required=True)
    _add_path_arguments(p)
    p.add_argument("--compare", type=Path, help="Compare a saved identity response or prepared packet against current files")
    p.add_argument("--limit", type=int, default=20, help="Maximum paths per comparison mismatch summary")
    p = commands.add_parser("prepare-map", help="Write a map draft with current inventory and mechanical identity fields")
    p.add_argument("--repo-root", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--output", type=Path, help="New JSON filename beside the report; never overwrites a draft")
    for name in ("inspect", "status"):
        p = commands.add_parser(name)
        p.add_argument("--repo-root", type=Path, required=True)
        p.add_argument("--report", type=Path, required=True)
        p.add_argument("--subsystem")
        p.add_argument("--candidate")
        p.add_argument("--finding")
        p.add_argument("--changed-path", action="append", default=[], dest="changed_paths")
        p.add_argument("--outstanding", action="store_true")
        p.add_argument("--history", action="store_true")
        p.add_argument("--gaps", action="store_true")
        p.add_argument("--limit", type=int, default=20)
        p.add_argument("--offset", type=int, default=0)
        if name == "inspect":
            p.add_argument("--full", action="store_true")
            p.add_argument("--include-fingerprints", action="store_true", help="Include source fingerprints for the selected source page")
            p.add_argument("--source-limit", type=int, help="Paths per source page (default 20; subsystem observations follow --limit when omitted)")
            p.add_argument("--source-offset", type=int, default=0, help="Source path page offset")
    p = commands.add_parser("check-report")
    p.add_argument("--repo-root", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    for name, help_text in (("refresh", "Update source observations"),
                            ("rebuild-view", "Rebuild trusted current-format HTML from its saved state")):
        p = commands.add_parser(name, help=help_text)
        p.add_argument("--repo-root", type=Path, required=True)
        p.add_argument("--report", type=Path, required=True)
    for name in ("prepare-audit", "prepare-analysis", "prepare-outcomes"):
        p = commands.add_parser(name)
        p.add_argument("--repo-root", type=Path, required=True)
        p.add_argument("--report", type=Path, required=True)
        if name == "prepare-outcomes":
            p.add_argument("--target", action="append", required=True, dest="targets")
            p.add_argument("--type", action="append", required=True, dest="outcome_types",
                           help="Lifecycle event type; repeat in intended order to compose one guarded packet")
            p.add_argument("--check", action="append", default=[], dest="check_ids")
        else:
            p.add_argument("--subsystem" if name == "prepare-audit" else "--candidate", action="append", required=True, dest="selections")
            p.add_argument("--affected-subsystem", action="append", default=[], dest="affected_subsystems")
        if name == "prepare-audit":
            p.add_argument("--append", action="store_true")
        _add_path_arguments(p)
        p.add_argument("--output", type=Path)
    p = commands.add_parser("prepare-gaps")
    p.add_argument("--repo-root", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--finding", action="append", default=[], dest="findings")
    p.add_argument("--lens", action="append", default=[], dest="lenses")
    _add_path_arguments(p)
    p.add_argument("--output", type=Path)
    p = commands.add_parser("publish-batch")
    p.add_argument("--repo-root", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--id", required=True)
    p.add_argument("--packet", action="append", required=True, help="OPERATION=packet.json")
    p.add_argument("--validate-only", action="store_true")
    p = commands.add_parser("verify")
    p.add_argument("--repo-root", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--id", required=True)
    p.add_argument("--target", action="append", required=True, dest="targets")
    p.add_argument("--environment", required=True)
    _add_path_arguments(p)
    p.add_argument("--reuse")
    p.add_argument("check_command", nargs=argparse.REMAINDER)
    p = commands.add_parser("edit-presentation")
    p.add_argument("--repo-root", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--kind", choices=("subsystem", "candidate", "finding"), required=True)
    p.add_argument("--id", required=True)
    label = p.add_mutually_exclusive_group(required=True)
    label.add_argument("--title")
    label.add_argument("--clear", action="store_true")
    p.add_argument("--validate-only", action="store_true")
    for name in ("render-report", "audit-subsystem", "analyze-candidate", "reconcile-map", "record-outcome", "record-preview", "append-findings", "record-gaps"):
        p = commands.add_parser(name)
        p.add_argument("--repo-root", type=Path, required=True)
        p.add_argument("--report", type=Path, required=True)
        p.add_argument("--manifest", type=Path, required=name != "record-preview")
        if name == "record-preview":
            p.add_argument("--environment")
            p.add_argument("--capability")
            preview = p.add_mutually_exclusive_group()
            preview.add_argument("--pending", action="store_true")
            preview.add_argument("--unavailable", action="store_true")
            preview.add_argument("--verified", action="store_true")
            p.add_argument("--reason")
            p.add_argument("--evidence", action="append", default=[])
            p.add_argument("--viewed-report-sha256")
        p.add_argument("--validate-only", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        a = _parser().parse_args(argv)
        if hasattr(a, "paths"):
            a.paths = _cli_paths(a.repo_root, a.paths, a.paths_files)
        if a.command == "inventory":
            result = inventory(repo_root=a.repo_root)
        elif a.command == "source-identity":
            if a.compare:
                expected_path = a.compare if a.compare.is_absolute() else a.repo_root / a.compare
                result = compare_source_identity(repo_root=a.repo_root, expected=_json(expected_path, "source comparison"),
                                                 required_paths=a.paths, limit=a.limit)
            else:
                if not a.paths:
                    raise ReportError("source-identity requires --path or --paths-file, or --compare for a saved packet", stage="arguments")
                result = source_identity(repo_root=a.repo_root, paths=a.paths)
        elif a.command == "prepare-map":
            result = prepare_map(repo_root=a.repo_root, report=a.report, output=a.output)
        elif a.command in {"inspect", "status"}:
            filters = dict(repo_root=a.repo_root, report=a.report, subsystem=a.subsystem, candidate=a.candidate,
                           finding=a.finding, changed_paths=a.changed_paths, outstanding=a.outstanding,
                           history=a.history, limit=a.limit, offset=a.offset, gaps=a.gaps)
            if a.command == "status":
                result = status_report(**filters)
            else:
                result = inspect_report(**filters, full=a.full, detail=True, include_fingerprints=a.include_fingerprints,
                                        source_limit=a.source_limit, source_offset=a.source_offset)
        elif a.command == "check-report":
            result = check_report(repo_root=a.repo_root, report=a.report)
        elif a.command == "refresh":
            result = refresh_report(repo_root=a.repo_root, report=a.report)
        elif a.command == "rebuild-view":
            result = rebuild_view(repo_root=a.repo_root, report=a.report)
        elif a.command == "prepare-audit":
            result = prepare_audit(repo_root=a.repo_root, report=a.report, subsystem=a.selections,
                                   affected_subsystems=a.affected_subsystems, paths=a.paths, output=a.output, append=a.append)
        elif a.command == "prepare-analysis":
            result = prepare_analysis(repo_root=a.repo_root, report=a.report, candidate=a.selections,
                                      affected_subsystems=a.affected_subsystems, paths=a.paths, output=a.output)
        elif a.command == "prepare-outcomes":
            result = prepare_outcomes(repo_root=a.repo_root, report=a.report, targets=a.targets, outcome_types=a.outcome_types, paths=a.paths, output=a.output, check_ids=a.check_ids)
        elif a.command == "prepare-gaps":
            result = prepare_gaps(repo_root=a.repo_root, report=a.report, findings=a.findings, lenses=a.lenses, paths=a.paths, output=a.output)
        elif a.command == "publish-batch":
            packets = []
            for value in a.packet:
                operation, separator, manifest = value.partition("=")
                if not separator:
                    raise ReportError("--packet requires OPERATION=packet.json")
                manifest_path = Path(manifest)
                if not manifest_path.is_absolute():
                    manifest_path = a.repo_root / manifest_path
                packets.append({"operation": operation, "manifest": _json(manifest_path, "batch packet")})
            result = publish_batch(repo_root=a.repo_root, report=a.report, batch_id=a.id, packets=packets, validate_only=a.validate_only)
        elif a.command == "verify":
            command = a.check_command[1:] if a.check_command[:1] == ["--"] else a.check_command
            result = verify(repo_root=a.repo_root, report=a.report, identifier=a.id, targets=a.targets, command=command,
                            environment=a.environment, paths=a.paths, reuse=a.reuse)
            receipt = result["check"]
            result["check"] = {key: value for key, value in receipt.items() if key not in {"source_identity", "source_before", "content_identity", "source_drift"}}
            result["check"].update(source_sha256=receipt["source_identity"]["sha256"], content_sha256=receipt["content_identity"]["sha256"],
                                   source_paths_total=len(receipt["source_identity"]["paths"]), source_drift=receipt["source_drift"][:20],
                                   source_drift_total=len(receipt["source_drift"]), source_drift_has_more=len(receipt["source_drift"]) > 20)
        elif a.command == "edit-presentation":
            result = edit_presentation(repo_root=a.repo_root, report=a.report, kind=a.kind, identifier=a.id,
                                       title=a.title, validate_only=a.validate_only)
        elif a.command == "record-preview" and a.manifest is None:
            if not (a.pending or a.unavailable or a.verified):
                raise ReportError("record-preview requires --manifest or --pending/--unavailable/--verified with observation fields")
            result = record_preview(repo_root=a.repo_root, report=a.report, environment=a.environment, capability=a.capability,
                                    state="verified" if a.verified else "pending" if a.pending else "unavailable", reason=a.reason, evidence=a.evidence,
                                    viewed_report_sha256=a.viewed_report_sha256, validate_only=a.validate_only)
        else:
            if a.command == "record-preview" and any((a.environment, a.capability, a.pending, a.unavailable, a.verified, a.reason, a.evidence, a.viewed_report_sha256)):
                raise ReportError("record-preview manifest and direct observation fields cannot be combined")
            result = mutate_report(
                objective=a.command,
                repo_root=a.repo_root,
                report=a.report,
                manifest=a.manifest,
                validate_only=a.validate_only,
            )
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 1 if a.command == "verify" and not result["passed"] else 0
    except ReportError as exc:
        error = {"response_version": RESPONSE_VERSION, "ok": False, "stage": exc.stage, "error": str(exc)}
        if "a" in locals():
            error["operation"] = a.command
            if getattr(a, "manifest", None) is not None:
                error["manifest"] = str(a.manifest)
        print(json.dumps(error, sort_keys=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
