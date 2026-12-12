from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import install_skills, skill_pack_contract


def write_source_skill(root: Path, name: str, marker: str) -> None:
    skill = root / "skills/astra" / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(marker, encoding="utf-8")


def write_template(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "GLOBAL_AGENTS_TEMPLATE_SKILL_PACK.md").write_text(
        "# Global Codex Instructions\n\n"
        "## Skill pack bootstrap\n\n"
        "Managed bootstrap guidance.\n",
        encoding="utf-8",
    )


@pytest.mark.parametrize("modified", [None, "alpha", "retired"])
def test_custom_manifest_migrates_ownership_to_astra_without_losing_edits(
    tmp_path: Path, modified: str | None,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "installed"
    write_source_skill(root, "alpha", "Astra")
    hashes = {}
    for name in ("alpha", "retired", "personal"):
        folder = installed / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text("old", encoding="utf-8")
        if name != "personal":
            hashes[name] = install_skills.skill_tree_hash(folder)
    manifest = installed / skill_pack_contract.MANIFEST_NAME
    manifest.write_text(json.dumps({
        "format": 1, "source": "skills/custom", "skills": sorted(hashes), "hashes": hashes,
    }), encoding="utf-8")
    before = manifest.read_bytes()
    if modified:
        (installed / modified / "SKILL.md").write_text("local edit", encoding="utf-8")
        with pytest.raises(ValueError, match="modified managed skill"):
            install_skills.install(root, installed, None)
        assert manifest.read_bytes() == before
        assert (installed / modified / "SKILL.md").read_text() == "local edit"
        assert (installed / "retired").is_dir()
        return
    preview = install_skills.install(root, installed, None, dry_run=True)
    assert preview["updated"] == ["alpha"]
    assert preview["retired"] == ["retired"]
    assert manifest.read_bytes() == before
    install_skills.install(root, installed, None)
    assert json.loads(manifest.read_text())["source"] == "skills/astra"
    assert (installed / "alpha/SKILL.md").read_text() == "Astra"
    assert not (installed / "retired").exists()
    assert (installed / "personal/SKILL.md").read_text() == "old"


def test_install_rejects_an_empty_source_pack_before_retiring_managed_skills(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, None)
    before = tree_snapshot(installed)

    (root / "skills/astra/alpha/SKILL.md").unlink()
    (root / "skills/astra/alpha").rmdir()

    with pytest.raises(ValueError, match="contains no installable skills"):
        install_skills.install(root, installed, None)

    assert tree_snapshot(installed) == before
    assert transaction_dirs(installed) == []


def test_install_rejects_a_source_skill_folder_without_skill_entry(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    (root / "skills/astra/alpha").mkdir(parents=True)
    write_template(root)

    with pytest.raises(ValueError, match="missing SKILL.md"):
        install_skills.install(root, installed, None, dry_run=True)

    assert not installed.exists()


def test_install_rejects_redirected_source_and_manifest_inputs(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    external_source = tmp_path / "external-astra"
    (external_source / "alpha").mkdir(parents=True)
    (external_source / "alpha/SKILL.md").write_text("v1", encoding="utf-8")
    (root / "skills").mkdir(parents=True)
    try:
        (root / "skills/astra").symlink_to(external_source, target_is_directory=True)
    except OSError as error:
        pytest.skip(f"symlink creation unavailable: {error}")
    write_template(root)

    with pytest.raises(ValueError, match="managed skill source link/reparse point"):
        install_skills.install(root, installed, None, dry_run=True)

    (root / "skills/astra").unlink()
    write_source_skill(root, "alpha", "v1")
    installed.mkdir()
    external_manifest = tmp_path / "external-manifest.json"
    external_manifest.write_text(
        json.dumps(
            {
                "format": 1,
                "source": "skills/astra",
                "skills": [],
                "hashes": {},
            }
        ),
        encoding="utf-8",
    )
    (installed / skill_pack_contract.MANIFEST_NAME).symlink_to(external_manifest)

    with pytest.raises(ValueError, match="installed manifest link/reparse point"):
        install_skills.install(root, installed, None, dry_run=True)


def test_install_rejects_a_redirected_global_template(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    target = tmp_path / "AGENTS.md"
    write_source_skill(root, "alpha", "v1")
    root.mkdir(parents=True, exist_ok=True)
    external = tmp_path / "template.md"
    external.write_text(
        "# Global Codex Instructions\n\n## Skill Pack Bootstrap\n\nManaged.\n",
        encoding="utf-8",
    )
    try:
        (root / install_skills.GLOBAL_TEMPLATE_NAME).symlink_to(external)
    except OSError as error:
        pytest.skip(f"symlink creation unavailable: {error}")

    with pytest.raises(ValueError, match="global AGENTS template link/reparse point"):
        install_skills.install(root, installed, target, dry_run=True)

    assert not target.exists()


def test_dry_run_returns_stable_structured_cohort_and_identities(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)

    first = install_skills.install(root, installed, None, dry_run=True)

    assert first["schema_version"] == 1
    assert first["dry_run"] is True
    assert first["new"] == ["alpha"]
    assert first["updated"] == []
    assert first["retired"] == []
    assert first["unchanged"] == []
    assert first["identity_algorithm"] == "skill-tree-v1"
    assert first["planned_identities"]["alpha"]
    assert first["resulting_identities"] == {"alpha": None}
    assert not installed.parent.exists()

    installed_result = install_skills.install(root, installed, None)
    current = install_skills.install(root, installed, None, dry_run=True)

    assert installed_result["dry_run"] is False
    assert (
        installed_result["planned_identities"]
        == installed_result["resulting_identities"]
    )
    assert current["new"] == []
    assert current["unchanged"] == ["alpha"]
    assert current["planned_identities"] == current["resulting_identities"]


def test_recovery_json_cli_emits_machine_readable_evidence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    installed = tmp_path / "skills"
    transaction = tmp_path / install_skills.ACTIVE_TRANSACTION_NAME
    transaction.mkdir()
    install_skills.write_transaction_state(
        transaction,
        preparing_state(installed, None, []),
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "install_skills",
            "--recover-transaction",
            str(transaction),
            "--skills-dir",
            str(installed),
            "--skip-global-agents",
            "--json",
        ],
    )

    assert install_skills.main() == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload == {
        "operation": "recovery",
        "schema_version": install_skills.INSTALL_EVIDENCE_SCHEMA_VERSION,
        "skills_dir": str(installed),
        "status": "cleared-preparation",
    }


def test_json_cli_preserves_human_output_default(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    monkeypatch.setattr(install_skills, "repo_root", lambda: root)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "install_skills",
            "--dry-run",
            "--json",
            "--skip-global-agents",
            "--skills-dir",
            str(installed),
        ],
    )

    assert install_skills.main() == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["schema_version"] == 1
    assert payload["new"] == ["alpha"]
    assert payload["dry_run"] is True
    assert payload["global_bootstrap"] == "skipped"
    assert not installed.exists()

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "install_skills",
            "--dry-run",
            "--skip-global-agents",
            "--skills-dir",
            str(installed),
        ],
    )
    assert install_skills.main() == 0
    human = capsys.readouterr().out
    assert human.startswith("Managed skills: 1 in ")
    assert "New skills: alpha" in human
    assert "Global bootstrap: skipped" in human
    assert not installed.exists()


def tree_snapshot(root: Path) -> dict[str, bytes]:
    if not root.exists():
        return {}
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def transaction_dirs(skills_dir: Path) -> list[Path]:
    return sorted(skills_dir.parent.glob(".programming-agent-skills-transaction-*"))


def test_install_lock_excludes_a_recovery_process(tmp_path: Path) -> None:
    transaction = tmp_path / install_skills.ACTIVE_TRANSACTION_NAME
    transaction.mkdir()
    install_skills.write_transaction_state(
        transaction,
        preparing_state(tmp_path / "skills", tmp_path / "AGENTS.md", []),
    )

    with install_skills.install_lock(tmp_path):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "scripts.install_skills",
                "--recover-transaction",
                str(transaction),
                "--skills-dir",
                str(tmp_path / "skills"),
                "--global-agents",
                str(tmp_path / "AGENTS.md"),
            ],
            cwd=Path(__file__).resolve().parents[1],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    assert result.returncode == 1
    assert "another install or recovery process owns" in result.stderr.lower()
    assert transaction.is_dir()


def test_incomplete_transaction_blocks_another_root_sharing_global_bootstrap(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root_a = tmp_path / "repo-a"
    root_b = tmp_path / "repo-b"
    skills_a = tmp_path / "first/.agents/skills"
    skills_b = tmp_path / "second/.agents/skills"
    global_agents = tmp_path / "shared/.codex/AGENTS.md"
    write_source_skill(root_a, "alpha", "v1")
    write_source_skill(root_b, "beta", "v1")
    write_template(root_a)
    write_template(root_b)
    install_skills.install(root_a, skills_a, global_agents)
    before_agents = global_agents.read_bytes()

    (root_a / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    (root_a / "GLOBAL_AGENTS_TEMPLATE_SKILL_PACK.md").write_text(
        "# Global Codex Instructions\n\n"
        "## Skill Pack Bootstrap\n\n"
        "- **Route:** Updated route.\n",
        encoding="utf-8",
    )
    original_write_global = install_skills.write_global_agents
    original_restore = install_skills.restore_file

    def fail_after_global_write(target: Path, updated: str) -> None:
        original_write_global(target, updated)
        raise OSError("injected global commit failure")

    def fail_global_restore(path: Path, snapshot: Path | None) -> None:
        if path.resolve() == global_agents.resolve():
            raise OSError("injected global rollback failure")
        original_restore(path, snapshot)

    monkeypatch.setattr(
        install_skills,
        "write_global_agents",
        fail_after_global_write,
    )
    monkeypatch.setattr(install_skills, "restore_file", fail_global_restore)

    with pytest.raises(RuntimeError, match="recovery snapshot preserved at"):
        install_skills.install(root_a, skills_a, global_agents)

    transactions = transaction_dirs(skills_a)
    assert len(transactions) == 1
    monkeypatch.setattr(
        install_skills,
        "write_global_agents",
        original_write_global,
    )
    monkeypatch.setattr(install_skills, "restore_file", original_restore)

    global_agents.write_text("user edit after crash\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="Live install targets changed"):
        install_skills.recover_transaction(
            transactions[0],
            skills_a,
            global_agents,
        )
    assert global_agents.read_text(encoding="utf-8") == "user edit after crash\n"
    global_agents.write_bytes(before_agents)

    claim_paths = [
        install_skills.operation_claim_path(parent)
        for parent in install_skills.operation_lock_parents(skills_a, global_agents)
    ]
    assert len(claim_paths) == 2
    mixed_claim = claim_paths[0]
    original_claim = mixed_claim.read_bytes()
    claim_payload = json.loads(original_claim)
    assert claim_payload["mutation_started"] is True
    with pytest.raises(RuntimeError, match="Unfinished skill-pack transaction"):
        install_skills.install(root_b, skills_b, global_agents)

    claim_payload["mutation_started"] = False
    install_skills.write_operation_claim(mixed_claim, claim_payload)
    result = install_skills.recover_transaction(
        transactions[0],
        skills_a,
        global_agents,
    )
    assert result["status"] == "restored"
    assert global_agents.read_bytes() == before_agents

    installed_b = install_skills.install(root_b, skills_b, global_agents)
    assert installed_b["new"] == ["beta"]


def test_orphan_operation_claim_blocks_install_and_is_preserved(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    missing_transaction = tmp_path / install_skills.ACTIVE_TRANSACTION_NAME
    state = preparing_state(installed, None, [])
    claim_path = install_skills.operation_claim_path(tmp_path)
    install_skills.write_operation_claim(
        claim_path,
        {
            "format": 1,
            "transaction": str(missing_transaction),
            "plan_sha256": install_skills.transaction_plan_hash(state),
            "mutation_started": True,
        },
    )

    with pytest.raises(RuntimeError, match="Orphaned skill-pack operation claim"):
        install_skills.install(root, installed, None)

    assert claim_path.is_file()
    assert not installed.exists()


def test_install_preserves_preexisting_temporary_siblings(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, None)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")

    tree_collision = installed / ".alpha.installing"
    tree_collision.mkdir()
    (tree_collision / "sentinel.txt").write_text("keep", encoding="utf-8")
    with pytest.raises(RuntimeError, match="managed-skill temporary path"):
        install_skills.install(root, installed, None)
    assert (tree_collision / "sentinel.txt").read_text(encoding="utf-8") == "keep"
    (tree_collision / "sentinel.txt").unlink()
    tree_collision.rmdir()

    manifest_collision = installed / f".{skill_pack_contract.MANIFEST_NAME}.installing"
    manifest_collision.write_text("keep", encoding="utf-8")
    with pytest.raises(RuntimeError, match="manifest temporary path"):
        install_skills.install(root, installed, None)
    assert manifest_collision.read_text(encoding="utf-8") == "keep"


def test_unchanged_install_returns_without_a_transaction(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, global_agents)
    before = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    def fail_if_transaction_starts(*args, **kwargs):
        raise AssertionError("unchanged install started a transaction")

    monkeypatch.setattr(install_skills, "claim_transaction", fail_if_transaction_starts)
    result = install_skills.install(root, installed, global_agents)

    assert result["unchanged"] == ["alpha"]
    assert tree_snapshot(installed) == before
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_global_bootstrap_replace_failure_restores_target_and_cleans_temp(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, global_agents)
    before = global_agents.read_bytes()
    (root / "GLOBAL_AGENTS_TEMPLATE_SKILL_PACK.md").write_text(
        "# Global Codex Instructions\n\n"
        "## Skill Pack Bootstrap\n\n"
        "- **Route:** Changed route.\n",
        encoding="utf-8",
    )
    original_replace = Path.replace

    def fail_global_replace(path: Path, target: Path):
        if (
            path == install_skills.global_agents_temporary_path(global_agents)
            and target == global_agents
        ):
            raise OSError("injected atomic global replace failure")
        return original_replace(path, target)

    monkeypatch.setattr(Path, "replace", fail_global_replace)

    with pytest.raises(OSError, match="atomic global replace failure"):
        install_skills.install(root, installed, global_agents)

    assert global_agents.read_bytes() == before
    assert not install_skills.global_agents_temporary_path(global_agents).exists()
    assert transaction_dirs(installed) == []


@pytest.mark.parametrize("pending_state_kind", ["valid-committed", "truncated"])
def test_committed_cleanup_failure_recovers_without_rolling_back(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    pending_state_kind: str,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, None)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    original_clear = install_skills.clear_operation_claims
    monkeypatch.setattr(
        install_skills,
        "clear_operation_claims",
        lambda parents, transaction: ["injected claim cleanup failure"],
    )

    with pytest.raises(RuntimeError, match="claim cleanup is incomplete"):
        install_skills.install(root, installed, None)

    transaction = transaction_dirs(installed)[0]
    state = json.loads(
        (transaction / "transaction-state.json").read_text(encoding="utf-8")
    )
    assert state["status"] == "committed"
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "v2"

    pending_state = transaction / ".transaction-state.json.installing"
    pending_state.write_text(
        json.dumps(state, indent=2, sort_keys=True) + "\n"
        if pending_state_kind == "valid-committed" else "{",
        encoding="utf-8",
    )

    monkeypatch.setattr(install_skills, "clear_operation_claims", original_clear)
    result = install_skills.recover_transaction(transaction, installed, None)

    assert result["status"] == "cleared-commit"
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "v2"
    assert transaction_dirs(installed) == []


@pytest.mark.parametrize("pending_status", ["rolled-back", "recovery-incomplete"])
def test_prepared_state_reconciles_recovery_outcomes(
    tmp_path: Path,
    pending_status: str,
) -> None:
    transaction = tmp_path / install_skills.ACTIVE_TRANSACTION_NAME
    transaction.mkdir()
    current = preparing_state(tmp_path / "skills", None, ["alpha"])
    current["status"] = "prepared"
    install_skills.write_transaction_state(transaction, current)
    pending = dict(current)
    pending["status"] = pending_status
    (transaction / ".transaction-state.json.installing").write_text(
        json.dumps(pending, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    install_skills.reconcile_transaction_state_temporary(transaction)

    reconciled = json.loads(
        (transaction / "transaction-state.json").read_text(encoding="utf-8")
    )
    assert reconciled["status"] == pending_status
    assert not (transaction / ".transaction-state.json.installing").exists()


@pytest.mark.parametrize(
    ("state_name", "content_kind"),
    [
        pytest.param("transaction-state.json", "valid", id="valid-state"),
        pytest.param(".transaction-state.json.installing", "valid", id="valid-temporary"),
        pytest.param(None, "empty", id="empty-directory"),
        pytest.param("transaction-state.json", "truncated", id="truncated-state"),
        pytest.param(".transaction-state.json.installing", "truncated", id="truncated-temporary"),
    ],
)
def test_orphan_preparing_residue_is_cleared_before_install(
    tmp_path: Path, state_name: str | None, content_kind: str,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    preparing = tmp_path / install_skills.PREPARING_TRANSACTION_NAME
    preparing.mkdir()
    if state_name is not None:
        state = preparing_state(installed, None, ["alpha"])
        if content_kind == "valid" and state_name == "transaction-state.json":
            install_skills.write_transaction_state(preparing, state)
        else:
            (preparing / state_name).write_text(
                json.dumps(state, indent=2, sort_keys=True) + "\n"
                if content_kind == "valid" else "{",
                encoding="utf-8",
            )

    result = install_skills.install(root, installed, None)

    assert result["new"] == ["alpha"]
    assert not preparing.exists()


def test_post_crash_temporary_sibling_drift_is_preserved(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, None)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    original_manifest = install_skills.write_manifest
    original_restore = install_skills.restore_tree

    def fail_after_manifest(path: Path, payload: dict[str, object]) -> None:
        original_manifest(path, payload)
        raise OSError("injected apply failure")

    def fail_restore(source: Path, destination: Path) -> None:
        raise OSError("injected rollback failure")

    monkeypatch.setattr(install_skills, "write_manifest", fail_after_manifest)
    monkeypatch.setattr(install_skills, "restore_tree", fail_restore)
    with pytest.raises(RuntimeError, match="recovery snapshot preserved"):
        install_skills.install(root, installed, None)
    transaction = transaction_dirs(installed)[0]
    monkeypatch.setattr(install_skills, "write_manifest", original_manifest)
    monkeypatch.setattr(install_skills, "restore_tree", original_restore)

    sibling = installed / ".alpha.installing"
    sibling.mkdir()
    (sibling / "sentinel.txt").write_text("user", encoding="utf-8")
    with pytest.raises(RuntimeError, match="Live install targets changed"):
        install_skills.recover_transaction(transaction, installed, None)

    assert (sibling / "sentinel.txt").read_text(encoding="utf-8") == "user"
    assert transaction.is_dir()

    (sibling / "sentinel.txt").unlink()
    sibling.rmdir()
    manifest_sibling = installed / f".{skill_pack_contract.MANIFEST_NAME}.installing"
    manifest_sibling.write_text("user", encoding="utf-8")
    with pytest.raises(RuntimeError, match="Live install targets changed"):
        install_skills.recover_transaction(transaction, installed, None)

    assert manifest_sibling.read_text(encoding="utf-8") == "user"
    assert transaction.is_dir()


def test_post_crash_applied_displacement_drift_is_preserved(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, None)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    original_manifest = install_skills.write_manifest
    original_restore = install_skills.restore_tree

    def fail_after_manifest(path: Path, payload: dict[str, object]) -> None:
        original_manifest(path, payload)
        raise OSError("injected apply failure")

    def fail_restore(source: Path, destination: Path) -> None:
        raise OSError("injected rollback failure")

    monkeypatch.setattr(install_skills, "write_manifest", fail_after_manifest)
    monkeypatch.setattr(install_skills, "restore_tree", fail_restore)
    with pytest.raises(RuntimeError, match="recovery snapshot preserved"):
        install_skills.install(root, installed, None)
    transaction = transaction_dirs(installed)[0]
    displaced = transaction / "displaced-skills/alpha"
    (displaced / "sentinel.txt").write_text("user", encoding="utf-8")
    monkeypatch.setattr(install_skills, "write_manifest", original_manifest)
    monkeypatch.setattr(install_skills, "restore_tree", original_restore)

    with pytest.raises(RuntimeError, match="applied displaced tree is outside the plan"):
        install_skills.recover_transaction(transaction, installed, None)

    assert (displaced / "sentinel.txt").read_text(encoding="utf-8") == "user"
    assert transaction.is_dir()


def test_edit_between_identity_check_and_rollback_is_quarantined_and_preserved(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, None)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    original_manifest = install_skills.write_manifest
    original_rollback = install_skills.rollback_install

    def fail_after_manifest(path: Path, payload: dict[str, object]) -> None:
        original_manifest(path, payload)
        raise OSError("injected apply failure")

    def edit_then_rollback(**kwargs):
        (installed / "alpha/SKILL.md").write_text("user edit", encoding="utf-8")
        return original_rollback(**kwargs)

    monkeypatch.setattr(install_skills, "write_manifest", fail_after_manifest)
    monkeypatch.setattr(install_skills, "rollback_install", edit_then_rollback)

    with pytest.raises(RuntimeError, match="rollback is incomplete"):
        install_skills.install(root, installed, None)

    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "user edit"
    assert len(transaction_dirs(installed)) == 1


@pytest.mark.parametrize("target_kind", ["skills", "global"])
def test_install_rejects_top_level_symlink_targets(
    tmp_path: Path, target_kind: str
) -> None:
    root = tmp_path / "repo"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    real_skills = tmp_path / "real-skills"
    real_skills.mkdir()
    real_global = tmp_path / "real-AGENTS.md"
    real_global.write_text("personal\n", encoding="utf-8")
    skills = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    try:
        if target_kind == "skills":
            skills.symlink_to(real_skills, target_is_directory=True)
            global_agents = None
        else:
            skills = real_skills
            global_agents.symlink_to(real_global)
    except OSError as error:
        pytest.skip(f"symlink creation unavailable: {error}")

    with pytest.raises(ValueError, match="link/reparse point"):
        install_skills.install(root, skills, global_agents)

    assert real_global.read_text(encoding="utf-8") == "personal\n"


def test_install_locks_a_shared_global_target_across_different_skill_roots(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    first_skills = tmp_path / "first/.agents/skills"
    second_skills = tmp_path / "second/.agents/skills"
    global_agents = tmp_path / "shared/.codex/AGENTS.md"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    global_agents.parent.mkdir(parents=True)
    global_agents.write_text("Personal rule.\n", encoding="utf-8")
    before_agents = global_agents.read_bytes()
    script = (
        "import sys\n"
        "from pathlib import Path\n"
        "from scripts.install_skills import install\n"
        "install(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))\n"
    )

    lock_parents = install_skills.operation_lock_parents(first_skills, global_agents)
    with install_skills.install_locks(lock_parents):
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                script,
                str(root),
                str(second_skills),
                str(global_agents),
            ],
            cwd=Path(__file__).resolve().parents[1],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    assert result.returncode != 0
    assert "another install or recovery process owns" in result.stderr.lower()
    assert not second_skills.exists()
    assert global_agents.read_bytes() == before_agents


def test_install_updates_managed_skills_and_preserves_unrelated(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    global_agents = tmp_path / ".codex/AGENTS.md"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    (installed / "finance-brain").mkdir(parents=True)
    (installed / "finance-brain/SKILL.md").write_text("personal", encoding="utf-8")
    global_agents.parent.mkdir(parents=True)
    global_agents.write_text("# Global Codex Instructions\n\nPersonal rule.\n", encoding="utf-8")

    first = install_skills.install(root, installed, global_agents)

    assert first["skills"] == ["alpha"]
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "v1"
    assert (installed / "finance-brain/SKILL.md").read_text(encoding="utf-8") == "personal"
    assert install_skills.BOOTSTRAP_HEADING in global_agents.read_text(encoding="utf-8")

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    write_source_skill(root, "beta", "new")
    second = install_skills.install(root, installed, global_agents)

    assert second["skills"] == ["alpha", "beta"]
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "v2"
    assert (installed / "finance-brain").is_dir()
    manifest = json.loads(
        (installed / skill_pack_contract.MANIFEST_NAME).read_text(encoding="utf-8")
    )
    assert manifest["skills"] == ["alpha", "beta"]


def test_current_bootstrap_preserves_personal_mixed_line_endings(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    global_agents = tmp_path / ".codex/AGENTS.md"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, None)
    global_agents.parent.mkdir(parents=True)
    original = (
        b"# Global Codex Instructions\r\n\r\n"
        b"Personal rule.\n\n"
        b"## Skill pack bootstrap\r\n\r\n"
        b"Managed bootstrap guidance.\r\n"
    )
    global_agents.write_bytes(original)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")

    result = install_skills.install(root, installed, global_agents)

    assert result["updated"] == ["alpha"]
    assert result["global_bootstrap"] == "present"
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "v2"
    assert global_agents.read_bytes() == original


def test_install_ignores_extra_packages(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    write_source_skill(root, "alpha", "active")
    for name in ("alpha", "optional"):
        extra = root / "skills/extra" / name
        extra.mkdir(parents=True)
        (extra / "SKILL.md").write_text("extra", encoding="utf-8")
    write_template(root)

    result = install_skills.install(root, installed, None)

    assert result["skills"] == ["alpha"]
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "active"
    assert not (installed / "optional").exists()
    manifest = json.loads(
        (installed / skill_pack_contract.MANIFEST_NAME).read_text(encoding="utf-8")
    )
    assert manifest["source"] == "skills/astra"
    assert manifest["skills"] == ["alpha"]


def test_install_excludes_and_ignores_python_cache_artifacts(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    source_scripts = root / "skills/astra/alpha/scripts"
    (source_scripts / "__pycache__").mkdir(parents=True)
    (source_scripts / "__pycache__/helper.cpython-312.pyc").write_bytes(b"cached")
    (source_scripts / "helper.pyc").write_bytes(b"loose-cache")

    result = install_skills.install(root, installed, None)

    assert result["new"] == ["alpha"]
    assert not (installed / "alpha/scripts/__pycache__").exists()
    assert not (installed / "alpha/scripts/helper.pyc").exists()

    runtime_cache = installed / "alpha/scripts/__pycache__"
    runtime_cache.mkdir(parents=True)
    (runtime_cache / "runtime.cpython-312.pyc").write_bytes(b"runtime-cache")

    preview = install_skills.install(root, installed, None, dry_run=True)

    assert preview["unchanged"] == ["alpha"]
    assert preview["updated"] == []


def test_install_migrates_a_legacy_cache_inclusive_manifest(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    source_cache = root / "skills/astra/alpha/scripts/__pycache__"
    source_cache.mkdir(parents=True)
    (source_cache / "helper.cpython-312.pyc").write_bytes(b"legacy-cache")
    installed.mkdir(parents=True)
    shutil.copytree(root / "skills/astra/alpha", installed / "alpha")
    install_skills.write_manifest(
        installed / skill_pack_contract.MANIFEST_NAME,
        {
            "format": skill_pack_contract.MANIFEST_FORMAT,
            "source": skill_pack_contract.MANIFEST_SOURCE,
            "skills": ["alpha"],
            "hashes": {"alpha": skill_pack_contract.tree_hash(installed / "alpha")},
        },
    )

    preview = install_skills.install(root, installed, None, dry_run=True)
    result = install_skills.install(root, installed, None)

    assert preview["updated"] == ["alpha"]
    assert result["updated"] == ["alpha"]
    assert not (installed / "alpha/scripts/__pycache__").exists()
    assert install_skills.install(root, installed, None, dry_run=True)["unchanged"] == [
        "alpha"
    ]


def test_install_refuses_a_conflicting_unmanaged_same_name_skill(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    global_agents = tmp_path / ".codex/AGENTS.md"
    write_source_skill(root, "alpha", "pack version")
    write_template(root)
    (installed / "alpha").mkdir(parents=True)
    (installed / "alpha/SKILL.md").write_text("personal", encoding="utf-8")
    global_agents.parent.mkdir(parents=True)
    global_agents.write_text("Personal rule.\n", encoding="utf-8")
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    with pytest.raises(ValueError, match="unmanaged skill path"):
        install_skills.install(root, installed, global_agents)

    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert not (installed / skill_pack_contract.MANIFEST_NAME).exists()
    assert transaction_dirs(installed) == []


def test_install_refuses_to_claim_an_identical_unmanaged_same_name_skill(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    write_source_skill(root, "alpha", "same bytes")
    write_template(root)
    (installed / "alpha").mkdir(parents=True)
    (installed / "alpha/SKILL.md").write_text("same bytes", encoding="utf-8")
    before_skills = tree_snapshot(installed)

    with pytest.raises(ValueError, match="unmanaged skill path"):
        install_skills.install(root, installed, None)

    assert tree_snapshot(installed) == before_skills
    assert not (installed / skill_pack_contract.MANIFEST_NAME).exists()
    assert transaction_dirs(installed) == []


def test_install_rejects_manifest_path_traversal_without_touching_siblings(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / ".agents/skills"
    victim = installed.parent / "victim"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    installed.mkdir(parents=True)
    victim.mkdir()
    (victim / "sentinel.txt").write_text("keep", encoding="utf-8")
    (installed / skill_pack_contract.MANIFEST_NAME).write_text(
        json.dumps(
            {
                "format": 1,
                "source": "skills/astra",
                "skills": ["../victim"],
                "hashes": {"../victim": skill_pack_contract.tree_hash(victim)},
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="unsafe skill name"):
        install_skills.install(root, installed, None)

    assert (victim / "sentinel.txt").read_text(encoding="utf-8") == "keep"
    assert transaction_dirs(installed) == []


def test_install_rejects_global_target_inside_the_skills_tree(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    manifest_target = installed / skill_pack_contract.MANIFEST_NAME

    with pytest.raises(ValueError, match="target topology"):
        install_skills.install(root, installed, manifest_target)

    assert not installed.exists()


def test_install_rejects_skills_tree_inside_the_global_target_path(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    global_agents = tmp_path / "intended-AGENTS.md"
    installed = global_agents / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)

    with pytest.raises(ValueError, match="target topology"):
        install_skills.install(root, installed, global_agents)

    assert not global_agents.exists()


@pytest.mark.parametrize(
    "reserved_name",
    [
        install_skills.INSTALL_LOCK_NAME,
        install_skills.OPERATION_CLAIM_NAME,
        install_skills.ACTIVE_TRANSACTION_NAME,
    ],
)
def test_install_rejects_global_target_on_reserved_coordination_path(
    tmp_path: Path,
    reserved_name: str,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "shared" / reserved_name
    write_source_skill(root, "alpha", "v1")
    write_template(root)

    with pytest.raises(ValueError, match="target topology"):
        install_skills.install(root, installed, global_agents)

    assert not global_agents.exists()
    assert not installed.exists()


def test_recovery_rejects_a_forged_prefix_transaction_directory(
    tmp_path: Path,
) -> None:
    skills_dir = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    transaction = tmp_path / ".programming-agent-skills-transaction-forged"
    transaction.mkdir()
    install_skills.write_transaction_state(
        transaction,
        preparing_state(skills_dir, global_agents, []),
    )

    with pytest.raises(ValueError, match="Not a skill-pack transaction snapshot"):
        install_skills.recover_transaction(
            transaction,
            skills_dir,
            global_agents,
        )

    assert transaction.is_dir()


def test_install_refuses_to_overwrite_a_modified_managed_skill(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, global_agents)

    (installed / "alpha/SKILL.md").write_text("personal change", encoding="utf-8")
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    with pytest.raises(ValueError, match="overwrite modified managed skill"):
        install_skills.install(root, installed, global_agents)

    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_install_refuses_a_symlinked_managed_file_even_with_identical_bytes(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, None)
    external = tmp_path / "external-skill.md"
    external.write_text("v1", encoding="utf-8")
    installed_file = installed / "alpha/SKILL.md"
    installed_file.unlink()
    try:
        installed_file.symlink_to(external)
    except OSError as error:
        pytest.skip(f"symlink creation unavailable: {error}")

    with pytest.raises(ValueError, match="Unsafe special tree entry"):
        install_skills.install(root, installed, None)

    assert installed_file.is_symlink()
    assert external.read_text(encoding="utf-8") == "v1"


def test_tree_hash_rejects_windows_reparse_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tree = tmp_path / "tree"
    tree.mkdir()
    target = tree / "SKILL.md"
    target.write_text("same bytes", encoding="utf-8")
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
        if Path(path) == target:
            return ReparseMetadata(metadata)
        return metadata

    monkeypatch.setattr(skill_pack_contract.os, "lstat", fake_lstat)

    with pytest.raises(ValueError, match="link/reparse point"):
        skill_pack_contract.tree_hash(tree)


def test_install_rejects_windows_reparse_target_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    skills = tmp_path / "skills"
    skills.mkdir()
    write_source_skill(root, "alpha", "v1")
    write_template(root)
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
        if Path(path) == skills:
            return ReparseMetadata(metadata)
        return metadata

    monkeypatch.setattr(skill_pack_contract.os, "lstat", fake_lstat)

    with pytest.raises(ValueError, match="managed skills target link/reparse point"):
        install_skills.install(root, skills, None)


@pytest.mark.parametrize("entry_kind", ["lock", "claim"])
def test_install_rejects_windows_reparse_coordination_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    entry_kind: str,
) -> None:
    root = tmp_path / "repo"
    skills = tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    entry = tmp_path / (
        install_skills.INSTALL_LOCK_NAME
        if entry_kind == "lock"
        else install_skills.OPERATION_CLAIM_NAME
    )
    entry.write_text("sentinel", encoding="utf-8")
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
        if Path(path) == entry:
            return ReparseMetadata(metadata)
        return metadata

    monkeypatch.setattr(skill_pack_contract.os, "lstat", fake_lstat)

    with pytest.raises(ValueError, match="link/reparse point"):
        install_skills.install(root, skills, None)
    assert entry.read_text(encoding="utf-8") == "sentinel"


def test_tree_hash_preserves_format_one_file_order(tmp_path: Path) -> None:
    tree = tmp_path / "tree"
    (tree / "agents").mkdir(parents=True)
    (tree / "agents/openai.yaml").write_text("agent", encoding="utf-8")
    (tree / "SKILL.md").write_text("skill", encoding="utf-8")
    legacy = install_skills.hashlib.sha256()
    for path in sorted(item for item in tree.rglob("*") if item.is_file()):
        legacy.update(path.relative_to(tree).as_posix().encode("utf-8"))
        legacy.update(b"\0")
        legacy.update(path.read_bytes())
        legacy.update(b"\0")

    assert skill_pack_contract.tree_hash(tree) == legacy.hexdigest()


def test_install_refuses_to_retire_a_modified_managed_skill(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_source_skill(root, "retired", "pack version")
    write_source_skill(root, "anchor", "keep")
    write_template(root)
    install_skills.install(root, installed, None)

    (root / "skills/astra/retired/SKILL.md").unlink()
    (root / "skills/astra/retired").rmdir()
    (installed / "retired/SKILL.md").write_text("personal change", encoding="utf-8")

    with pytest.raises(ValueError, match="modified managed skill"):
        install_skills.install(root, installed, None)

    assert (installed / "retired/SKILL.md").read_text(encoding="utf-8") == "personal change"
    assert transaction_dirs(installed) == []


def test_install_updates_only_existing_bootstrap_section(tmp_path: Path) -> None:
    target = tmp_path / "AGENTS.md"
    template = tmp_path / install_skills.GLOBAL_TEMPLATE_NAME
    template.write_text(
        "# Global Codex Instructions\n\n## Skill pack bootstrap\n\nManaged.\n",
        encoding="utf-8",
    )
    target.write_text(
        "# Global Codex Instructions\n\nPersonal before.\n\n"
        "## Skill Pack Bootstrap\n\nOld route.\n\n"
        "## Personal After\n\nKeep me.\n",
        encoding="utf-8",
    )

    assert install_bootstrap(template.parent, target) == "updated"
    assert target.read_text(encoding="utf-8") == (
        "# Global Codex Instructions\n\nPersonal before.\n\n"
        "## Skill pack bootstrap\n\nManaged.\n\n"
        "## Personal After\n\nKeep me.\n"
    )
    assert install_bootstrap(template.parent, target) == "present"


def test_install_seeds_the_full_global_template_once(tmp_path: Path) -> None:
    template = tmp_path / "GLOBAL_AGENTS_TEMPLATE_SKILL_PACK.md"
    target = tmp_path / ".codex/AGENTS.md"
    template.write_text(
        "# Global Codex Instructions\n\n"
        "## Delegation\n\n"
        "Delegate only on an explicit trigger.\n\n"
        "## Skill Pack Bootstrap\n\n"
        "Managed route.\n",
        encoding="utf-8",
    )

    assert install_bootstrap(template.parent, target) == "created"
    assert target.read_text(encoding="utf-8") == template.read_text(encoding="utf-8")

    target.write_text(
        target.read_text(encoding="utf-8").replace(
            "Delegate only on an explicit trigger.",
            "Personal delegation policy.",
        ),
        encoding="utf-8",
    )
    assert install_bootstrap(template.parent, target) == "present"
    assert "Personal delegation policy." in target.read_text(encoding="utf-8")


def test_bootstrap_section_uses_one_real_level_two_heading(tmp_path: Path) -> None:
    template = tmp_path / "template.md"
    template.write_text(
        "# Global Codex Instructions\n\n"
        "Mention `## Skill Pack Bootstrap` without opening it.\n\n"
        "## Skill Pack Bootstrap\n\nManaged.\n\n"
        "## Personal Reference\n\nUnmanaged.\n",
        encoding="utf-8",
    )

    target = tmp_path / "AGENTS.md"
    target.write_text("## Skill pack bootstrap\n\nOld.\n", encoding="utf-8")
    assert install_skills.render_global_bootstrap(template, target) == (
        "updated", "## Skill Pack Bootstrap\n\nManaged.\n"
    )

    template.write_text(
        "# Global Codex Instructions\n\n"
        "## Skill Pack Bootstrap\n\nFirst.\n\n"
        "## Skill Pack Bootstrap\n\nSecond.\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="exactly one"):
        install_skills.render_global_bootstrap(template, target)


def test_install_ignores_bootstrap_heading_inside_fenced_example(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    target = tmp_path / "AGENTS.md"
    write_template(root)
    target.write_text(
        "# Global Codex Instructions\n\n"
        "```markdown\n## Skill Pack Bootstrap\nExample only.\n```\n\n"
        "## Skill Pack Bootstrap\n\nOld route.\n\n"
        "## Personal After\n\nKeep me.\n",
        encoding="utf-8",
    )

    status = install_bootstrap(root, target)

    text = target.read_text(encoding="utf-8")
    assert status == "updated"
    assert "```markdown\n## Skill Pack Bootstrap\nExample only.\n```" in text
    assert "Old route" not in text
    assert "## Personal After\n\nKeep me." in text


def test_install_migrates_legacy_skill_pack_guide(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    target = tmp_path / "AGENTS.md"
    write_template(root)
    target.write_text(
        "# Global Codex Instructions\n\nPersonal before.\n\n"
        "## Skill Pack Guide\n\nOld primer.\n\n"
        "## Routing Handles\n\nOld routes.\n\n"
        "## Suggestion Index\n\nOld index.\n\n"
        "## Boundary\n\nOld boundary.\n\n"
        "## Personal After\n\nKeep me.\n",
        encoding="utf-8",
    )

    status = install_bootstrap(root, target)

    text = target.read_text(encoding="utf-8")
    assert status == "migrated"
    assert "## Skill Pack Guide" not in text
    assert "Old routes" not in text
    assert install_skills.BOOTSTRAP_HEADING in text
    assert "Personal before" in text
    assert "## Personal After\n\nKeep me." in text


def test_retirement_uses_atomic_displacement_not_recursive_live_deletion(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_template(root)
    write_source_skill(root, "retired", "v1")
    write_source_skill(root, "anchor", "keep")
    install_skills.install(root, installed, None)
    personal = installed / "personal/sentinel.txt"
    personal.parent.mkdir()
    personal.write_bytes(b"personal content")
    (root / "skills/astra/retired/SKILL.md").unlink()
    (root / "skills/astra/retired").rmdir()
    original_rmtree = install_skills.shutil.rmtree

    def reject_live_retirement(path: Path, *args, **kwargs) -> None:
        if Path(path) == installed / "retired":
            raise AssertionError("live retirement must be an atomic rename")
        original_rmtree(path, *args, **kwargs)

    monkeypatch.setattr(install_skills.shutil, "rmtree", reject_live_retirement)

    result = install_skills.install(root, installed, None)

    assert result["retired"] == ["retired"]
    assert not (installed / "retired").exists()
    assert personal.read_bytes() == b"personal content"
    assert (installed / "anchor/SKILL.md").read_text(encoding="utf-8") == "keep"


def test_dry_run_reports_new_updated_unchanged_and_retired(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    write_source_skill(root, "beta", "v1")
    write_source_skill(root, "old", "v1")
    install_skills.install(root, installed, global_agents)

    (root / "skills/astra/beta/SKILL.md").write_text("v2", encoding="utf-8")
    (root / "skills/astra/old/SKILL.md").unlink()
    (root / "skills/astra/old").rmdir()
    write_source_skill(root, "gamma", "v1")

    result = install_skills.install(
        root,
        installed,
        global_agents,
        dry_run=True,
    )

    assert result["new"] == ["gamma"]
    assert result["updated"] == ["beta"]
    assert result["unchanged"] == ["alpha"]
    assert result["retired"] == ["old"]
    assert result["global_bootstrap"] == "present"


@pytest.mark.parametrize("target_kind", ["skill", "manifest", "global"])
def test_install_detects_live_edits_after_snapshot_before_mutation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    target_kind: str,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, global_agents)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")

    original_copy2 = install_skills.shutil.copy2
    edited = False

    def edit_after_snapshot(source: Path, destination: Path, *args, **kwargs):
        nonlocal edited
        result = original_copy2(source, destination, *args, **kwargs)
        if edited:
            return result
        source = Path(source)
        if target_kind in {"skill", "manifest"} and source == installed / skill_pack_contract.MANIFEST_NAME:
            if target_kind == "skill":
                (installed / "alpha/SKILL.md").write_text("user edit", encoding="utf-8")
            else:
                (installed / skill_pack_contract.MANIFEST_NAME).write_text(
                    "user manifest edit\n",
                    encoding="utf-8",
                )
            edited = True
        elif target_kind == "global" and source == global_agents:
            global_agents.write_text("user global edit\n", encoding="utf-8")
            edited = True
        return result

    monkeypatch.setattr(install_skills.shutil, "copy2", edit_after_snapshot)

    with pytest.raises(RuntimeError, match="changed during install planning"):
        install_skills.install(root, installed, global_agents)

    assert edited is True
    if target_kind == "skill":
        assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "user edit"
    elif target_kind == "manifest":
        assert (installed / skill_pack_contract.MANIFEST_NAME).read_text(
            encoding="utf-8"
        ) == "user manifest edit\n"
    else:
        assert global_agents.read_text(encoding="utf-8") == "user global edit\n"
    assert transaction_dirs(installed) == []


def test_install_retries_windows_contention_during_claim_and_swap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, installed = tmp_path / "repo", tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    pending = {install_skills.PREPARING_TRANSACTION_NAME: 5, ".alpha.installing": 32}
    rename = Path.rename

    def briefly_locked(path: Path, target: Path):
        if path.name in pending:
            error = PermissionError("busy")
            error.winerror = pending.pop(path.name)
            raise error
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", briefly_locked)
    install_skills.install(root, installed, None)
    assert not pending
    assert (installed / "alpha/SKILL.md").read_text() == "v1"
    assert transaction_dirs(installed) == []


@pytest.mark.parametrize("winerror", [5, None])
def test_install_preserves_previous_version_on_persistent_denial(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, winerror: int | None,
) -> None:
    root, installed = tmp_path / "repo", tmp_path / "skills"
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, None)
    before = tree_snapshot(installed)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2")
    rename = Path.rename
    attempts = 0

    def locked(path: Path, target: Path):
        nonlocal attempts
        if path == installed / ".alpha.installing" and target == installed / "alpha":
            attempts += 1
            if attempts > 10:
                pytest.fail("unbounded rename retry")
            error = PermissionError("denied")
            error.winerror = winerror
            raise error
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", locked)
    with pytest.raises(PermissionError, match="denied"):
        install_skills.install(root, installed, None)
    assert attempts > 1 if winerror else attempts == 1
    assert tree_snapshot(installed) == before
    assert transaction_dirs(installed) == []


@pytest.mark.parametrize("changed", ["source", "destination"])
def test_rename_stops_if_a_directory_is_replaced_or_claimed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, changed: str,
) -> None:
    source, target = tmp_path / "source", tmp_path / "destination"
    source.mkdir()
    rename = Path.rename

    def concurrent_change(path: Path, destination: Path):
        if changed == "source":
            rename(path, tmp_path / "original")
        (tmp_path / changed).mkdir()
        error = PermissionError("busy")
        error.winerror = 33
        raise error

    monkeypatch.setattr(Path, "rename", concurrent_change)
    with pytest.raises(PermissionError, match="busy"):
        install_skills._rename_directory(source, target)
    assert source.is_dir()
    assert target.exists() == (changed == "destination")


def test_install_rolls_back_every_skill_when_the_second_swap_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    write_source_skill(root, "beta", "v1")
    install_skills.install(root, installed, global_agents)
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    (root / "skills/astra/beta/SKILL.md").write_text("v2", encoding="utf-8")
    original = install_skills.replace_tree
    calls = 0

    def fail_second_swap(
        source: Path,
        destination: Path,
        displaced: Path,
        expected_live_hash: str | None,
    ) -> None:
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("injected second swap failure")
        original(source, destination, displaced, expected_live_hash)

    monkeypatch.setattr(install_skills, "replace_tree", fail_second_swap)

    with pytest.raises(OSError, match="injected second swap failure"):
        install_skills.install(root, installed, global_agents)

    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_recovery_handles_interruption_between_update_renames(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, None)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    original_rename = Path.rename
    interrupted = False

    def interrupt_after_displacement(path: Path, target: Path):
        nonlocal interrupted
        result = original_rename(path, target)
        if (
            not interrupted
            and path == installed / "alpha"
            and target.parent.name == "displaced-skills"
        ):
            interrupted = True
            raise KeyboardInterrupt("injected process interruption")
        return result

    monkeypatch.setattr(Path, "rename", interrupt_after_displacement)
    with pytest.raises(KeyboardInterrupt, match="injected process interruption"):
        install_skills.install(root, installed, None)
    transaction = transaction_dirs(installed)[0]
    assert not (installed / "alpha").exists()
    assert (installed / ".alpha.installing/SKILL.md").read_text(
        encoding="utf-8"
    ) == "v2"
    assert (transaction / "displaced-skills/alpha/SKILL.md").read_text(
        encoding="utf-8"
    ) == "v1"

    monkeypatch.setattr(Path, "rename", original_rename)
    result = install_skills.recover_transaction(transaction, installed, None)

    assert result["status"] == "restored"
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "v1"
    assert transaction_dirs(installed) == []


def test_install_restores_a_retired_skill_when_retirement_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    write_source_skill(root, "retired", "v1")
    install_skills.install(root, installed, global_agents)
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    (root / "skills/astra/retired/SKILL.md").unlink()
    (root / "skills/astra/retired").rmdir()
    original = install_skills.retire_tree
    failed = False

    def fail_after_retirement(
        path: Path,
        displaced: Path,
        expected_live_hash: str,
    ) -> None:
        nonlocal failed
        original(path, displaced, expected_live_hash)
        if not failed:
            failed = True
            raise OSError("injected retirement failure")

    monkeypatch.setattr(install_skills, "retire_tree", fail_after_retirement)

    with pytest.raises(OSError, match="injected retirement failure"):
        install_skills.install(root, installed, global_agents)

    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_install_restores_skills_and_retirements_when_manifest_write_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    write_source_skill(root, "retired", "v1")
    install_skills.install(root, installed, global_agents)
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    (root / "skills/astra/retired/SKILL.md").unlink()
    (root / "skills/astra/retired").rmdir()
    original = install_skills.write_manifest

    def fail_after_manifest(path: Path, payload: dict[str, object]) -> None:
        original(path, payload)
        raise OSError("injected manifest failure")

    monkeypatch.setattr(install_skills, "write_manifest", fail_after_manifest)

    with pytest.raises(OSError, match="injected manifest failure"):
        install_skills.install(root, installed, global_agents)

    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_rollback_records_terminal_state_before_recursive_quarantine_cleanup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, None)
    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    original_manifest = install_skills.write_manifest
    original_clear = install_skills.clear_claims_then_transaction
    observed_terminal_quarantine = False

    def fail_after_manifest(path: Path, payload: dict[str, object]) -> None:
        original_manifest(path, payload)
        raise OSError("injected commit failure")

    def inspect_before_cleanup(
        parents: list[Path], transaction: Path, outcome: str
    ) -> None:
        nonlocal observed_terminal_quarantine
        state = json.loads(
            (transaction / "transaction-state.json").read_text(encoding="utf-8")
        )
        if state["status"] == "rolled-back":
            assert (transaction / "rollback-live/alpha-live").is_dir()
            observed_terminal_quarantine = True
        original_clear(parents, transaction, outcome)

    monkeypatch.setattr(install_skills, "write_manifest", fail_after_manifest)
    monkeypatch.setattr(
        install_skills, "clear_claims_then_transaction", inspect_before_cleanup
    )

    with pytest.raises(OSError, match="injected commit failure"):
        install_skills.install(root, installed, None)

    assert observed_terminal_quarantine
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "v1"
    assert transaction_dirs(installed) == []


def test_install_commits_the_planned_global_bootstrap_snapshot(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_source_skill(root, "alpha", "v1")
    write_template(root)
    install_skills.install(root, installed, global_agents)

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    template = root / install_skills.GLOBAL_TEMPLATE_NAME
    template.write_text(
        "# Global Codex Instructions\n\n"
        "## Skill Pack Bootstrap\n\n"
        "- **Route:** Planned route.\n",
        encoding="utf-8",
    )
    _, planned = install_skills.render_global_bootstrap(template, global_agents)
    original_replace = install_skills.replace_tree
    changed = False

    def change_template_during_apply(
        source: Path,
        destination: Path,
        displaced: Path,
        expected_live_hash: str | None,
    ) -> None:
        nonlocal changed
        if not changed:
            template.write_text(
                "# Global Codex Instructions\n\n"
                "## Skill Pack Bootstrap\n\n"
                "- **Route:** Newer source route.\n",
                encoding="utf-8",
            )
            changed = True
        original_replace(source, destination, displaced, expected_live_hash)

    monkeypatch.setattr(install_skills, "replace_tree", change_template_during_apply)

    result = install_skills.install(root, installed, global_agents)

    assert result["updated"] == ["alpha"]
    assert result["global_bootstrap"] == "updated"
    assert global_agents.read_bytes() == install_skills.native_text_bytes(planned)
    assert install_skills.install(root, installed, global_agents, dry_run=True)["global_bootstrap"] == "updated"


def test_install_restores_the_pack_when_global_bootstrap_write_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, global_agents)
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    (root / "GLOBAL_AGENTS_TEMPLATE_SKILL_PACK.md").write_text(
        "# Global Codex Instructions\n\n"
        "## Skill Pack Bootstrap\n\n"
        "- **Route:** Updated route.\n",
        encoding="utf-8",
    )
    original = install_skills.write_global_agents

    def fail_after_global_write(target: Path, updated: str) -> None:
        original(target, updated)
        raise OSError("injected global bootstrap failure")

    monkeypatch.setattr(
        install_skills,
        "write_global_agents",
        fail_after_global_write,
    )

    with pytest.raises(OSError, match="injected global bootstrap failure"):
        install_skills.install(root, installed, global_agents)

    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_install_rolls_back_when_global_step_corrupts_the_manifest(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, global_agents)
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    (root / install_skills.GLOBAL_TEMPLATE_NAME).write_text(
        "# Global Codex Instructions\n\n"
        "## Skill Pack Bootstrap\n\n"
        "- **Route:** Changed before corruption test.\n",
        encoding="utf-8",
    )
    original_write_global = install_skills.write_global_agents

    def corrupt_manifest(target: Path, updated: str) -> None:
        original_write_global(target, updated)
        (installed / skill_pack_contract.MANIFEST_NAME).write_text("{}", encoding="utf-8")

    monkeypatch.setattr(
        install_skills,
        "write_global_agents",
        corrupt_manifest,
    )

    with pytest.raises(RuntimeError, match="rollback is incomplete"):
        install_skills.install(root, installed, global_agents)

    transactions = transaction_dirs(installed)
    assert len(transactions) == 1
    assert (installed / skill_pack_contract.MANIFEST_NAME).read_text(encoding="utf-8") == "{}"
    (installed / skill_pack_contract.MANIFEST_NAME).write_bytes(
        (transactions[0] / "previous-manifest.json").read_bytes()
    )
    monkeypatch.setattr(
        install_skills,
        "write_global_agents",
        original_write_global,
    )
    result = install_skills.recover_transaction(
        transactions[0], installed, global_agents
    )

    assert result["status"] == "restored"
    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_preparing_interruption_leaves_a_safe_recovery_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, global_agents)
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    original_copytree = install_skills.shutil.copytree

    def interrupt_staging(source: Path, destination: Path, *args, **kwargs):
        raise KeyboardInterrupt("injected preparing interruption")

    monkeypatch.setattr(install_skills.shutil, "copytree", interrupt_staging)
    with pytest.raises(KeyboardInterrupt, match="preparing interruption"):
        install_skills.install(root, installed, global_agents)

    transactions = transaction_dirs(installed)
    assert len(transactions) == 1
    state = json.loads(
        (transactions[0] / "transaction-state.json").read_text(encoding="utf-8")
    )
    assert state["status"] == "preparing"

    monkeypatch.setattr(install_skills.shutil, "copytree", original_copytree)
    result = install_skills.recover_transaction(
        transactions[0],
        installed,
        global_agents,
    )

    assert result["status"] == "cleared-preparation"
    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_preparation_cleanup_failure_preserves_safe_recovery_state(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, global_agents)
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    transaction = installed.parent / install_skills.ACTIVE_TRANSACTION_NAME
    original_copytree = install_skills.shutil.copytree
    original_rmtree = install_skills.shutil.rmtree

    def fail_preparation(source: Path, destination: Path, *args, **kwargs):
        raise OSError("injected preparation failure")

    def fail_transaction_cleanup(path: Path, *args, **kwargs):
        if Path(path).resolve() == transaction.resolve():
            raise OSError("injected transaction cleanup failure")
        return original_rmtree(path, *args, **kwargs)

    monkeypatch.setattr(install_skills.shutil, "copytree", fail_preparation)
    monkeypatch.setattr(install_skills.shutil, "rmtree", fail_transaction_cleanup)

    with pytest.raises(RuntimeError, match="failed before mutation"):
        install_skills.install(root, installed, global_agents)

    state = json.loads(
        (transaction / "transaction-state.json").read_text(encoding="utf-8")
    )
    assert state["status"] == "preparing"
    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents

    monkeypatch.setattr(install_skills.shutil, "copytree", original_copytree)
    monkeypatch.setattr(install_skills.shutil, "rmtree", original_rmtree)
    result = install_skills.recover_transaction(
        transaction,
        installed,
        global_agents,
    )

    assert result["status"] == "cleared-preparation"
    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []


def test_install_preserves_recovery_snapshot_when_rollback_cannot_complete(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "repo"
    installed = tmp_path / "skills"
    global_agents = tmp_path / "AGENTS.md"
    write_template(root)
    write_source_skill(root, "alpha", "v1")
    install_skills.install(root, installed, global_agents)
    before_skills = tree_snapshot(installed)
    before_agents = global_agents.read_bytes()

    (root / "skills/astra/alpha/SKILL.md").write_text("v2", encoding="utf-8")
    original_restore_tree = install_skills.restore_tree
    original_manifest = install_skills.write_manifest
    def fail_rollback_restore(source: Path, destination: Path) -> None:
        raise OSError("injected rollback restore failure")

    def fail_after_manifest(path: Path, payload: dict[str, object]) -> None:
        original_manifest(path, payload)
        raise OSError("injected commit failure")

    monkeypatch.setattr(install_skills, "restore_tree", fail_rollback_restore)
    monkeypatch.setattr(install_skills, "write_manifest", fail_after_manifest)

    with pytest.raises(RuntimeError, match="recovery snapshot preserved at"):
        install_skills.install(root, installed, global_agents)

    transactions = transaction_dirs(installed)
    assert len(transactions) == 1
    assert (transactions[0] / "transaction-state.json").is_file()
    state = json.loads(
        (transactions[0] / "transaction-state.json").read_text(encoding="utf-8")
    )
    assert state["status"] == "rollback-incomplete"
    assert state["rollback_errors"]
    assert (transactions[0] / "previous-skills/alpha/SKILL.md").read_text(
        encoding="utf-8"
    ) == "v1"
    assert (transactions[0] / "displaced-skills/alpha/SKILL.md").read_text(
        encoding="utf-8"
    ) == "v1"

    (installed / skill_pack_contract.MANIFEST_NAME).write_text("{", encoding="utf-8")
    with pytest.raises(RuntimeError, match="Unfinished skill-pack transaction"):
        install_skills.install(root, installed, global_agents)

    monkeypatch.setattr(install_skills, "restore_tree", original_restore_tree)
    monkeypatch.setattr(install_skills, "write_manifest", original_manifest)

    state_path = transactions[0] / "transaction-state.json"
    original_state = state_path.read_bytes()
    victim = tmp_path / "victim.md"
    victim.write_text("keep", encoding="utf-8")

    downgraded = json.loads(original_state)
    downgraded["status"] = "preparing"
    install_skills.write_transaction_state(transactions[0], downgraded)
    with pytest.raises(RuntimeError, match="mutation phase"):
        install_skills.recover_transaction(
            transactions[0],
            installed,
            global_agents,
        )
    assert transactions[0].is_dir()
    state_path.write_bytes(original_state)

    redirected = json.loads(original_state)
    redirected["global_agents"] = str(victim)
    install_skills.write_transaction_state(transactions[0], redirected)
    with pytest.raises(ValueError, match="requested recovery targets"):
        install_skills.recover_transaction(
            transactions[0],
            installed,
            global_agents,
        )
    assert victim.read_text(encoding="utf-8") == "keep"

    state_path.write_bytes(original_state)
    omitted = json.loads(original_state)
    omitted["previous_hashes"] = {}
    install_skills.write_transaction_state(transactions[0], omitted)
    with pytest.raises(RuntimeError, match="transaction plan"):
        install_skills.recover_transaction(
            transactions[0],
            installed,
            global_agents,
        )
    state_path.write_bytes(original_state)

    backup_skill = transactions[0] / "previous-skills/alpha/SKILL.md"
    backup_skill.write_text("corrupted snapshot", encoding="utf-8")
    with pytest.raises(RuntimeError, match="snapshot hash mismatch"):
        install_skills.recover_transaction(
            transactions[0],
            installed,
            global_agents,
        )
    assert transactions[0].is_dir()
    backup_skill.write_text("v1", encoding="utf-8")

    with pytest.raises(RuntimeError, match="Live install targets changed"):
        install_skills.recover_transaction(
            transactions[0],
            installed,
            global_agents,
        )
    assert transactions[0].is_dir()
    assert (installed / skill_pack_contract.MANIFEST_NAME).read_text(encoding="utf-8") == "{"

    (installed / "alpha").mkdir(exist_ok=True)
    (installed / "alpha/SKILL.md").write_text("v1", encoding="utf-8")
    (installed / skill_pack_contract.MANIFEST_NAME).write_bytes(
        (transactions[0] / "previous-manifest.json").read_bytes()
    )

    result = install_skills.recover_transaction(
        transactions[0],
        installed,
        global_agents,
    )

    assert result["status"] == "restored"
    assert tree_snapshot(installed) == before_skills
    assert global_agents.read_bytes() == before_agents
    assert transaction_dirs(installed) == []

    install_skills.install(root, installed, global_agents)
    assert (installed / "alpha/SKILL.md").read_text(encoding="utf-8") == "v2"


def test_extra_cli_updates_one_package_without_managing_astra_or_bootstrap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    from scripts import validate_skills

    root, target = tmp_path / "repo", tmp_path / "installed"
    write_source_skill(root, "alpha", "astra")
    for name in ("one", "two"):
        package = root / "skills/extra" / name
        package.mkdir(parents=True)
        (package / "SKILL.md").write_text("v1")
    monkeypatch.setattr(install_skills, "repo_root", lambda: root)

    def run(*args: str) -> dict:
        monkeypatch.setattr(sys, "argv", [
            "install", "--skills-dir", str(target), "--extra", "one", "--json", *args,
        ])
        assert install_skills.main() == 0
        return json.loads(capsys.readouterr().out)

    assert run("--dry-run")["new"] == ["one"]
    assert not target.exists()
    assert run()["global_bootstrap"] == "skipped"
    assert not (target / "alpha").exists()
    assert not (target / "two").exists()
    assert not (target / skill_pack_contract.MANIFEST_NAME).exists()
    assert run()["unchanged"] == ["one"]
    install_skills.install(root, target, None, extra="two")
    install_skills.install(root, target, None)
    before = tree_snapshot(target)
    (root / "skills/extra/one/SKILL.md").write_text("v2")
    assert run("--dry-run")["updated"] == ["one"]
    assert tree_snapshot(target) == before
    assert run()["updated"] == ["one"]
    assert (target / "one/SKILL.md").read_text() == "v2"
    after = tree_snapshot(target)
    assert after.keys() == before.keys()
    assert {f for f, data in before.items() if after[f] != data} == {
        "one/SKILL.md", skill_pack_contract.manifest_name("one"),
    }
    assert validate_skills.validate_installed_skills(
        root, ["one", "two"], str(target), True, extra="one",
    ) == []
    (target / "one/SKILL.md").write_text("personal")
    assert validate_skills.validate_installed_skills(
        root, ["one", "two"], str(target), True, extra="one",
    )
    with pytest.raises(ValueError, match="modified managed skill"):
        install_skills.install(root, target, None, extra="one")
    assert (target / "one/SKILL.md").read_text() == "personal"


def test_extra_cannot_adopt_or_retire_another_package(tmp_path: Path) -> None:
    root, target = tmp_path / "repo", tmp_path / "installed"
    write_source_skill(root, "alpha", "astra")
    source = root / "skills/extra/optional"
    source.mkdir(parents=True)
    (source / "SKILL.md").write_text("v2")
    install_skills.install(root, target, None)
    (target / "optional").mkdir()
    (target / "optional/SKILL.md").write_text("local")
    before = tree_snapshot(target)
    for name in ("../alpha", "unknown", "optional"):
        with pytest.raises(ValueError, match="Invalid Extra|Unknown Extra|unmanaged"):
            install_skills.install(root, target, None, extra=name)
    assert tree_snapshot(target) == before
    forged = json.loads((target / skill_pack_contract.MANIFEST_NAME).read_bytes())
    forged["source"] = "skills/extra"
    (target / skill_pack_contract.manifest_name("optional")).write_text(json.dumps(forged))
    before = tree_snapshot(target)
    with pytest.raises(ValueError, match="must own only optional"):
        install_skills.install(root, target, None, extra="optional")
    assert tree_snapshot(target) == before


def test_interrupted_extra_update_recovers_only_with_the_original_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, target = tmp_path / "repo", tmp_path / "installed"
    write_source_skill(root, "alpha", "astra")
    source = root / "skills/extra/optional"
    source.mkdir(parents=True)
    (source / "SKILL.md").write_text("v1")
    install_skills.install(root, target, None)
    install_skills.install(root, target, None, extra="optional")
    before = tree_snapshot(target)
    (source / "SKILL.md").write_text("v2")
    write = install_skills.write_manifest

    def interrupt(path: Path, payload: dict) -> None:
        write(path, payload)
        raise KeyboardInterrupt

    monkeypatch.setattr(install_skills, "write_manifest", interrupt)
    with pytest.raises(KeyboardInterrupt):
        install_skills.install(root, target, None, extra="optional")
    transaction, = transaction_dirs(target)
    for wrong in (None, "alpha"):
        with pytest.raises(ValueError, match="same Extra"):
            install_skills.recover_transaction(transaction, target, None, extra=wrong)
    assert (target / "optional/SKILL.md").read_text() == "v2"
    result = install_skills.recover_transaction(transaction, target, None, extra="optional")
    assert result["status"] == "restored"
    assert tree_snapshot(target) == before
    assert not transaction.exists()


def preparing_state(skills: Path, agents: Path | None, names: list[str]) -> dict[str, object]:
    return install_skills.InstallPlan(
        skills_dir=skills, global_agents=agents, mutated_names=tuple(names),
        skills_dir_existed=False, manifest_existed=False, global_agents_existed=False,
        previous_hashes={}, planned_hashes={name: "1" * 64 for name in names},
        manifest_sha256=None, manifest_target_sha256="0" * 64,
        global_agents_sha256=None, global_agents_target_sha256="2" * 64 if agents else None,
    ).to_state()


def install_bootstrap(root: Path, target: Path) -> str:
    if not (root / "skills/astra/alpha").exists():
        write_source_skill(root, "alpha", "v1")
    return install_skills.install(root, root / "installed", target)["global_bootstrap"]


@pytest.mark.parametrize("heading", ["# Personal", "  ## Personal", "## Personal ##"])
def test_bootstrap_stops_at_personal_headings(tmp_path: Path, heading: str) -> None:
    write_template(tmp_path)
    target = tmp_path / "AGENTS.md"
    tail = heading + "\n\nKeep this.\n"
    target.write_text("## Skill pack bootstrap\n\nOld.\n\n" + tail, encoding="utf-8")
    assert install_bootstrap(tmp_path, target) == "updated"
    assert target.read_text(encoding="utf-8").endswith(tail)
    assert install_bootstrap(tmp_path, target) == "present"


@pytest.mark.parametrize("heading", ["## Personal", "# Personal"])
def test_ambiguous_legacy_migration_preserves_instructions(tmp_path: Path, heading: str) -> None:
    write_template(tmp_path)
    target = tmp_path / "AGENTS.md"
    original = ("## Skill Pack Guide\n## Routing Handles\n" + heading +
                "\nKeep me.\n## Suggestion Index\n## Boundary\nOld.\n")
    target.write_text(original, encoding="utf-8")
    with pytest.raises(ValueError, match="Ambiguous legacy"):
        install_bootstrap(tmp_path, target)
    assert target.read_text(encoding="utf-8") == original
    assert not (tmp_path / "installed").exists()


def test_install_stages_only_changes_and_preserves_unrelated_cache(tmp_path: Path, monkeypatch) -> None:
    root, target = tmp_path / "repo", tmp_path / "installed"
    for name in ("alpha", "beta"):
        write_source_skill(root, name, "v1")
    install_skills.install(root, target, None)
    cache = target / "alpha/__pycache__/runtime.pyc"
    cache.parent.mkdir()
    cache.write_bytes(b"cache")
    copied = []
    copy = install_skills.copy_skill_tree

    def record(source, destination):
        copied.append(source.name)
        copy(source, destination)

    monkeypatch.setattr(install_skills, "copy_skill_tree", record)
    (root / "skills/astra/beta/SKILL.md").write_text("v2")
    result = install_skills.install(root, target, None)
    assert copied == result["updated"] == ["beta"]
    assert (target / "beta/SKILL.md").read_text() == "v2"
    write_template(root)
    copied.clear()
    result = install_skills.install(root, target, tmp_path / "AGENTS.md")
    assert result["global_bootstrap"] == "created"
    assert copied == []
    assert cache.read_bytes() == b"cache"
