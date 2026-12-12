"""Validate the repository-owned contracts of the programming-agent skill pack."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

from scripts import skill_pack_contract as pack_contract


EXTRA_SOURCE = pack_contract.EXTRA_SOURCE
GLOBAL_AGENTS_TEMPLATE = "GLOBAL_AGENTS_TEMPLATE_SKILL_PACK.md"
INSTALLED_MANIFEST = pack_contract.MANIFEST_NAME
ASTRA_SELECTION_EXAMPLES = "docs/astra/selection-examples.md"
CURRENT_ACTIVE_SURFACE_FILES = (
    "README.md",
    "ACKNOWLEDGMENTS.md",
    "AGENTS.md",
    "CONTEXT.md",
    "INSTALLATION.md",
    "CONTRIBUTING.md",
    GLOBAL_AGENTS_TEMPLATE,
    "docs/adr/README.md",
    "docs/astra/design-brief.md",
    "docs/astra/engineering-demo.md",
    "docs/astra/skill-audit.md",
    "docs/astra/user-guide.md",
    ASTRA_SELECTION_EXAMPLES,
    "docs/agents/issue-tracker.md",
    "docs/agents/triage-labels.md",
    "docs/agents/domain.md",
    "docs/plans/README.md",
)
CURRENT_REQUIRED_FILES = (
    *CURRENT_ACTIVE_SURFACE_FILES,
    ".github/workflows/ci.yml",
    "scripts/install_skills.py",
    "scripts/skill_pack_contract.py",
)
GLOBAL_AGENTS_FORBIDDEN_TOKENS = ("## Shell Search Safety", "rg -F --")
PUBLISHED_MARKDOWN_ROOTS = (
    "skills",
    "docs/adr",
    "docs/agents",
    "docs/astra",
    "docs/plans",
    "docs/research",
    "docs/synthesis",
    "docs/validation",
)
LOCAL_IDENTIFIER_RE = re.compile(
    r"DESKTOP-|S-1-5-21|[A-Z]:[\\/]|/home/[A-Za-z0-9._-]+/|/Users/[A-Za-z0-9._-]+/|"
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|"
    r"api[_-]?key[ \t]*[:=]|secret[ \t]*[:=]|token[ \t]*[:=]|"
    r"password[ \t]*[:=]|BEGIN (RSA|OPENSSH|PRIVATE)"
)
RESOURCE_REF_RE = re.compile(r"`([^`]+)`")
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FENCED_CODE_RE = re.compile(
    r"(?ms)(?:^```[^\r\n]*\r?\n.*?^```[ \t]*$|^~~~[^\r\n]*\r?\n.*?^~~~[ \t]*$)"
)
FRONTMATTER_RE = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|\Z)", re.DOTALL)
TRAILING_WHITESPACE_RE = re.compile(r"[ \t]$")
SKILL_HANDLE_RE = re.compile(r"\$([a-z0-9][a-z0-9-]*)")
ASTRA_README_ROW_RE = re.compile(
    r"(?m)^\| [^|\n]+ \| \[\$([a-z0-9][a-z0-9-]*)\]\("
    r"skills/astra/([a-z0-9][a-z0-9-]*)/SKILL\.md\) \| "
    r"(Request explicitly|Automatic when relevant) \|$"
)
ASTRA_EXPLICIT_LABEL = "Request explicitly"
ASTRA_IMPLICIT_LABEL = "Automatic when relevant"
ASTRA_INTERFACE_FIELDS = ("display_name", "short_description", "default_prompt")
ASTRA_EXAMPLE_ROW_RE = re.compile(
    r"(?m)^\| \[\$([a-z0-9][a-z0-9-]*)\]\(\.\./\.\./skills/astra/"
    r"([a-z0-9][a-z0-9-]*)/SKILL\.md\) \| ([^|\n]+) \| ([^|\n]+) \| ([^|\n]+) \|$"
)
PUBLIC_SCAN_SAFE_MARKERS = (
    "example.com",
    "EXAMPLE.COM",
    "@example.invalid",
    "correct-horse-battery-staple",
)
PUBLIC_CURRENT_SCAN_PATHS = (
    ".github",
    ".gitattributes",
    ".gitignore",
    *CURRENT_ACTIVE_SURFACE_FILES,
    "LICENSE",
    "pyproject.toml",
    "requirements-dev.txt",
    "docs/agents",
    "docs/astra",
    "docs/plans",
    pack_contract.MANIFEST_SOURCE,
    EXTRA_SOURCE,
    "scripts/install_skills.py",
    "scripts/pytest_focused.py",
    "scripts/pytest_runtime.py",
    "scripts/skill_pack_contract.py",
    "scripts/validate_skills.py",
)

STALE_ACTIVE_TOKENS = (
    "AGENTS_SKILL_PACK_GUIDE",
    "ask-matt",
    "setup-matt-pocock-skills",
    "$to-issues",
    "$to-prd",
    "skills/current",
    "skills/matt-pocock",
    "improve-codebase-architecture",
    "$improve-codebase",
)


def run_git(args: list[str], *, cwd: Path, check: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=check,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def repo_root() -> Path:
    result = run_git(["rev-parse", "--show-toplevel"], cwd=Path.cwd())
    if result.returncode != 0:
        print("Not inside a Git repository.", file=sys.stderr)
        raise SystemExit(1)
    return Path(result.stdout.strip())


def skill_frontmatter(skill_file: Path) -> dict[str, object] | None:
    text = skill_file.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if match is None:
        return None
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None
    if not isinstance(data, dict) or not all(isinstance(key, str) for key in data):
        return None
    return data


def markdown_without_fenced_code(path: Path) -> str:
    return FENCED_CODE_RE.sub("", path.read_text(encoding="utf-8"))


def skill_resource_references(markdown_file: Path) -> list[str]:
    references: set[str] = set()
    text = markdown_without_fenced_code(markdown_file)
    for match in MARKDOWN_LINK_RE.finditer(text):
        token = match.group(1).strip().split("#", 1)[0]
        if (
            token
            and token != "url-or-path"
            and not token.startswith(("http://", "https://", "mailto:", "#"))
            and "<" not in token
            and ">" not in token
        ):
            references.add(token)
    for match in RESOURCE_REF_RE.finditer(text):
        token = match.group(1)
        if re.match(r"^(templates|references|scripts|examples)/[^`\s]+$", token):
            references.add(token)
    return sorted(references)


def validate_skill_policy(skill_dir: Path, *, optional: bool = False) -> list[str]:
    policy_file = skill_dir / "agents/openai.yaml"
    if not policy_file.is_file():
        if optional:
            return []  # Codex permits metadata omission for implicit skills.
        return [f"Skill missing invocation policy: {skill_dir.name}/agents/openai.yaml"]

    try:
        raw = policy_file.read_text(encoding="utf-8")
        data = yaml.safe_load(raw)
    except (OSError, yaml.YAMLError) as error:
        return [f"Invalid skill metadata: {policy_file}: {error}"]
    if not isinstance(data, dict):
        return [f"Skill metadata must be a mapping: {policy_file}"]

    failures: list[str] = []
    interface = data.get("interface")
    if interface is not None:
        if not isinstance(interface, dict):
            failures.append(f"Skill interface metadata must be a mapping: {policy_file}")
        else:
            for field in ASTRA_INTERFACE_FIELDS:
                if field in interface and (
                    not isinstance(interface[field], str) or not interface[field].strip()
                ):
                    failures.append(
                        f"Skill interface {field} must be a non-empty string: {policy_file}"
                    )

    policy = data.get("policy")
    if policy is None:
        if not optional:
            failures.append(f"Skill policy must be a mapping: {policy_file}")
        return failures
    if not isinstance(policy, dict):
        failures.append(f"Skill policy must be a mapping: {policy_file}")
        return failures

    if "allow_implicit_invocation" not in policy:
        if not optional:
            failures.append(
                "Skill invocation policy must set allow_implicit_invocation: "
                f"{policy_file.as_posix()}"
            )
        return failures

    if type(policy["allow_implicit_invocation"]) is not bool:
        failures.append(f"Skill invocation policy must be boolean: {policy_file}")
        return failures

    occurrences = re.findall(
        r"(?m)^\s*allow_implicit_invocation\s*:",
        raw,
    )
    if len(occurrences) != 1:
        failures.append(
            "Skill invocation policy must set allow_implicit_invocation exactly once: "
            f"{policy_file.as_posix()}"
        )
    return failures


def validate_skill_folders(root: Path, source: str) -> tuple[list[str], list[str]]:
    pack_root = root / source
    if not pack_root.is_dir():
        return [], [f"Missing {source}/ directory."]

    skill_dirs = sorted(path for path in pack_root.iterdir() if path.is_dir())
    if not skill_dirs:
        return [], [f"No skill directories found under {source}/."]

    failures: list[str] = []
    boundary = pack_root.resolve()
    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            failures.append(f"Skill folder missing SKILL.md: {skill_dir.name}")
            continue

        frontmatter = skill_frontmatter(skill_file)
        if frontmatter is None:
            failures.append(f"Skill frontmatter is missing or malformed: {skill_file.as_posix()}")
        else:
            name = frontmatter.get("name", "")
            description = frontmatter.get("description", "")
            if not isinstance(name, str) or name != skill_dir.name:
                failures.append(
                    f"Skill name must match its directory: {skill_file.as_posix()} -> {name!r}"
                )
            if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
                failures.append(f"Skill name is invalid: {skill_file.as_posix()} -> {name!r}")
            if not isinstance(description, str) or not description.strip():
                failures.append(f"Skill description is missing: {skill_file.as_posix()}")

        failures.extend(validate_skill_policy(
            skill_dir, optional=source == pack_contract.MANIFEST_SOURCE,
        ))

        for markdown_file in sorted(skill_dir.rglob("*.md")):
            for resource_ref in skill_resource_references(markdown_file):
                resource_path = (markdown_file.parent / resource_ref).resolve()
                if not resource_path.is_relative_to(boundary):
                    failures.append(
                        f"Skill resource reference must stay inside {source}/: "
                        f"{markdown_file.as_posix()} -> {resource_ref}"
                    )
                    continue
                if not resource_path.exists():
                    failures.append(
                        "Skill resource reference is missing: "
                        f"{markdown_file.as_posix()} -> {resource_ref}"
                    )

    return [path.name for path in skill_dirs], failures


def validate_handles(paths: list[Path], names: set[str], label: str) -> list[str]:
    failures = []
    for path in paths:
        text = (markdown_without_fenced_code(path) if path.suffix == ".md"
                else path.read_text(encoding="utf-8"))
        for handle in sorted(set(SKILL_HANDLE_RE.findall(text)) - names):
            failures.append(f"{label} references missing skill: {path.as_posix()} -> ${handle}")
    return failures


def validate_astra(root: Path) -> tuple[list[str], list[str]]:
    names, failures = validate_skill_folders(root, pack_contract.MANIFEST_SOURCE)
    pack_root = root / pack_contract.MANIFEST_SOURCE
    paths = list(pack_root.rglob("*.md")) + list(pack_root.rglob("*.yaml"))
    paths.extend(root / name for name in CURRENT_ACTIVE_SURFACE_FILES if (root / name).is_file())
    failures.extend(validate_handles(paths, set(names), "Astra"))
    return names, failures


def validate_extra(root: Path, astra_names: list[str]) -> tuple[list[str], list[str]]:
    """Optional packages may hand off to Astra without joining its managed inventory."""
    names, failures = validate_skill_folders(root, EXTRA_SOURCE)
    for duplicate in sorted(set(names) & set(astra_names)):
        failures.append(f"Duplicate skill name across Astra and Extras: {duplicate}")
    pack_root = root / EXTRA_SOURCE
    paths = list(pack_root.rglob("*.md")) + list(pack_root.rglob("*.yaml"))
    failures.extend(validate_handles(paths, set(names) | set(astra_names), "Extra"))
    return names, failures


def astra_invocation_label(skill_dir: Path) -> str | None:
    policy_file = skill_dir / "agents/openai.yaml"
    if not policy_file.is_file():
        return ASTRA_IMPLICIT_LABEL
    try:
        data = yaml.safe_load(policy_file.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        return None
    if not isinstance(data, dict):
        return None
    policy = data.get("policy", {})
    if not isinstance(policy, dict):
        return None
    value = policy.get("allow_implicit_invocation", True)
    if type(value) is not bool:
        return None
    return ASTRA_IMPLICIT_LABEL if value else ASTRA_EXPLICIT_LABEL


def validate_astra_readme_catalog(root: Path, skill_names: list[str]) -> list[str]:
    readme = root / "README.md"
    if not readme.is_file():
        return []

    rows = ASTRA_README_ROW_RE.findall(readme.read_text(encoding="utf-8"))
    failures: list[str] = []
    row_names = [name for name, _, _ in rows]
    duplicates = {name for name in row_names if row_names.count(name) > 1}
    for name in sorted(duplicates):
        failures.append(f"README Astra catalog repeats skill: {name}")

    actual_names = set(row_names)
    expected_names = set(skill_names)
    for name in sorted(expected_names - actual_names):
        failures.append(f"README Astra catalog is missing skill: {name}")
    for name in sorted(actual_names - expected_names):
        failures.append(f"README Astra catalog contains unknown skill: {name}")

    for name, path_name, label in rows:
        if name != path_name:
            failures.append(
                f"README Astra catalog link disagrees with skill name: "
                f"{name} -> skills/astra/{path_name}/SKILL.md"
            )
            continue
        if name not in expected_names:
            continue
        expected_label = astra_invocation_label(
            root / pack_contract.MANIFEST_SOURCE / name
        )
        if expected_label is not None and label != expected_label:
            failures.append(
                f"README Astra catalog invocation disagrees with metadata: "
                f"{name} -> {label} (expected {expected_label})"
            )
    return failures


def validate_astra_selection_examples(root: Path, skill_names: list[str]) -> list[str]:
    path = root / ASTRA_SELECTION_EXAMPLES
    if not path.is_file():
        return [f"Missing Astra selection examples: {ASTRA_SELECTION_EXAMPLES}"]

    rows = ASTRA_EXAMPLE_ROW_RE.findall(path.read_text(encoding="utf-8"))
    failures: list[str] = []
    row_names = [name for name, _, _, _, _ in rows]
    duplicates = {name for name in row_names if row_names.count(name) > 1}
    for name in sorted(duplicates):
        failures.append(f"Astra selection examples repeat skill: {name}")

    actual_names = set(row_names)
    expected_names = set(skill_names)
    for name in sorted(expected_names - actual_names):
        failures.append(f"Astra selection examples are missing skill: {name}")
    for name in sorted(actual_names - expected_names):
        failures.append(f"Astra selection examples contain unknown skill: {name}")

    for name, path_name, request, expected, near_miss in rows:
        if name != path_name:
            failures.append(
                f"Astra selection example link disagrees with skill name: "
                f"{name} -> skills/astra/{path_name}/SKILL.md"
            )
        for field_name, value in (
            ("canonical request", request),
            ("expected behavior", expected),
            ("nearest non-match", near_miss),
        ):
            if not value.strip():
                failures.append(
                    f"Astra selection example {field_name} is empty: {name}"
                )
    return failures


def validate_active_surfaces(root: Path) -> list[str]:
    failures: list[str] = []
    repository = root.resolve()
    paths = {root / relative for relative in CURRENT_ACTIVE_SURFACE_FILES}
    for path in sorted(paths):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        for token in STALE_ACTIVE_TOKENS:
            if token in text:
                failures.append(f"Active surface contains stale token: {relative} -> {token}")
        for link in MARKDOWN_LINK_RE.findall(FENCED_CODE_RE.sub("", text)):
            try:
                target = urlsplit(link)
                if target.scheme or target.netloc or not target.path:
                    continue
                local = Path(unquote(target.path))
                if not local.anchor and (path.parent / local).resolve(strict=True).is_relative_to(repository):
                    continue
            except (OSError, RuntimeError, ValueError):
                # Malformed URLs, missing files and link loops all need a source location.
                pass
            failures.append(f"Broken repository link: {relative} -> {link}")
    return failures


def validate_required_docs(root: Path) -> list[str]:
    return [
        f"Missing required repository file: {relative}"
        for relative in CURRENT_REQUIRED_FILES
        if not (root / relative).is_file()
    ]


def global_agents_template_skill_references(root: Path) -> list[str]:
    template = root / GLOBAL_AGENTS_TEMPLATE
    if not template.is_file():
        return []
    refs: set[str] = set()
    for match in RESOURCE_REF_RE.finditer(template.read_text(encoding="utf-8")):
        token = match.group(1).removeprefix("$")
        if re.match(r"^[a-z0-9][a-z0-9-]*$", token):
            refs.add(token)
    return sorted(refs)


def validate_global_agents_template(root: Path, skill_names: list[str]) -> list[str]:
    names = set(skill_names)
    failures = []
    refs = set(global_agents_template_skill_references(root))
    for skill_name in sorted(refs):
        if skill_name not in names:
            failures.append(
                f"{GLOBAL_AGENTS_TEMPLATE} references missing skill: {skill_name}"
            )
    template = root / GLOBAL_AGENTS_TEMPLATE
    if template.is_file():
        text = template.read_text(encoding="utf-8")
        if not re.match(r"\A# Global Codex Instructions[ \t]*(?:\r?\n|\Z)", text):
            failures.append(
                f"{GLOBAL_AGENTS_TEMPLATE} must begin with # Global Codex Instructions"
            )
        heading = pack_contract.BOOTSTRAP_HEADING
        try:
            span = pack_contract.level_two_section_span(text, heading, ignore_case=True)
        except ValueError as error:
            return [*failures, f"{GLOBAL_AGENTS_TEMPLATE}: {error}"]
        if span is None:
            return [*failures, f"{GLOBAL_AGENTS_TEMPLATE} must contain {heading}"]
        managed = text[span[0] : span[1]]
        for token in GLOBAL_AGENTS_FORBIDDEN_TOKENS:
            if token in managed:
                failures.append(
                    f"{GLOBAL_AGENTS_TEMPLATE} must leave environment-specific "
                    f"instructions local; found {token}"
                )
    return failures


def repo_skill_dir(root: Path, skill_name: str, source: str) -> Path | None:
    candidate = root / source / skill_name
    return candidate if candidate.is_dir() else None


def compare_dirs(expected: Path, actual: Path) -> list[str]:
    failures: list[str] = []
    try:
        expected_entries = pack_contract.tree_entries(expected, ignore=pack_contract.ignored_skill_cache)
    except (OSError, ValueError) as error:
        failures.append(f"Unsafe repo skill tree: {error}")
        return failures
    try:
        actual_entries = pack_contract.tree_entries(actual, ignore=pack_contract.ignored_skill_cache)
    except (OSError, ValueError) as error:
        failures.append(f"Unsafe installed skill tree: {error}")
        return failures

    expected_entries = {
        name: entry
        for name, entry in expected_entries.items()
        if not name.endswith(":Zone.Identifier")
    }
    actual_entries = {
        name: entry
        for name, entry in actual_entries.items()
        if not name.endswith(":Zone.Identifier")
    }
    for name in sorted(expected_entries.keys() - actual_entries.keys()):
        failures.append(f"Only in repo: {expected_entries[name][0]} {name}")
    for name in sorted(actual_entries.keys() - expected_entries.keys()):
        failures.append(
            f"Only in installed copy: {actual_entries[name][0]} {name}"
        )
    for name in sorted(expected_entries.keys() & actual_entries.keys()):
        expected_kind, expected_content = expected_entries[name]
        actual_kind, actual_content = actual_entries[name]
        if expected_kind != actual_kind:
            failures.append(
                f"Entry types differ: {expected_kind} {actual_kind} {name}"
            )
        elif expected_content != actual_content:
            failures.append(f"Files differ: {expected / name} {actual / name}")
    return failures


def read_installed_manifest(
    installed_root: Path, extra: str | None = None,
) -> tuple[set[str], dict[str, str], list[str]]:
    manifest_path = installed_root / pack_contract.manifest_name(extra)
    try:
        pack_contract.reject_unsafe_redirect(
            manifest_path, "installed skill manifest"
        )
    except ValueError as error:
        return set(), {}, [f"Installed skill manifest path is unsafe: {error}"]
    if not manifest_path.is_file():
        return set(), {}, []
    try:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return set(), {}, [f"Installed skill manifest is invalid: {manifest_path}: {error}"]
    return pack_contract.parse_managed_manifest_payload(payload, extra=extra)


def validate_installed_skills(
    root: Path,
    skill_names: list[str],
    installed_skills_dir: str,
    require_all_installed: bool,
    *,
    extra: str | None = None,
) -> list[str]:
    failures: list[str] = []
    source = pack_contract.MANIFEST_SOURCE
    if extra is not None:
        if extra not in skill_names or not pack_contract.SKILL_NAME_RE.fullmatch(extra):
            return [f"Unknown Extra: {extra}"]
        source = EXTRA_SOURCE
        skill_names = [extra]
        require_all_installed = True
    if not installed_skills_dir:
        if require_all_installed:
            return ["Installed skill verification requires --installed-root or AGENT_SKILLS_DIR."]
        return failures

    installed_root = Path(installed_skills_dir).expanduser()
    try:
        pack_contract.reject_unsafe_redirect(
            installed_root, "installed skills root"
        )
    except ValueError as error:
        return [f"Installed skills root is unsafe: {error}"]
    if not installed_root.is_dir():
        return [f"AGENT_SKILLS_DIR does not exist or is not a directory: {installed_root}"]

    names = set(skill_names)
    manifest_path = installed_root / pack_contract.manifest_name(extra)
    manifest_exists = manifest_path.is_file()
    if require_all_installed and not manifest_exists:
        failures.append(
            "Required installed skill manifest is missing: "
            f"{manifest_path}"
        )
    managed_names, managed_hashes, manifest_failures = read_installed_manifest(
        installed_root, extra
    )
    failures.extend(manifest_failures)
    for stale_name in sorted(managed_names - names):
        failures.append(f"Installed manifest contains retired managed skill: {stale_name}")
    for unmanaged_name in sorted(names - managed_names):
        if manifest_exists:
            failures.append(f"Installed manifest is missing active managed skill: {unmanaged_name}")

    for skill_name in sorted(names & managed_names):
        source_dir = repo_skill_dir(root, skill_name, source)
        if source_dir is None:
            continue
        try:
            source_hash = pack_contract.tree_hash(source_dir, ignore=pack_contract.ignored_skill_cache)
        except (OSError, ValueError) as error:
            failures.append(f"Unsafe repo skill tree for {skill_name}: {error}")
            continue
        if managed_hashes.get(skill_name) != source_hash:
            failures.append(f"Installed manifest hash differs from repo: {skill_name}")

    for skill_name in skill_names:
        source_dir = repo_skill_dir(root, skill_name, source)
        if source_dir is None:
            failures.append(f"Repo skill path not found for installed skill comparison: {skill_name}")
            continue
        installed_dir = installed_root / skill_name
        if not installed_dir.is_dir():
            if require_all_installed:
                failures.append(f"Installed skill missing from AGENT_SKILLS_DIR: {skill_name}")
            continue
        diffs = compare_dirs(source_dir, installed_dir)
        if diffs:
            failures.append(f"Installed skill differs from repo: {skill_name}")
            failures.extend(indent_lines("\n".join(diffs)))
    return failures


def published_markdown_files(root: Path) -> list[Path]:
    files = [
        root / name for name in CURRENT_ACTIVE_SURFACE_FILES
        if "/" not in name and (root / name).is_file()
    ]
    for relative_root in PUBLISHED_MARKDOWN_ROOTS:
        directory = root / relative_root
        if directory.is_dir():
            files.extend(sorted(directory.rglob("*.md")))
    return files


def validate_trailing_whitespace(root: Path) -> list[str]:
    failures: list[str] = []
    for path in published_markdown_files(root):
        relative = path.relative_to(root).as_posix()
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if TRAILING_WHITESPACE_RE.search(line):
                failures.append(f"{relative}:{line_number}")
    if failures:
        return ["Trailing whitespace found:", *indent_lines("\n".join(failures))]
    return []


def publication_inventory(root: Path, *, verbose: bool) -> tuple[set[Path], list[str]]:
    indexed = run_git(["ls-files", "-z"], cwd=root)
    new = run_git(["ls-files", "-z", "--others", "--exclude-standard"], cwd=root)
    for result in (indexed, new):
        if result.returncode:
            return set(), [f"git ls-files failed: {result.stderr.strip()}"]
    tracked = set(indexed.stdout.split("\0")) - {""}
    untracked = set(new.stdout.split("\0")) - {""}
    files = {root / name for name in tracked | untracked if (root / name).is_file()}
    if verbose:
        print(f"Git index: {len(tracked)} files")
        print(f"Working inventory: {len(files)} files ({len(untracked)} untracked)")
    return files, [] if tracked else ["No tracked files found."]


def validate_public_references(root: Path, files: set[Path]) -> list[str]:
    """Check that local dependencies will exist without ignored working files."""
    available = files | {parent for path in files for parent in path.parents}
    failures: list[str] = []
    for path in sorted(files):
        relative = path.relative_to(root).as_posix()
        if relative in CURRENT_ACTIVE_SURFACE_FILES:
            links = MARKDOWN_LINK_RE.findall(markdown_without_fenced_code(path))
        elif path.suffix == ".md" and relative.startswith(("skills/astra/", "skills/extra/")):
            links = skill_resource_references(path)
        else:
            continue
        for link in links:
            try:
                url = urlsplit(link)
            except ValueError:
                continue  # The link validator reports malformed URLs.
            if url.scheme or url.netloc or not url.path:
                continue
            local = Path(unquote(url.path))
            if local.anchor:
                continue
            target = Path(os.path.abspath(path.parent / local))
            if target.is_relative_to(root) and target not in available and target.exists():
                failures.append(f"Reference depends on unpublished local content: {relative} -> {link}")
    return failures


def validate_public_mode(root: Path, *, verbose: bool = False) -> list[str]:
    failures: list[str] = []
    files, problems = publication_inventory(root, verbose=verbose)
    failures.extend(problems)
    if not problems:
        failures.extend(validate_public_references(root, files))

    ignored = run_git(["ls-files", "-ci", "--exclude-standard"], cwd=root)
    if ignored.returncode != 0:
        failures.append(f"git ls-files ignored scan failed: {ignored.stderr.strip()}")
    elif ignored.stdout.strip():
        failures.append("Tracked files match ignore rules:")
        failures.extend(indent_lines(ignored.stdout))

    grep = run_git(
        [
            "grep",
            "--no-color",
            "--untracked",
            "--exclude-standard",
            "-n",
            "-I",
            "-E",
            LOCAL_IDENTIFIER_RE.pattern,
            "--",
            *PUBLIC_CURRENT_SCAN_PATHS,
        ],
        cwd=root,
    )
    if grep.returncode == 0:
        for hit in grep.stdout.splitlines():
            if hit.startswith("scripts/validate_skills.py:"):
                continue
            if any(marker in hit for marker in PUBLIC_SCAN_SAFE_MARKERS):
                continue
            # A newly added file can contain real credentials. Keep values out of CI logs.
            location = re.match(r"^(.+?:\d+):", hit)
            where = location[1] if location else "unknown location"
            failures.append(f"Potential local identifier or secret pattern in current public surface: {where}")
    elif grep.returncode != 1:
        failures.append(f"git grep local identifier scan failed: {grep.stderr.strip()}")

    return failures


def validate_git_diff_check(root: Path) -> list[str]:
    failures: list[str] = []
    for label, args in (
        ("working tree", ["diff", "--check"]),
        ("staged diff", ["diff", "--cached", "--check"]),
    ):
        diff_check = run_git(args, cwd=root)
        output = (diff_check.stdout + diff_check.stderr).strip()
        if diff_check.returncode != 0 or output:
            failures.append(f"git diff --check failed for {label}:")
            failures.extend(indent_lines(output))
    return failures


def indent_lines(text: str) -> list[str]:
    if not text:
        return []
    return [f"  {line}" for line in text.rstrip().splitlines()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate repo-specific skill-pack integrity.",
        prog="python -m scripts.validate_skills",
    )
    parser.add_argument("--public", "--release", action="store_true", dest="public_mode")
    parser.add_argument(
        "--extra", metavar="NAME",
        help="Check installed parity for just this Extra (default target: ~/.agents/skills).",
    )
    parser.add_argument(
        "--installed-root",
        default=os.environ.get("AGENT_SKILLS_DIR", ""),
        help="Shared installed directory to compare against Astra or the selected Extra.",
    )
    parser.add_argument(
        "--require-installed",
        action="store_true",
        default=os.environ.get("AGENT_SKILLS_REQUIRE_ALL", "0") == "1",
        help="Require the full Astra installation. A named Extra always requires its own installation.",
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = repo_root()
    os.chdir(root)

    failures: list[str] = []
    astra_names, astra_failures = validate_astra(root)
    failures.extend(astra_failures)
    failures.extend(validate_astra_readme_catalog(root, astra_names))
    failures.extend(validate_astra_selection_examples(root, astra_names))
    failures.extend(validate_required_docs(root))
    failures.extend(validate_active_surfaces(root))
    failures.extend(validate_global_agents_template(root, astra_names))
    extra_names, extra_failures = validate_extra(root, astra_names)
    failures.extend(extra_failures)
    installed_root = args.installed_root
    if args.extra is not None and not installed_root:
        installed_root = str(Path.home() / ".agents/skills")
    failures.extend(
        validate_installed_skills(
            root,
            extra_names if args.extra is not None else astra_names,
            installed_root,
            args.require_installed,
            extra=args.extra,
        )
    )
    failures.extend(validate_trailing_whitespace(root))
    if args.public_mode:
        failures.extend(validate_public_mode(root, verbose=args.verbose))
    failures.extend(validate_git_diff_check(root))

    if args.verbose:
        if not args.public_mode:
            publication_inventory(root, verbose=True)
        print(f"Astra skill folders: {len(astra_names)}, extra: {len(extra_names)}")

    if failures:
        for failure in failures:
            print(f"- {failure}")
        print("Public readiness check failed." if args.public_mode else "Skill validation failed.")
        return 1

    print("Public readiness check passed." if args.public_mode else "Skill validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
