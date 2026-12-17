# Programming Agent Skills

**Steven Bangdiwala** · Reusable workflows and Python tools for coding agents

![Programming Agent Skills: coding workflows, managed installation and recovery](docs/images/featured.jpg)

[Implementation and evidence](#engineering-and-evidence) ·
[Controlled demonstrations](docs/astra/engineering-demo.md) ·
[Install](#getting-started) · [Skill catalog](#find-the-right-skill) ·
[User guide](docs/astra/user-guide.md) · [Audit a skill](docs/astra/skill-audit.md#reusable-prompt)

[![CI](https://github.com/stevennitesh/programming-agent-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/stevennitesh/programming-agent-skills/actions/workflows/ci.yml)
[![Latest tagged release](https://img.shields.io/github/v/release/stevennitesh/programming-agent-skills)](https://github.com/stevennitesh/programming-agent-skills/releases/latest)
[![MIT license](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

This project maintains skills for coding agents, including research, debugging,
review and repository maintenance. Each skill should help an agent make a
decision, prevent a real mistake or follow a workflow the user cares about.
Python tools install, update and verify the managed Astra pack.

As models and tools improve, we [review one skill at a time](docs/astra/skill-audit.md)
to decide what to keep, improve, merge or retire. The agent can handle everyday
changes directly within the user's scope and project requirements.

## Engineering and evidence

I developed the workflow boundaries, package validation and supporting Python
tools around ideas credited in [Acknowledgments](ACKNOWLEDGMENTS.md).

| Contribution | What the implementation does | Inspect it |
| --- | --- | --- |
| Managed installation | Previews changes, checks ownership, preserves unrelated skills, and records recoverable update transactions | [Installer](scripts/install_skills.py) and [recovery guide](INSTALLATION.md) |
| Parallel worktree coordination | Creates worktrees from the assigned base, inspects integration and runtime state, and preserves dirty or uncertain work during cleanup | [Worktree helper](skills/astra/parallel-implement/scripts/lane_worktree.py) |
| Package validation | Checks resources, references, catalog invocation rules and requested installed-source parity | [Validator](scripts/validate_skills.py) |
| Agent inspection tools | Generates a navigable codebase atlas and records optional model-use telemetry | [Atlas](skills/astra/audit-codebase/scripts/atlas.py) and [telemetry](skills/astra/controlled-delegation/scripts/telemetry.py) |
| Task selection | Gives each workflow a compact selector and useful exclusions | [Selection examples](docs/astra/selection-examples.md) and [design brief](docs/astra/design-brief.md) |

```mermaid
flowchart TD
    Source["Authored skills and Python tools"] --> Preview["Preview managed changes"]
    Preview --> Ownership["Check installed ownership and edits"]
    Ownership -->|Safe update| Apply["Apply update and record transaction"]
    Ownership -->|Edited or conflicting copy| Preserve["Preserve installed content and report conflict"]
    Apply --> Validate["Validate package and installed-source parity"]
    Apply -->|Interrupted transaction| Recover["Recover from recorded transaction"]
```

### Demonstrated behavior

The [controlled examples](docs/astra/engineering-demo.md) exercise three useful
failure cases:

- **Edited installed skill:** an update is refused; the installed tree and global
  instructions stay unchanged.
- **Cleanup failure after commit:** recovery retains the new skill version and
  clears the completed transaction.
- **Ignored worktree files:** cleanup detects artifacts that Git considers clean
  and preserves them.

[CI](https://github.com/stevennitesh/programming-agent-skills/actions/workflows/ci.yml)
runs public validation and the full suite on Ubuntu, with targeted native Windows
checks for locking, filesystem behavior, subprocesses, and path handling. These tests
establish installer, helper and package behavior. Agent output quality and cost
require separate evaluation; the examples make no productivity claim.

<a id="install"></a>

## Getting started

You'll need [Codex](https://github.com/openai/codex), Git and Python 3.11 or newer.
The installer uses Python's standard library.

```sh
git clone https://github.com/stevennitesh/programming-agent-skills.git
cd programming-agent-skills
python -m scripts.install_skills --dry-run
python -m scripts.install_skills
```

Use `python3` on systems that require it. These commands install the checked-out
source; `main` can differ from the latest tagged release. The installer deploys
`skills/astra/` to `$HOME/.agents/skills` and manages a bootstrap section in
`$HOME/.codex/AGENTS.md`. It preserves unrelated skills and personal instructions.
Use `--skip-global-agents` to install only the skills.

For a clear, bounded code change, ask Codex to implement and verify it directly.
For a specific workflow, request a named skill such as `$shape-work`. Automatic
skills can be selected when their scope matches the task. See the
[user guide](docs/astra/user-guide.md) for examples, model and host boundaries,
and optional model allocation. [Installation and recovery](INSTALLATION.md)
covers updates, custom targets, migration and recovery.

## Find the right skill

**Request explicitly** means Codex waits for you to request that workflow.
**Automatic when relevant** means the agent may select it when its scope matches.

<details>
<summary><strong>Astra skills and their invocation rules</strong></summary>

| Your task | Skill | Use |
| --- | --- | --- |
| Implement a clear, bounded change | Ask Codex to implement and verify using repository guidance | Direct |
| Explore an idea, agree on behavior, write a spec or record a decision | [$shape-work](skills/astra/shape-work/SKILL.md) | Request explicitly |
| Resolve code reuse, ownership, simplification, or integration decisions | [$codebase-design](skills/astra/codebase-design/SKILL.md) | Automatic when relevant |
| Resolve a design question with a focused experiment or interactive demo | [$prototype](skills/astra/prototype/SKILL.md) | Automatic when relevant |
| Build reusable tools for agents to verify UI, CLI, API or MCP behavior | [$verification-harness](skills/astra/verification-harness/SKILL.md) | Request explicitly |
| Answer a question or compare options using existing documents, code, data or historical evidence | [$research](skills/astra/research/SKILL.md) | Automatic when relevant |
| Explain a difficult failure, flaky test or performance regression | [$diagnosing-bugs](skills/astra/diagnosing-bugs/SKILL.md) | Automatic when relevant |
| Find codebase improvements with a focused assessment or a resumable HTML atlas | [$audit-codebase](skills/astra/audit-codebase/SKILL.md) | Request explicitly |
| Improve speed, cost, accuracy, reliability or quality through measured experiments | [$hillclimb](skills/astra/hillclimb/SKILL.md) | Request explicitly |
| Review a code change for regressions or unmet requirements, or assess reviewer feedback | [$change-review](skills/astra/change-review/SKILL.md) | Automatic when relevant |
| Open or refresh a PR, check status, follow CI and review, prepare for human merge or merge when authorized | [$pr-delivery](skills/astra/pr-delivery/SKILL.md) | Automatic when relevant |
| Reassess prior work read-only or explicitly ask to continue it | [$takeover](skills/astra/takeover/SKILL.md) | Request explicitly |
| Audit or simplify a test suite while preserving regression coverage | [$test-cleanup](skills/astra/test-cleanup/SKILL.md) | Request explicitly |
| Assess or clean up existing issues, draft tickets or publish tracker changes | [$ticketing](skills/astra/ticketing/SKILL.md) | Request explicitly |
| Coordinate active branches or worktrees and verify the combined result | [$parallel-implement](skills/astra/parallel-implement/SKILL.md) | Request explicitly |
| Give one primary worker a change while the lead waits and reviews the complete result | [$controlled-delegation](skills/astra/controlled-delegation/SKILL.md) | Request explicitly |
| Route child models under native Ultra and review before opening an authorized PR | [$ultra-model-routing](skills/astra/ultra-model-routing/SKILL.md) | Request explicitly |
| Inspect or resolve an active Git conflict during a merge, rebase, cherry-pick or revert | [$resolving-merge-conflicts](skills/astra/resolving-merge-conflicts/SKILL.md) | Automatic when relevant |
| Decide which branches and worktrees to keep, retire or integrate | [$git-cleanup](skills/astra/git-cleanup/SKILL.md) | Request explicitly |
| Audit or improve how a project's README, reports, charts or demos show external readers what the author built and what the evidence supports | [$portfolio-presentation](skills/astra/portfolio-presentation/SKILL.md) | Request explicitly |
| Write or audit reusable agent guidance, a consequential assignment, or a handoff | [$writing-for-agents](skills/astra/writing-for-agents/SKILL.md) | Automatic when relevant |
| Maintain repository guidance, analyze sessions or review memory. Request setup, migration and memory changes explicitly. | [$context-hygiene](skills/astra/context-hygiene/SKILL.md) | Automatic when relevant |
| Guide a private sign-in, prepare a credential-entry script or resume work after a human-only step | [$wizard](skills/astra/wizard/SKILL.md) | Request explicitly |

</details>

For matching requests and realistic near-misses, see
[selection examples](docs/astra/selection-examples.md). Current workflow rules live
in each `skills/astra/*/SKILL.md`; the [design brief](docs/astra/design-brief.md)
explains composition and evidence boundaries.

For [T3 Code with Codex](INSTALLATION.md#t3-code-and-standalone-codex), optional
Extras adapt controlled delegation, parallel implementation and Ultra routing
to T3. You can show different entries in each client's skill picker.

[Machine Learning Engineering](skills/extra/mle-workflow/SKILL.md) is an
optional, explicitly invoked skill for reproducible experiments and production
ML systems. Repository validation covers it alongside Astra.
[Install or update it separately](INSTALLATION.md#install-one-extra) with
`--extra mle-workflow`. The [legacy source guide](docs/agents/legacy-pack-context.md)
links to retired packages and tools in Git history.

## Sources and contributing

This project began with [Matt Pocock's skills](https://github.com/mattpocock/skills)
and draws on [pstack](https://github.com/cursor/plugins/tree/main/pstack),
[Ponytail](https://github.com/DietrichGebert/ponytail) and
[Superpowers](https://github.com/obra/superpowers), with selected continuation and
PR-delivery ideas from [Tstack](https://github.com/t3dotgg/tstack).
[Acknowledgments](ACKNOWLEDGMENTS.md)
records these influences and the additional source guidance. They are independent
projects, not affiliations.

For changes, start with [CONTRIBUTING.md](CONTRIBUTING.md) and
[AGENTS.md](AGENTS.md). [CONTEXT.md](CONTEXT.md) identifies current source owners
and retained history. [MIT License](LICENSE).
