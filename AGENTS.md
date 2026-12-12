# Repository Instructions

## Maintaining skills

Maintain the skills in `skills/astra/` and `skills/extra/` for real user requests.
Ask what a capable agent would miss without the skill. Keep, improve, merge or
retire it according to the evidence.

- For a [one-skill audit](docs/astra/skill-audit.md), review the named source
  package. Check adjacent skills for overlap and callers for impact. An audit
  alone returns findings. Apply fixes when requested. Reading a skill for
  review does not authorize running its workflow.
- For skill edits, use [what earns a place](docs/astra/design-brief.md#what-earns-a-place).
  When boundaries change, check [composition and ownership](docs/astra/design-brief.md#composition-and-ownership)
  and migrate affected callers before removing the old route.

## Commands

- Create the repo environment if needed: `python -m venv .venv`
- Activate `.venv` for your shell before running Python commands.
- Install dev/test dependencies: `python -m pip install -r requirements-dev.txt`
- Run focused pack validator tests with `python -m scripts.pytest_focused`.
  Arguments replace the default test path. Include the file with any flags,
  e.g. `python -m scripts.pytest_focused tests/test_validate_skills.py -q`.
- Full pytest suite when repository policy or broad shared impact requires it:
  `python -m pytest`
- Pytest config: `pyproject.toml`
- Put disposable test, review, and scratch output under `.tmp/<purpose>`; do
  not create cache or `.tmp-*` directories at the repository root.
- Validate Astra and Extras with `python -m scripts.validate_skills`.
  Add `--public -v` to check publishable files, including untracked additions.
- Preview managed install/update: `python -m scripts.install_skills --dry-run`
- Sync the installed Astra skills pack: `python -m scripts.install_skills`.
  For [one Extra](INSTALLATION.md#install-one-extra), add `--extra NAME` to
  preview, install and installed-copy validation commands.
- Whitespace/diff checks: `git diff --check`, `git diff --cached --check`

## Pointers

- [Repository purpose, source ownership and package boundaries](CONTEXT.md)
- Active plans and runbooks: `docs/plans/README.md`
- For tracker-backed work: `docs/agents/issue-tracker.md`,
  `docs/agents/triage-labels.md`
- When domain meaning or accepted decisions matter: `docs/agents/domain.md`

## Invariants

- Use test-first development only when requested or required by repository policy.
  Delegate only when the user requests it or an applicable workflow calls for it;
  follow that workflow's ownership and custody rules.
- Documentation or implementation work does not itself authorize commits or pushes.
- Test observable tool and package behavior. Do not add tests that merely require
  instruction wording; structural checks do not establish behavioral effectiveness.
- Do not rewrite historical research, synthesis, validation, issue notes, or
  run logs as current instructions.
- Preserve unrelated dirty work and run both whitespace/diff checks before handoff.
