"""Agent-facing packet and presentation operations preserve audit evidence."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from test_astra_atlas import (
    SCRIPT, analysis_manifest, atlas, candidate, elements, finding, make_repo,
    map_manifest, publish, report, sha, write_json,
)
from test_astra_atlas_maintenance import event, outcomes, reconcile, started, state


@pytest.mark.parametrize("status,tone", [("open", "danger"), ("implemented", "warning"),
                                         ("verified", "success"), ("deferred", "neutral"),
                                         ("verification changed", "warning")])
def test_finding_visual_state_follows_outcome_and_verification_inputs(tmp_path: Path, status: str, tone: str) -> None:
    started(tmp_path)
    if status != "open":
        outcome = "verified" if status == "verification changed" else status
        outcomes(tmp_path, event(tmp_path, "finding-result", outcome, target_kind="finding", target_id="alpha-defect"))
    if status == "verification changed":
        (tmp_path / "src/a.py").write_text("VALUE=90\n", encoding="utf-8")
        atlas.refresh_report(repo_root=tmp_path, report=report(tmp_path))
    html = report(tmp_path).read_text(encoding="utf-8")
    card = elements(html, "id", "finding-alpha-defect")[0]
    assert card["data-state"] == "defect"  # The observation type is preserved after a fix.
    assert card["data-work-status"] == status
    assert f"tone-{tone}" in card["class"].split()
    candidate_card = elements(html, "id", "candidate-alpha-fix")[0]
    assert candidate_card["data-analysis-states"] == "analyzed"
    assert candidate_card["data-work-states"] == status
    assert atlas.check_report(repo_root=tmp_path, report=report(tmp_path))["valid"]


def test_partial_coverage_and_cross_scope_work_remain_visible_on_subsystems(tmp_path: Path) -> None:
    mapped(tmp_path)
    packet = filled_packet(tmp_path)
    atlas.mutate_report(objective="audit-subsystem", repo_root=tmp_path, report=report(tmp_path), manifest=packet)
    html = report(tmp_path).read_text(encoding="utf-8")
    alpha = elements(html, "id", "subsystem-alpha")[0]
    beta = elements(html, "id", "subsystem-beta")[0]
    assert alpha["data-audit-status"] == "partial"
    assert beta["data-audit-status"] == "not-audited"
    assert beta["data-work-states"] == "open" and beta["data-outstanding"] == "true"
    assert len(elements(html, "class", "badge not-inspected tone-neutral")) == 5
    outcomes(tmp_path, event(tmp_path, "fixed-finding", "verified", target_kind="finding", target_id="alpha-defect"))
    html = report(tmp_path).read_text(encoding="utf-8")
    beta = elements(html, "id", "subsystem-beta")[0]
    assert beta["data-work-states"] == "verified" and beta["data-outstanding"] == "false"
    assert beta["data-audit-status"] == "not-audited"
    assert atlas.check_report(repo_root=tmp_path, report=report(tmp_path))["valid"]


def test_overview_counts_only_current_assessments_and_keeps_gaps_separate(tmp_path: Path) -> None:
    before = started(tmp_path)
    assert len(before["subsystems"]) == 2

    def check_progress(resolved: int, changed: int) -> None:
        html = report(tmp_path).read_text(encoding="utf-8")
        progress, = elements(html, "data-resolved")
        assert (progress["data-resolved"], progress["data-total"]) == (str(resolved), "12")
        assert sum(int(row["data-complete"]) + int(row["data-not-applicable"])
                   for row in elements(html, "data-lens")) == resolved
        assert len([card for card in elements(html, "data-entity", "subsystem")
                    if card["data-freshness"] == "changed"]) == changed
        assert len(elements(html, "data-entity", "gap")) == 1

    check_progress(5, 0)
    (tmp_path / "src/a.py").write_text("VALUE=2\n", encoding="utf-8")
    atlas.refresh_report(repo_root=tmp_path, report=report(tmp_path))
    check_progress(0, 1)


def test_dashboard_keeps_audit_and_verification_separate_through_repair_and_drift(tmp_path: Path) -> None:
    started(tmp_path)
    opts = dict(repo_root=tmp_path, report=report(tmp_path))

    def dashboard(verified: int, fresh: int, pending: int) -> str:
        html = report(tmp_path).read_text(encoding="utf-8")
        meters = {row["data-progress"]: (int(row["data-value"]), int(row["data-size"]))
                  for row in elements(html, "data-progress")}
        assert meters == {"audited": (1, 2), "verified": (verified, 1), "fresh": (fresh, 1)}
        rows = {row["data-progress-row"]: row for row in elements(html, "data-progress-row")}
        assert rows["alpha"]["data-fixes"] == str(pending)
        assert rows["beta"]["data-fixes"] == "0"  # affected, discovered elsewhere
        assert rows["beta"]["data-audit"] == "0"
        assert atlas.check_report(**opts)["valid"]
        return html

    initial = dashboard(0, 1, 1)
    commands = [b["data-copy"] for b in elements(initial, "data-copy") if b["data-copy"].startswith("$audit-codebase In ")]
    assert len(commands) == 1 and "alpha-defect" in commands[0] and "run-1" in commands[0]
    (tmp_path / "src/a.py").write_text("VALUE=3\n", encoding="utf-8")
    outcomes(tmp_path, event(tmp_path, "repair", "implemented"), event(tmp_path, "proof", "verified"))
    fixed = dashboard(1, 0, 0)
    assert not elements(fixed, "data-copy", commands[0])
    assert 'Matches <a href="#outcome-proof">' in fixed
    (tmp_path / "src/a.py").write_text("VALUE=4\n", encoding="utf-8")
    atlas.refresh_report(**opts)
    stale = dashboard(0, 0, 1)
    assert 'Changed since <a href="#outcome-proof">' in stale
    assert not elements(stale, "data-copy", commands[0])
    assert elements(stale, "data-work-status", "verification changed")
    outcomes(tmp_path, event(tmp_path, "again", "reopened"))
    reopened = dashboard(0, 0, 1)
    assert elements(reopened, "data-copy", commands[0])
    feed = reopened.split('<ol class="activity">', 1)[1].split("</ol>", 1)[0]
    assert feed.index("#outcome-again") < feed.index("#outcome-proof") < feed.index("#outcome-repair") < feed.index("#audit-alpha")


def test_dashboard_excludes_nonfix_findings_and_keeps_deferred_work_out_of_fix_all(tmp_path: Path) -> None:
    mapped(tmp_path)
    packet = filled_packet(tmp_path)
    raw = json.loads(packet.read_text(encoding="utf-8"))
    original = raw["findings"][0]
    raw["findings"].append(dict(original, id="other"))
    raw["findings"].append(dict(id="unknown", kind="gap", title="Missing trace", primary_class="domain",
                                locations=["src/a.py"], evidence=["Trace unavailable"], impact="Uncertain",
                                missing_evidence="Trace", affected_scope=["alpha"]))
    atlas.mutate_report(objective="audit-subsystem", repo_root=tmp_path, report=report(tmp_path), manifest=write_json(packet, raw))
    outcomes(tmp_path, event(tmp_path, "later", "deferred", target_kind="finding", target_id="other"))
    html = report(tmp_path).read_text(encoding="utf-8")
    assert elements(html, "data-progress", "verified")[0]["data-size"] == "2"
    assert elements(html, "data-progress-row", "alpha")[0]["data-fixes"] == "1"
    command, = [b["data-copy"] for b in elements(html, "data-copy") if b["data-copy"].startswith("$audit-codebase In ")]
    assert "alpha-defect" in command and "other" not in command and "unknown" not in command


def test_map_preserves_reciprocal_links_and_disconnected_subsystems(tmp_path: Path) -> None:
    make_repo(tmp_path)
    manifest = map_manifest(tmp_path)
    alpha, beta = manifest["subsystems"]
    beta["dependencies"] = [{"id": "alpha", "evidence": ["Callback via <handler>"]}]
    manifest["subsystems"].append(dict(id="other", name="Unconnected", system_id="core",
                                       purpose="Checks", owned_paths=[alpha["owned_paths"].pop()]))
    publish(tmp_path, "render-report", manifest)
    html = report(tmp_path).read_text(encoding="utf-8")
    assert sorted(node["data-map-node"] for node in elements(html, "data-map-node")) == ["alpha", "beta", "other"]
    edges = elements(html, "data-from")
    assert {(edge["data-from"], edge["data-to"]) for edge in edges} == {("alpha", "beta"), ("beta", "alpha")}
    assert "Callback via &lt;handler&gt;" in html and "<handler>" not in html
    assert atlas.check_report(repo_root=tmp_path, report=report(tmp_path))["valid"]


def test_compact_status_exposes_paginated_map_ids_without_audit_payloads(tmp_path: Path) -> None:
    mapped(tmp_path)
    result = atlas.status_report(repo_root=tmp_path, report=report(tmp_path), limit=1)
    assert result["subsystems_total"] == 2 and result["subsystems_has_more"]
    sub = result["subsystems"][0]
    assert sub["subsystem_id"] == "alpha" and sub["audit_status"] == "not-audited"
    assert "source_identity" not in sub and "audit" not in sub
    assert "state" not in result and not result["rows"]
    next_page = atlas.status_report(repo_root=tmp_path, report=report(tmp_path), limit=1, offset=1)
    assert next_page["subsystems"][0]["subsystem_id"] == "beta"


def cli(root: Path, command: str, *args: str) -> tuple[int, dict]:
    result = subprocess.run([sys.executable, str(SCRIPT), command, "--repo-root", str(root),
                             "--report", str(report(root)), *args], capture_output=True, text=True)
    assert not result.stderr, result.stderr
    return result.returncode, json.loads(result.stdout)


def mapped(root: Path) -> None:
    make_repo(root)
    manifest = map_manifest(root)
    for sub in manifest["subsystems"]:
        for key in ("ownership", "authority", "callers", "dependencies", "interfaces", "proof_seams"):
            sub.pop(key)
    for key in ("coverage", "evidence_limits", "excluded"):
        manifest.pop(key)
    publish(root, "render-report", manifest)


def filled_packet(root: Path) -> Path:
    result = atlas.prepare_audit(repo_root=root, report=report(root), subsystem="alpha", affected_subsystems=["beta"])
    path = Path(result["packet"])
    packet = json.loads(path.read_text(encoding="utf-8"))
    packet["source_trace"]["summary"] = "Traced both validation entries and the shared write."
    fact = finding()
    for key in ("causal_owner", "direction", "proof", "confidence", "severity"):
        fact.pop(key)
    proposed = candidate()
    for key in ("affected_scope", "problem", "evidence", "benefit", "risks", "required_proof"):
        proposed.pop(key)
    packet.update(findings=[fact], candidates=[proposed],
                  lenses=[{"class": "reliability", "state": "complete", "finding_ids": [fact["id"]]}])
    return write_json(path, packet)


def test_prepared_packet_is_editable_and_publishes_without_repeated_evidence(tmp_path: Path) -> None:
    mapped(tmp_path)
    packet = filled_packet(tmp_path)
    result = atlas.mutate_report(objective="audit-subsystem", repo_root=tmp_path, report=report(tmp_path), manifest=packet)
    assert result["published"]
    saved = state(tmp_path)["subsystems"][0]["audit"]
    assert saved["candidates"][0]["affected_scope"] == ["alpha", "beta"]
    assert not saved["candidates"][0]["evidence"]
    observed = atlas.status_report(repo_root=tmp_path, report=report(tmp_path))
    assert observed["summary"]["coverage"]["design"]["not inspected"] == 1
    assert observed["summary"]["coverage"]["design"]["not audited"] == 1
    assert observed["summary"]["coverage"]["reliability"]["complete"] == 1
    assert observed["summary"]["finding_counts"]["defect"] == 1
    html = report(tmp_path).read_text(encoding="utf-8")
    for anchor in ("audit-alpha", "candidate-alpha-fix", "subsystem-alpha", "subsystem-beta"):
        section = html.split(f'id="{anchor}"', 1)[1].split("</article>" if anchor != "audit-alpha" else "</table>", 1)[0]
        assert elements(section, "href", "#finding-alpha-defect")
    assert atlas.check_report(repo_root=tmp_path, report=report(tmp_path))["valid"]
    # One supported recommendation needs no invented alternatives or empty prose fields.
    analysis = analysis_manifest(tmp_path, report(tmp_path))
    for key in ("options", "question", "tradeoffs", "evidence_limits"):
        analysis.pop(key)
    publish(tmp_path, "analyze-candidate", analysis)
    assert state(tmp_path)["subsystems"][0]["audit"]["candidates"][0]["analysis"]["options"] == []


def test_preparation_never_overwrites_judgments_or_publishes_a_draft(tmp_path: Path) -> None:
    mapped(tmp_path)
    saved_report = report(tmp_path).read_bytes()
    code, prepared = cli(tmp_path, "prepare-audit", "--subsystem", "alpha")
    assert code == 0 and prepared["prepared"] and not prepared["published"]
    packet = Path(prepared["packet"])
    draft = packet.read_bytes()
    assert json.loads(draft)["source_identity"]["paths"] == ["src/a.py", "tests/test_a.py"]
    code, error = cli(tmp_path, "audit-subsystem", "--manifest", str(packet))
    assert code == 2 and "summary" in error["error"]
    code, error = cli(tmp_path, "prepare-audit", "--subsystem", "alpha")
    assert code == 2 and "already exists" in error["error"]
    assert packet.read_bytes() == draft and report(tmp_path).read_bytes() == saved_report
    code, second = cli(tmp_path, "prepare-audit", "--subsystem", "alpha", "--output", "second.json")
    assert code == 0 and Path(second["packet"]).parent == packet.parent
    assert packet.read_bytes() == draft


def test_explicit_candidate_scope_cannot_hide_linked_inputs(tmp_path: Path) -> None:
    mapped(tmp_path)
    packet = filled_packet(tmp_path)
    raw = json.loads(packet.read_text(encoding="utf-8"))
    raw["candidates"][0]["affected_scope"] = ["alpha"]
    atlas.mutate_report(objective="audit-subsystem", repo_root=tmp_path, report=report(tmp_path), manifest=write_json(packet, raw))
    assert state(tmp_path)["subsystems"][0]["audit"]["candidates"][0]["affected_scope"] == ["alpha", "beta"]
    (tmp_path / "src/b.py").write_text("VALUE=3\n", encoding="utf-8")
    selected = atlas.status_report(repo_root=tmp_path, report=report(tmp_path), candidate="alpha-fix")
    assert selected["rows"][0]["source_changes"]["scope"]["freshness"] == "changed"
    damaged = state(tmp_path)
    damaged["subsystems"][0]["audit"]["candidates"][0]["affected_scope"] = ["alpha"]
    report(tmp_path).write_bytes(atlas._render(damaged))
    with pytest.raises(atlas.ReportError, match="candidate scope omits linked finding scope"):
        atlas.check_report(repo_root=tmp_path, report=report(tmp_path))


@pytest.mark.parametrize("change", ["source", "report"])
def test_prepared_packet_rejects_source_drift_and_preserves_compatible_report_edits(tmp_path: Path, change: str) -> None:
    mapped(tmp_path)
    packet = filled_packet(tmp_path)
    if change == "source":
        (tmp_path / "src/b.py").write_text("VALUE=3\n", encoding="utf-8")
    else:
        atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind="subsystem", identifier="alpha", title="Validation")
    saved = report(tmp_path).read_bytes()
    if change == "source":
        with pytest.raises(atlas.ReportError, match="current bound source"):
            atlas.mutate_report(objective="audit-subsystem", repo_root=tmp_path, report=report(tmp_path), manifest=packet)
        assert report(tmp_path).read_bytes() == saved
    else:
        atlas.mutate_report(objective="audit-subsystem", repo_root=tmp_path, report=report(tmp_path), manifest=packet)
        assert state(tmp_path)["presentation"]["subsystem"]["alpha"] == "Validation"


@pytest.mark.parametrize("destination", ["src/a.json", ".tmp/audit-codebase/other/audit.json", ".tmp/audit-codebase/run-1/report.html"])
def test_packet_output_stays_in_its_invocation_directory(tmp_path: Path, destination: str) -> None:
    mapped(tmp_path)
    with pytest.raises(atlas.ReportError, match="JSON file in the report directory"):
        atlas.prepare_audit(repo_root=tmp_path, report=report(tmp_path), subsystem="alpha", output=Path(destination))
    assert not (tmp_path / destination).exists() or destination.endswith("report.html")


def test_preparation_rejects_unknown_scope_and_includes_explicit_proof(tmp_path: Path) -> None:
    mapped(tmp_path)
    with pytest.raises(atlas.ReportError, match="unknown or retired"):
        atlas.prepare_audit(repo_root=tmp_path, report=report(tmp_path), subsystem="unknown")
    (tmp_path / "proof.txt").write_text("Extra proof input", encoding="utf-8")
    prepared = atlas.prepare_audit(repo_root=tmp_path, report=report(tmp_path), subsystem="alpha", paths=["proof.txt"])
    assert "proof.txt" in prepared["source_paths"]


def test_presentation_edit_preserves_analysis_outcomes_and_freshness(tmp_path: Path) -> None:
    started(tmp_path)
    outcomes(tmp_path, event(tmp_path, "checked", "verified"))
    before = state(tmp_path)
    title = ("Shared validation for alternate callers <unsafe> " * 4).strip()
    code, result = cli(tmp_path, "edit-presentation", "--kind", "candidate", "--id", "alpha-fix", "--title", title)
    assert code == 0 and result["published"]
    after = state(tmp_path)
    for key in ("subsystems", "systemic_findings", "outcomes", "delivery_requirements", "freshness", "candidate_freshness", "outcome_freshness"):
        assert after[key] == before[key]
    assert after["history"][:-1] == before["history"]
    assert after["history"][-1]["operation"] == "presentation"
    selected = atlas.inspect_report(repo_root=tmp_path, report=report(tmp_path), candidate="alpha-fix", history=True)
    assert selected["rows"][0]["title"] == "Centralize validation"
    assert selected["rows"][0]["display_title"] == title
    assert selected["rows"][0]["work"]["status"] == "verified"
    assert selected["history"][-1]["operation"] == "presentation"
    html = report(tmp_path).read_text(encoding="utf-8")
    assert "<unsafe>" not in html and "&lt;unsafe&gt;" in html
    assert len(elements(html, "id", "candidate-alpha-fix")) == 1
    assert len(elements(html, "class", "candidate-heading")) == 1
    unchanged = atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind="candidate", identifier="alpha-fix", title=title)
    assert unchanged["unchanged"] and not unchanged["published"]
    cli(tmp_path, "edit-presentation", "--kind", "candidate", "--id", "alpha-fix", "--clear")
    assert atlas.status_report(repo_root=tmp_path, report=report(tmp_path), candidate="alpha-fix")["rows"][0]["display_title"] == "Centralize validation"
    assert atlas.check_report(repo_root=tmp_path, report=report(tmp_path))["valid"]


def test_labels_survive_retirement_and_do_not_renew_changed_evidence(tmp_path: Path) -> None:
    started(tmp_path)
    before = state(tmp_path)["subsystems"][0]["audit"]
    atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind="finding", identifier="alpha-defect", title="Caller bypass")
    (tmp_path / "src/a.py").write_text("VALUE=9\n", encoding="utf-8")
    atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind="subsystem", identifier="alpha", title="Validation with longer ownership wording")
    assert state(tmp_path)["freshness"]["alpha"] == "changed"
    assert state(tmp_path)["subsystems"][0]["audit"] == before
    replacement = map_manifest(tmp_path)["subsystems"][0]
    replacement.update(id="gamma", name="Replacement")
    reconcile(tmp_path, subsystems=[replacement], retirements=[{"id": "alpha", "replacement_ids": ["gamma"], "reason": "Moved owner"}])
    selected = atlas.inspect_report(repo_root=tmp_path, report=report(tmp_path), finding="alpha-defect", history=True)
    assert selected["rows"][0]["historical"] and selected["rows"][0]["display_title"] == "Caller bypass"
    assert atlas.check_report(repo_root=tmp_path, report=report(tmp_path))["valid"]


def test_clearing_absent_label_is_a_complete_no_op(tmp_path: Path) -> None:
    mapped(tmp_path)
    before = atlas.inspect_report(repo_root=tmp_path, report=report(tmp_path), full=True)
    result = atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind="subsystem", identifier="alpha", title=None)
    assert result["unchanged"] and not result["published"]
    assert result["report_sha256"] == before["report_sha256"]
    assert result["state_sha256"] == before["state_sha256"]
    assert atlas.inspect_report(repo_root=tmp_path, report=report(tmp_path), full=True)["state"] == before["state"]


def test_rebuild_view_preserves_saved_state_and_requires_a_valid_digest(tmp_path: Path) -> None:
    started(tmp_path)
    path = report(tmp_path)
    before = atlas.inspect_report(repo_root=tmp_path, report=path, full=True)
    canonical = path.read_bytes()
    prior_view = canonical.replace(b"Architecture map", b"Prior architecture", 1)
    assert prior_view != canonical
    path.write_bytes(prior_view)
    with pytest.raises(atlas.ReportError, match="not canonical"):
        atlas.check_report(repo_root=tmp_path, report=path)

    code, result = cli(tmp_path, "rebuild-view")
    assert code == 0 and result["rebuilt"]
    assert result["state_sha256"] == before["state_sha256"]
    assert atlas.inspect_report(repo_root=tmp_path, report=path, full=True)["state"] == before["state"]
    assert atlas.check_report(repo_root=tmp_path, report=path)["valid"]
    code, result = cli(tmp_path, "rebuild-view")
    assert code == 0 and not result["rebuilt"]

    damaged = canonical.replace(before["state_sha256"].encode(), b"0" * 64, 1)
    assert damaged != canonical
    path.write_bytes(damaged)
    with pytest.raises(atlas.ReportError, match="state digest mismatch"):
        atlas.rebuild_view(repo_root=tmp_path, report=path)
    assert path.read_bytes() == damaged


def test_label_history_filters_qualified_ids_and_keeps_relevant_owner_labels(tmp_path: Path) -> None:
    started(tmp_path)
    atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind="subsystem", identifier="beta", title="Result delivery")
    selected = atlas.inspect_report(repo_root=tmp_path, report=report(tmp_path), candidate="alpha-fix", history=True)
    assert any(record["operation"] == "presentation" and record["selection"] == "beta" for record in selected["history"])
    # IDs are reserved within their own kind; a matching finding ID is a different target.
    packet = json.loads((tmp_path / "audit-subsystem.json").read_text(encoding="utf-8"))
    packet["expected_report_sha256"] = sha(report(tmp_path))
    packet["findings"][0]["id"] = "alpha-fix"
    packet["candidates"][0]["finding_ids"] = ["alpha-fix"]
    packet["lenses"][0]["finding_ids"] = ["alpha-fix"]
    publish(tmp_path, "audit-subsystem", packet)
    atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind="candidate", identifier="alpha-fix", title="Candidate label")
    atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind="finding", identifier="alpha-fix", title="Finding label")
    selected = atlas.inspect_report(repo_root=tmp_path, report=report(tmp_path), finding="alpha-fix", history=True)
    edits = [record for record in selected["history"] if record["operation"] == "presentation"]
    assert not any(record["kind"] == "candidate" for record in edits)
    assert any(record["kind"] == "finding" for record in edits)


@pytest.mark.parametrize("kind,identifier,title", [("candidate", "missing", "Title"), ("unknown", "alpha-fix", "Title"), ("finding", "alpha-defect", "")])
def test_invalid_presentation_edits_preserve_report(tmp_path: Path, kind: str, identifier: str, title: str) -> None:
    started(tmp_path, analyzed=False)
    before = report(tmp_path).read_bytes()
    with pytest.raises(atlas.ReportError):
        atlas.edit_presentation(repo_root=tmp_path, report=report(tmp_path), kind=kind, identifier=identifier, title=title)
    assert report(tmp_path).read_bytes() == before


def test_direct_preview_records_observations_without_claiming_open_or_static_proof(tmp_path: Path) -> None:
    mapped(tmp_path)
    args = ["--environment", "test-host", "--capability", "html-preview", "--unavailable",
            "--reason", "Host cannot render HTML", "--evidence", "Supported host operation returned unavailable"]
    code, result = cli(tmp_path, "record-preview", *args)
    assert code == 0 and result["preview_state"] == "unavailable"
    saved = report(tmp_path).read_bytes()
    code, result = cli(tmp_path, "record-preview", *args)
    assert code == 0 and result["unchanged"] and not result["published"]
    assert report(tmp_path).read_bytes() == saved
    verified = ["--environment", "test-host", "--capability", "html-preview", "--verified",
                "--reason", "Inspected the rendered revision", "--evidence", "Titles and selection controls checked"]
    for digest in (None, "0" * 64):
        code, result = cli(tmp_path, "record-preview", *verified, *([] if digest is None else ["--viewed-report-sha256", digest]))
        assert code == 2 and "report" in result["error"]
        assert report(tmp_path).read_bytes() == saved
    viewed = sha(report(tmp_path))
    code, result = cli(tmp_path, "record-preview", *verified, "--viewed-report-sha256", viewed)
    assert code == 0 and result["preview_state"] == "verified"
    assert state(tmp_path)["preview"][0]["report_sha256"] == viewed
    assert sha(report(tmp_path)) != viewed  # Metadata publication is a distinct revision.
    code, error = cli(tmp_path, "record-preview", "--manifest", "unused.json", *args)
    assert code == 2 and "cannot be combined" in error["error"]


def test_counts_separate_defects_from_retained_complexity_and_gaps(tmp_path: Path) -> None:
    mapped(tmp_path)
    packet = filled_packet(tmp_path)
    raw = json.loads(packet.read_text(encoding="utf-8"))
    raw["findings"] = [{**raw["findings"][0], "id": f"defect-{n}"} for n in range(3)]
    raw["candidates"] = []
    raw["lenses"] = []
    common = {"primary_class": "design", "locations": ["src/a.py"], "evidence": ["Read owner and callers"], "impact": "Decision is bounded", "affected_scope": ["alpha"]}
    raw["findings"] += [{**common, "id": "retained", "kind": "retained complexity", "title": "Policy owner is justified", "protected_constraint": "Separate policy lifecycle"},
                         {**common, "id": "gap", "kind": "gap", "title": "Runtime profile unavailable", "missing_evidence": "Production trace"}]
    atlas.mutate_report(objective="audit-subsystem", repo_root=tmp_path, report=report(tmp_path), manifest=write_json(packet, raw))
    counts = atlas.status_report(repo_root=tmp_path, report=report(tmp_path))["summary"]["finding_counts"]
    assert counts == {"defect": 3, "opportunity": 0, "retained complexity": 1, "gap": 1}
    html = report(tmp_path).read_text(encoding="utf-8")
    assert re.search(r'<strong>3</strong><span>Defects</span>', html)
    assert re.search(r'<strong>1</strong><span>Retained complexity</span>', html)
