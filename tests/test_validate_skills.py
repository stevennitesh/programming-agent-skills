from __future__ import annotations

import json
import shutil
import stat
import subprocess
import sys
import tomllib
import uuid
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import pytest_focused, pytest_runtime, skill_pack_contract, validate_skills


def write_skill(root: Path, name: str, body: str = "", *, pack: str = "extra") -> Path:
    skill_dir = root / "skills" / pack / name
    (skill_dir / "agents").mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: Example skill.\n---\n\n{body}\n",
        encoding="utf-8",
    )
    (skill_dir / "agents/openai.yaml").write_text(
        "policy:\n  allow_implicit_invocation: true\n",
        encoding="utf-8",
    )
    return skill_dir


def test_astra_validates_implicit_metadata_resources_and_own_routes(tmp_path: Path) -> None:
    skill = tmp_path / "skills/astra/example"
    skill.mkdir(parents=True)
    entry = skill / "SKILL.md"
    entry.write_text("---\nname: example\ndescription: Example task.\n---\n", encoding="utf-8")
    write_skill(tmp_path, "optional")
    assert validate_skills.validate_astra(tmp_path) == (["example"], [])
    (skill / "agents").mkdir()
    policy = skill / "agents/openai.yaml"
    policy.write_text("policy:\n  allow_implicit_invocation: False\n", encoding="utf-8")
    assert validate_skills.validate_astra(tmp_path)[1] == []
    policy.write_text("policy:\n  allow_implicit_invocation: 'false'\n", encoding="utf-8")
    assert any("boolean" in item for item in validate_skills.validate_astra(tmp_path)[1])
    policy.write_text(
        "policy:\n  allow_implicit_invocation: false\n  broken: [\n",
        encoding="utf-8",
    )
    assert any(
        "Invalid skill metadata" in item
        for item in validate_skills.validate_astra(tmp_path)[1]
    )
    policy.unlink()
    entry.write_text(entry.read_text() + (
        "Read [guide](references/missing.md). Use $optional.\n"
        "Read [extra](../../extra/optional/SKILL.md).\n"
    ))
    failures = validate_skills.validate_astra(tmp_path)[1]
    assert any("resource reference is missing" in item for item in failures)
    assert any("Astra references missing skill" in item for item in failures)
    assert any("must stay inside skills/astra/" in item for item in failures)


def test_astra_metadata_rejects_invalid_optional_interface_fields(
    tmp_path: Path,
) -> None:
    skill = tmp_path / "skills/astra/example"
    (skill / "agents").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: example\ndescription: Example task.\n---\n",
        encoding="utf-8",
    )
    (skill / "agents/openai.yaml").write_text(
        "interface:\n"
        "  display_name: []\n"
        "  short_description: \"\"\n"
        "policy:\n"
        "  allow_implicit_invocation: false\n",
        encoding="utf-8",
    )

    failures = validate_skills.validate_astra(tmp_path)[1]

    assert any("display_name must be a non-empty string" in item for item in failures)
    assert any("short_description must be a non-empty string" in item for item in failures)


def test_astra_readme_catalog_matches_packages_and_invocation_metadata(
    tmp_path: Path,
) -> None:
    automatic = tmp_path / "skills/astra/automatic"
    automatic.mkdir(parents=True)
    (automatic / "SKILL.md").write_text(
        "---\nname: automatic\ndescription: Automatic task.\n---\n",
        encoding="utf-8",
    )

    explicit = tmp_path / "skills/astra/explicit"
    (explicit / "agents").mkdir(parents=True)
    (explicit / "SKILL.md").write_text(
        "---\nname: explicit\ndescription: Explicit task.\n---\n",
        encoding="utf-8",
    )
    (explicit / "agents/openai.yaml").write_text(
        "policy:\n  allow_implicit_invocation: false\n",
        encoding="utf-8",
    )

    readme = tmp_path / "README.md"
    readme.write_text(
        "| Your task | Skill | Use |\n"
        "| --- | --- | --- |\n"
        "| Automatic work | [$automatic](skills/astra/automatic/SKILL.md) | "
        "Automatic when relevant |\n"
        "| Explicit work | [$explicit](skills/astra/explicit/SKILL.md) | "
        "Request explicitly |\n",
        encoding="utf-8",
    )

    assert validate_skills.validate_astra_readme_catalog(
        tmp_path, ["automatic", "explicit"]
    ) == []

    readme.write_text(
        "| Your task | Skill | Use |\n"
        "| --- | --- | --- |\n"
        "| Wrong mode | [$automatic](skills/astra/automatic/SKILL.md) | "
        "Request explicitly |\n"
        "| Wrong link | [$explicit](skills/astra/automatic/SKILL.md) | "
        "Request explicitly |\n"
        "| Duplicate | [$explicit](skills/astra/explicit/SKILL.md) | "
        "Request explicitly |\n"
        "| Unknown | [$retired](skills/astra/retired/SKILL.md) | "
        "Automatic when relevant |\n",
        encoding="utf-8",
    )

    failures = validate_skills.validate_astra_readme_catalog(
        tmp_path, ["automatic", "explicit", "missing"]
    )

    assert "README Astra catalog repeats skill: explicit" in failures
    assert "README Astra catalog is missing skill: missing" in failures
    assert "README Astra catalog contains unknown skill: retired" in failures
    assert any("link disagrees with skill name: explicit" in item for item in failures)
    assert any("invocation disagrees with metadata: automatic" in item for item in failures)


def test_astra_selection_examples_match_managed_inventory(tmp_path: Path) -> None:
    examples = tmp_path / validate_skills.ASTRA_SELECTION_EXAMPLES
    examples.parent.mkdir(parents=True)
    examples.write_text(
        "| Skill | Canonical request | Expected behavior | Nearest non-match |\n"
        "| --- | --- | --- | --- |\n"
        "| [$automatic](../../skills/astra/automatic/SKILL.md) | request | expected | near miss |\n"
        "| [$explicit](../../skills/astra/explicit/SKILL.md) | request | expected | near miss |\n",
        encoding="utf-8",
    )

    assert validate_skills.validate_astra_selection_examples(
        tmp_path, ["automatic", "explicit"]
    ) == []

    examples.write_text(
        "| Skill | Canonical request | Expected behavior | Nearest non-match |\n"
        "| --- | --- | --- | --- |\n"
        "| [$automatic](../../skills/astra/automatic/SKILL.md) | request | expected | near miss |\n"
        "| [$explicit](../../skills/astra/automatic/SKILL.md) | request | expected | near miss |\n"
        "| [$explicit](../../skills/astra/explicit/SKILL.md) | request | expected | near miss |\n"
        "| [$retired](../../skills/astra/retired/SKILL.md) | request | expected | near miss |\n",
        encoding="utf-8",
    )

    failures = validate_skills.validate_astra_selection_examples(
        tmp_path, ["automatic", "explicit", "missing"]
    )

    assert "Astra selection examples repeat skill: explicit" in failures
    assert "Astra selection examples are missing skill: missing" in failures
    assert "Astra selection examples contain unknown skill: retired" in failures
    assert any("link disagrees with skill name: explicit" in item for item in failures)


def test_astra_frontmatter_uses_yaml_and_rejects_nonstring_identity(
    tmp_path: Path,
) -> None:
    skill = tmp_path / "skills/astra/example"
    skill.mkdir(parents=True)
    entry = skill / "SKILL.md"
    entry.write_text(
        "---\n"
        "name: example\n"
        "description: >-\n"
        "  Multi-line discovery description\n"
        "  remains valid YAML.\n"
        "---\n",
        encoding="utf-8",
    )

    assert validate_skills.validate_astra(tmp_path) == (["example"], [])

    entry.write_text(
        "---\nname: [example]\ndescription: 123\n---\n",
        encoding="utf-8",
    )
    _, failures = validate_skills.validate_astra(tmp_path)

    assert any("Skill name must match its directory" in item for item in failures)
    assert any("Skill name is invalid" in item for item in failures)
    assert any("Skill description is missing" in item for item in failures)


def test_required_docs_include_active_guides_without_retired_files(tmp_path: Path) -> None:
    retired_contracts = {
        "AGENTS_PORTABLE_FALLBACK.md",
        "docs/agents/engineering-contract.md",
        "skills/astra/repo-bootstrap/templates/engineering-contract.md",
    }
    for relative in validate_skills.CURRENT_REQUIRED_FILES:
        if relative in retired_contracts:
            continue
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("current\n", encoding="utf-8")

    assert validate_skills.validate_required_docs(tmp_path) == []

    for name in ("AGENTS.md", "docs/astra/skill-audit.md", "docs/astra/user-guide.md"):
        (tmp_path / name).unlink()
        assert validate_skills.validate_required_docs(tmp_path) == [
            f"Missing required repository file: {name}"
        ]
        (tmp_path / name).write_text("current\n", encoding="utf-8")


def test_guide_links_and_handles_are_checked_without_scanning_archived_examples(
    tmp_path: Path,
) -> None:
    write_skill(tmp_path, "example", pack="astra")
    guide = tmp_path / "docs/astra/user-guide.md"
    guide.parent.mkdir(parents=True)
    guide.write_text(
        "[Missing](removed.md#start) [Local](#intro) [Web](https://example.com/)\n"
        "[Related](other%20guide.md#details) $missing\n"
        "[Outside](../../../) [Malformed](https://[)\n"
        "```md\n[Example](placeholder.md)\n```\n",
        encoding="utf-8",
    )
    (guide.parent / "other guide.md").write_text("## Details\n", encoding="utf-8")
    archive = tmp_path / "docs/research/prior.md"
    archive.parent.mkdir()
    archive.write_text("[Old](old.md) $retired\n", encoding="utf-8")
    assert validate_skills.validate_active_surfaces(tmp_path) == [
        "Broken repository link: docs/astra/user-guide.md -> removed.md#start",
        "Broken repository link: docs/astra/user-guide.md -> ../../../",
        "Broken repository link: docs/astra/user-guide.md -> https://[",
    ]
    assert validate_skills.validate_astra(tmp_path)[1] == [
        f"Astra references missing skill: {guide.as_posix()} -> $missing"
    ]


def test_manifest_rejects_nonscalar_source_without_crashing() -> None:
    _, _, failures = skill_pack_contract.parse_managed_manifest_payload({
        "format": 1, "source": [], "skills": [], "hashes": {},
    })
    assert "Installed skill manifest source must be skills/astra." in failures


def install_example_skill(
    root: Path,
    installed: Path,
    *,
    manifest_payload: dict[str, object] | None = None,
    write_manifest: bool = True,
) -> tuple[Path, Path, Path]:
    source = write_skill(root, "example", pack="astra")
    destination = installed / "example"
    shutil.copytree(source, destination)
    manifest = installed / validate_skills.INSTALLED_MANIFEST
    if write_manifest:
        payload = manifest_payload or {
            "format": 1,
            "source": "skills/astra",
            "skills": ["example"],
            "hashes": {"example": skill_pack_contract.tree_hash(source)},
        }
        manifest.write_text(json.dumps(payload), encoding="utf-8")
    return source, destination, manifest


def test_installed_astra_parity_ignores_runtime_caches_but_rejects_legacy_source(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "installed"
    source, destination, manifest = install_example_skill(root, installed)
    for folder in (source, destination):
        cache = folder / "__pycache__"
        cache.mkdir(parents=True)
        (cache / "helper.pyc").write_bytes(str(folder).encode())
    assert validate_skills.validate_installed_skills(root, ["example"], str(installed), True) == []
    payload = json.loads(manifest.read_text())
    payload["source"] = "skills/custom"
    manifest.write_text(json.dumps(payload))
    failures = validate_skills.validate_installed_skills(root, ["example"], str(installed), True)
    assert any("source must be skills/astra" in item for item in failures)


def test_extra_validation_covers_markdown_and_cross_skill_references(tmp_path: Path) -> None:
    example = write_skill(tmp_path, "example", "Read [guide](GUIDE.md).")
    (example / "GUIDE.md").write_text("# Guide\n", encoding="utf-8")
    review = write_skill(tmp_path, "review")
    (review / "BASE.md").write_text("# Baseline\n", encoding="utf-8")
    (example / "SKILL.md").write_text(
        "---\nname: example\ndescription: Example skill.\n---\n\n"
        "Read [guide](GUIDE.md) and [baseline](../review/BASE.md).\n",
        encoding="utf-8",
    )

    names, failures = validate_skills.validate_extra(tmp_path, [])

    assert names == ["example", "review"]
    assert failures == []


def test_extra_validation_rejects_missing_reference_and_policy(tmp_path: Path) -> None:
    skill = write_skill(tmp_path, "example", "Read [missing](MISSING.md).")
    (skill / "agents/openai.yaml").unlink()

    _, failures = validate_skills.validate_extra(tmp_path, [])

    assert any("missing invocation policy" in failure for failure in failures)
    assert any("resource reference is missing" in failure for failure in failures)


def test_extra_validation_rejects_missing_nested_markdown_reference(tmp_path: Path) -> None:
    skill = write_skill(tmp_path, "example")
    (skill / "GUIDE.md").write_text(
        "Read [missing](references/MISSING.md).\n",
        encoding="utf-8",
    )

    _, failures = validate_skills.validate_extra(tmp_path, [])

    assert len(failures) == 1
    assert "resource reference is missing" in failures[0]
    assert (skill / "GUIDE.md").as_posix() in failures[0]
    assert "references/MISSING.md" in failures[0]


def test_extra_can_hand_off_to_astra_but_cannot_shadow_it(tmp_path: Path) -> None:
    write_skill(tmp_path, "optional", "Use $research or $optional.")
    assert validate_skills.validate_extra(tmp_path, ["research"]) == (["optional"], [])

    write_skill(tmp_path, "research")
    _, failures = validate_skills.validate_extra(tmp_path, ["research"])
    assert any("Duplicate skill name" in error and "research" in error for error in failures)


def test_global_bootstrap_validation_requires_one_managed_section(
    tmp_path: Path,
) -> None:
    template = tmp_path / validate_skills.GLOBAL_AGENTS_TEMPLATE
    template.write_text(
        "# Global Codex Instructions\n\n"
        "```markdown\n## Skill pack bootstrap\n```\n",
        encoding="utf-8",
    )

    failures = validate_skills.validate_global_agents_template(
        tmp_path, ["repo-bootstrap", "skill-router"]
    )

    assert any("must contain ## Skill pack bootstrap" in item for item in failures)

    template.write_text(
        "# Global Codex Instructions\n\n"
        "## Skill pack bootstrap\n\nManaged.\n\n"
        "## Skill Pack Bootstrap\n\nDuplicate.\n",
        encoding="utf-8",
    )
    failures = validate_skills.validate_global_agents_template(
        tmp_path, ["repo-bootstrap", "skill-router"]
    )
    assert any("exactly one" in item for item in failures)


def test_global_bootstrap_validation_checks_optional_skill_references(
    tmp_path: Path,
) -> None:
    template = tmp_path / validate_skills.GLOBAL_AGENTS_TEMPLATE
    content = (
        "# Global Codex Instructions\n\n"
        "## Skill pack bootstrap\n\nManaged.\n"
    )
    names = ["repo-bootstrap", "context-hygiene", "change-review"]
    template.write_text(content, encoding="utf-8")
    assert validate_skills.validate_global_agents_template(tmp_path, names) == []

    template.write_text(content + "Use `$missing-skill`.\n", encoding="utf-8")
    assert validate_skills.validate_global_agents_template(tmp_path, names) == [
        f"{validate_skills.GLOBAL_AGENTS_TEMPLATE} references missing skill: missing-skill"
    ]


def test_extra_rejects_unknown_skill(tmp_path: Path) -> None:
    write_skill(tmp_path, "example", "Route to `$missing-skill`.")

    _, failures = validate_skills.validate_extra(tmp_path, [])

    assert len(failures) == 1
    assert "missing skill" in failures[0]
    assert "skills/extra/example/SKILL.md" in failures[0]
    assert "$missing-skill" in failures[0]


def test_extra_rejects_unknown_yaml_handle(tmp_path: Path) -> None:
    skill = write_skill(tmp_path, "example")
    (skill / "agents/openai.yaml").write_text(
        "policy:\n"
        "  allow_implicit_invocation: true\n"
        "interface:\n"
        "  default_prompt: Use $missing-skill.\n",
        encoding="utf-8",
    )

    _, failures = validate_skills.validate_extra(tmp_path, [])

    assert len(failures) == 1
    assert "missing skill" in failures[0]
    assert "skills/extra/example/agents/openai.yaml" in failures[0]
    assert "$missing-skill" in failures[0]


def test_active_surface_validation_rejects_retired_improvement_names_only_on_active_surfaces(
    tmp_path: Path,
) -> None:
    (tmp_path / "README.md").write_text(
        "Use improve-codebase-architecture.\n", encoding="utf-8"
    )
    historical = tmp_path / "docs/validation/transcripts/historical.md"
    historical.parent.mkdir(parents=True)
    historical.write_text("Used improve-codebase-architecture.\n", encoding="utf-8")

    failures = validate_skills.validate_active_surfaces(tmp_path)

    assert failures == [
        "Active surface contains stale token: README.md -> "
        "improve-codebase-architecture"
    ]

    (tmp_path / "README.md").write_text("Use $improve-codebase.\n", encoding="utf-8")
    assert validate_skills.validate_active_surfaces(tmp_path) == [
        "Active surface contains stale token: README.md -> $improve-codebase"
    ]


def test_installed_validation_preserves_unrelated_skills(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "installed"
    installed.mkdir()
    (installed / "finance-brain").mkdir()
    install_example_skill(root, installed)

    failures = validate_skills.validate_installed_skills(
        root,
        ["example"],
        str(installed),
        True,
    )

    assert failures == []


def test_installed_validation_rejects_empty_directory_drift(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "installed"
    _, destination, _ = install_example_skill(root, installed)
    (destination / "extra-empty").mkdir()

    failures = validate_skills.validate_installed_skills(
        root,
        ["example"],
        str(installed),
        True,
    )

    assert "Installed skill differs from repo: example" in failures
    assert any(
        "Only in installed copy: directory extra-empty" in failure
        for failure in failures
    )


def test_installed_validation_rejects_symlinked_and_empty_directory_drift(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "installed"
    _, destination, _ = install_example_skill(root, installed)
    (destination / "extra-empty").mkdir()
    external = tmp_path / "external-skill.md"
    external.write_bytes((destination / "SKILL.md").read_bytes())
    (destination / "SKILL.md").unlink()
    try:
        (destination / "SKILL.md").symlink_to(external)
    except OSError as error:
        pytest.skip(f"symlink creation unavailable: {error}")
    failures = validate_skills.validate_installed_skills(
        root,
        ["example"],
        str(installed),
        True,
    )

    assert "Installed skill differs from repo: example" in failures
    assert any("Unsafe special tree entry" in failure for failure in failures)


@pytest.mark.parametrize("unsafe_kind", ["root", "manifest"])
def test_installed_validation_rejects_reparse_root_and_manifest_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    unsafe_kind: str,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "installed"
    _, _, manifest = install_example_skill(root, installed)
    unsafe = installed if unsafe_kind == "root" else manifest
    original_lstat = skill_pack_contract.os.lstat
    reparse_flag = 0x400
    monkeypatch.setattr(
        skill_pack_contract.stat,
        "FILE_ATTRIBUTE_REPARSE_POINT",
        reparse_flag,
        raising=False,
    )

    class ReparseMetadata:
        def __init__(self, metadata):
            self.st_mode = metadata.st_mode
            self.st_file_attributes = (
                getattr(metadata, "st_file_attributes", 0) | reparse_flag
            )

    def fake_lstat(path):
        metadata = original_lstat(path)
        if Path(path) == unsafe:
            return ReparseMetadata(metadata)
        return metadata

    monkeypatch.setattr(skill_pack_contract.os, "lstat", fake_lstat)

    failures = validate_skills.validate_installed_skills(
        root, ["example"], str(installed), True
    )

    assert any("unsafe" in failure.lower() for failure in failures)


def test_installed_validation_rejects_manifest_contract_and_hash_drift(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "installed"
    install_example_skill(
        root,
        installed,
        manifest_payload={
            "format": 2,
            "source": "legacy/source",
            "skills": ["example"],
            "hashes": {"example": "0" * 64},
        },
    )

    failures = validate_skills.validate_installed_skills(
        root,
        ["example"],
        str(installed),
        True,
    )

    assert "Installed skill manifest must use format 1." in failures
    assert "Installed skill manifest source must be skills/astra." in failures
    assert "Installed manifest hash differs from repo: example" in failures


def test_required_installed_validation_rejects_a_missing_manifest(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "installed"
    install_example_skill(root, installed, write_manifest=False)

    failures = validate_skills.validate_installed_skills(
        root,
        ["example"],
        str(installed),
        True,
    )

    assert len(failures) == 1
    assert "installed skill manifest is missing" in failures[0]
    assert str(installed / validate_skills.INSTALLED_MANIFEST) in failures[0]


@pytest.mark.parametrize("pack", ["astra", "extra"])
def test_public_mode_scans_only_current_public_paths(
    tmp_path: Path, pack: str,
) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True, capture_output=True)
    (tmp_path / "README.md").write_text(
        "Contact: fixture@example.invalid\npassword: correct-horse-battery-staple\n",
        encoding="utf-8",
    )
    historical = tmp_path / "docs/research/historical.md"
    historical.parent.mkdir(parents=True)
    historical.write_text("Contact: historical@sample.invalid\n", encoding="utf-8")
    active = tmp_path / f"skills/{pack}/example/SKILL.md"
    active.parent.mkdir(parents=True)
    active.write_text("Example skill.\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True, capture_output=True)

    assert validate_skills.validate_public_mode(tmp_path) == []

    active.write_text("token: synthetic-fixture-value\n", encoding="utf-8")
    failures = validate_skills.validate_public_mode(tmp_path)
    assert len(failures) == 1
    assert f"skills/{pack}/example/SKILL.md:1" in failures[0]
    assert "synthetic-fixture-value" not in failures[0]
    assert "historical@sample.invalid" not in failures[0]

    active.write_text("Example skill.\n", encoding="utf-8")
    assert validate_skills.validate_public_mode(tmp_path) == []


def test_git_diff_validation_checks_worktree_and_index(tmp_path: Path) -> None:
    def git(*args: str) -> None:
        subprocess.run(
            ["git", *args], cwd=tmp_path, check=True, capture_output=True,
        )

    git("init", "-q")
    git("config", "core.whitespace", "blank-at-eol")
    tracked = tmp_path / "example.txt"
    tracked.write_text("clean\n", encoding="utf-8")
    git("add", ".")
    git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
        "commit", "-qm", "fixture")
    assert validate_skills.validate_git_diff_check(tmp_path) == []

    tracked.write_text("dirty \n", encoding="utf-8")
    failures = validate_skills.validate_git_diff_check(tmp_path)
    assert "git diff --check failed for working tree:" in failures
    assert "git diff --check failed for staged diff:" not in failures

    git("add", "example.txt")
    tracked.write_text("clean\n", encoding="utf-8")
    failures = validate_skills.validate_git_diff_check(tmp_path)
    assert "git diff --check failed for staged diff:" in failures
    assert "git diff --check failed for working tree:" not in failures

    git("add", "example.txt")
    assert validate_skills.validate_git_diff_check(tmp_path) == []


def test_focused_pytest_default_targets_current_contract_suite(monkeypatch) -> None:
    calls: list[list[str]] = []

    def fake_run(command: list[str]):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(pytest_focused.subprocess, "run", fake_run)

    assert pytest_focused.main(None) == 0
    target = "tests/test_validate_skills.py"
    assert (Path(__file__).resolve().parents[1] / target).is_file()
    assert calls == [[
        sys.executable,
        "-m",
        "pytest",
        "-n",
        "0",
        target,
    ]]


def test_default_pytest_parallelism_is_capped_at_ten() -> None:
    root = Path(__file__).resolve().parents[1]
    config = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    addopts = config["tool"]["pytest"]["ini_options"]["addopts"]

    assert addopts[addopts.index("-n") + 1] == "auto"
    assert addopts[addopts.index("--maxprocesses") + 1] == "10"


def test_pytest_runtime_isolates_and_removes_disposable_state(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    identity = uuid.UUID("e4bf66bb-dd58-43b1-9413-bf434935edf5")
    config = SimpleNamespace(
        rootpath=tmp_path,
        option=SimpleNamespace(basetemp=None),
        _inicache={"cache_dir": ".pytest_cache"},
    )
    monkeypatch.setattr(pytest_runtime.uuid, "uuid4", lambda: identity)

    pytest_runtime.pytest_configure(config)

    session = tmp_path / ".tmp" / f"pytest-session-{identity}"
    assert session.is_dir()
    assert config.option.basetemp == str(session / "tmp")
    assert config._inicache["cache_dir"] == str(session / "cache")

    read_only = session / "tmp" / "nested" / "fixture.txt"
    read_only.parent.mkdir(parents=True)
    read_only.write_text("fixture\n", encoding="utf-8")
    read_only.chmod(stat.S_IREAD)

    pytest_runtime.remove_session(config)

    assert not session.exists()


def test_public_scan_includes_untracked_sources_and_ignores_private_data(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / ".gitignore").write_text("private/\n")
    (tmp_path / "old.md").write_text("old")
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    (tmp_path / "old.md").unlink()
    guide = tmp_path / "skills/extra/one/references/guide.md"
    guide.parent.mkdir(parents=True)
    guide.write_text("token: synthetic-fixture-value\n")
    private = guide.parent / "private/notes.md"
    private.parent.mkdir()
    private.write_text("token: excluded-fixture-value\n")
    failures = validate_skills.validate_public_mode(tmp_path, verbose=True)
    assert len(failures) == 1 and "guide.md:1" in failures[0]
    assert "synthetic-fixture-value" not in failures[0]
    output = capsys.readouterr().out
    assert "Git index: 2 files" in output
    assert "Working inventory: 2 files (1 untracked)" in output
    guide.write_text("Public guide.\n")
    assert validate_skills.validate_public_mode(tmp_path) == []


def test_public_references_require_publishable_files_and_directories(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / ".gitignore").write_text("private/\n")
    subprocess.run(["git", "add", ".gitignore"], cwd=tmp_path, check=True)
    private = tmp_path / "skills/astra/example/references/private"
    private.mkdir(parents=True)
    (private / "data.md").write_text("fixture")
    entry = private.parents[1] / "SKILL.md"
    entry.write_text("Read `references/private/data.md`.\n")
    (tmp_path / "README.md").write_text("[Data](skills/astra/example/references/private/)\n")
    failures = validate_skills.validate_public_mode(tmp_path)
    assert len(failures) == 2
    assert all("unpublished local content" in message for message in failures)
    (tmp_path / ".gitignore").write_text("")
    assert validate_skills.validate_public_mode(tmp_path) == []
