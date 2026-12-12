# Contributing

For a skill change, describe a request that would benefit and the decision or
result that would change. Simplifying a workflow or consolidating two skills
can be as useful as adding a capability.

## Start here

Start with [AGENTS.md](AGENTS.md) for repository commands and constraints.
[CONTEXT.md](CONTEXT.md) identifies source ownership and historical boundaries.
To reassess an existing skill, use the [one-skill audit and prompt](docs/astra/skill-audit.md).
For a focused edit, use the [design criteria](docs/astra/design-brief.md#what-earns-a-place)
and check the affected [selection examples](docs/astra/selection-examples.md).

Maintain managed skills in `skills/astra/` and optional packages in
`skills/extra/`. Validation covers both. Installation defaults to Astra.
[Install an Extra](INSTALLATION.md#install-one-extra) by name.

## Development setup

Create and activate a local virtual environment, then install the development
dependencies:

```sh
python -m venv .venv
python -m pip install -r requirements-dev.txt
```

Use `python3` where your platform does not provide `python`.

## Before submitting a change

For ordinary Astra or validator changes:

```sh
python -m scripts.pytest_focused
python -m scripts.validate_skills --public
```

Public validation includes new, untracked files in the active scan and checks
that links in current guides and skills can survive a clean checkout. Use
`--public -v` to compare the Git index with files present in the working tree.
Include any required new files when staging the change.

Run the full suite when the change affects shared helpers, installation,
transactions, manifest migration, or broad repository contracts:

```sh
python -m pytest -n 0
```

Installer changes should preserve unrelated skills and user instructions,
idempotence, transaction recovery, and refusal to overwrite unowned or modified
state. Use the installer tests rather than modifying an installed skill copy.

Keep local workspace configuration, scratch output, secrets, captures, and
generated evidence out of Git. The repository ignores the common local paths;
put disposable work under `.tmp/<purpose>/` as required by `AGENTS.md`.

## Change discipline

Keep project facts, accepted requirements, and workflow contracts at their
maintained owners. Retire displaced instructions and affected validator rules
together; preserve history as evidence. General coding tutorials do not need
another persistent document.

Packaging or structural checks prove only those properties. Claims that a skill
improves model behavior, quality, cost, or reliability need evidence appropriate
to that claim.
