# Programming Agent Skills

This repository maintains reusable skills for coding agents, primarily GPT-6
Astra in Codex. Revisit a skill when a real task exposes a failure, workflows
overlap, or the host or model changes what agents can already do. Compare the
skill with the request, project guidance and available tools. Preserve user
decisions an agent cannot infer. Ordinary coding can proceed directly.

Keep useful workflows easy to find. Improve unclear ones, consolidate overlapping
responsibilities and retire redundant guidance. The inventory can change as
models, tools and the user's work change. Each skill owns its execution rules.

## Sources and ownership

| Concern | Owner |
| --- | --- |
| Working commands and repository constraints | [AGENTS.md](AGENTS.md) |
| Reviewing a single skill or resuming the review | [Skill audit and reusable prompt](docs/astra/skill-audit.md) |
| Retention criteria, composition and migration direction | [Astra design brief](docs/astra/design-brief.md#what-earns-a-place) |
| Initial guidance and requested setup migrations | [Repo bootstrap](skills/astra/repo-bootstrap/SKILL.md) |
| Ongoing repository context, durable memory, and requested agent-session retrospectives | [Context hygiene](skills/astra/context-hygiene/SKILL.md) |
| Selected agent-instruction artifacts | [Writing for agents](skills/astra/writing-for-agents/SKILL.md) |
| Current work and conditional runbooks | [Plans index](docs/plans/README.md) |
| Domain meaning and decision history | [Domain route](docs/agents/domain.md), then relevant ADRs |
| Tracker-backed work | [Tracker guide](docs/agents/issue-tracker.md) and [label mapping](docs/agents/triage-labels.md) |
| Managed installation | `scripts/install_skills.py` and the manifest for each installation scope |
| Repository and package validation | `scripts/validate_skills.py` and tests |

## Package boundaries

- **Managed Astra skills.** Derive the inventory from immediate subdirectories
  of [skills/astra/](skills/astra/) containing `SKILL.md`. The [catalog](README.md#find-the-right-skill)
  and [selection examples](docs/astra/selection-examples.md) describe this set.
- **Extras.** [skills/extra/](skills/extra/) holds optional packages. The
  installer manages [one named Extra](INSTALLATION.md#install-one-extra) per
  explicit request, with a separate manifest. Astra updates leave Extras
  alone. The validator checks both sources. Extras may call Astra skills.
  Astra must work without Extras.
- **Installed skills.** Edit source packages. Inspect copies at the selected
  host target before assuming their version or parity.

The installer verifies ownership before replacement or retirement. Old custom
manifests establish migration ownership only; modified managed copies and
unmanaged name collisions stop installation. [Installation and recovery](INSTALLATION.md)
owns preview, deployment, and recovery instructions.

## Current guidance and history

Keep actual project requirements at their maintained owners. General coding
advice does not need a separate document. Local upstream checkouts under
`.tmp/repos/`, when present, are optional comparison material. Check their
revisions before relying on them. See [Acknowledgments](ACKNOWLEDGMENTS.md)
for influences on the pack. Research, synthesis, transcripts, validation records
and retired guidance inform decisions. Only adopted decisions govern current
work. The [ADR index](docs/adr/README.md)
records applicability. The [legacy source guide](docs/agents/legacy-pack-context.md)
locates retired packages, tools and procedures at their original revisions.
Keep [source research](docs/research/README.md) and [evaluation evidence](docs/validation/README.md)
with their provenance and limits.

The [installer template](GLOBAL_AGENTS_TEMPLATE_SKILL_PACK.md) supplies the
[managed global bootstrap section](INSTALLATION.md#global-instructions).
Personal preferences remain user-owned. Editing source does not update
installed skills, global instructions or other repositories.
