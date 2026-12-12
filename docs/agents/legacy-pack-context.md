# Legacy pack context

Use this guide to interpret historical evidence. For current packages see
[CONTEXT.md](../../CONTEXT.md) and the [Astra design brief](../astra/design-brief.md).

## Retired source

The [last tree before retirement](https://github.com/stevennitesh/programming-agent-skills/tree/bf1fce7fa4fe811c791e3cb7598f1ad4fe6cbbc8)
contains the custom, experimental and archived packages under `skills/`,
their tests, and the old composition, migration ledger and integration tools.
For offline inspection use `git show bf1fce7:skills/custom/implement/SKILL.md`
with the desired revision and path. Current installation accepts old custom
manifests as ownership evidence during migration.

Some records have published checksums. Their original relative links refer to
the source layout at the time. Use these snapshots to read the cited files
without changing the records.

| Historical record | Source snapshot |
| --- | --- |
| Upper-bound engineering validation roadmap | [Behavioral evaluation](https://github.com/stevennitesh/programming-agent-skills/blob/951a14bdc8cc23d8f5f6ea3bdc3d871c36ef4f7d/skills/custom/writing-great-skills/BEHAVIOR-EVALS.md) |
| GSD Core comparison (SRC-0003) | [Custom skills](https://github.com/stevennitesh/programming-agent-skills/tree/33d4ea82af546188ed1a559e8c5531413740019c/skills/custom) and [engineering contract](https://github.com/stevennitesh/programming-agent-skills/blob/33d4ea82af546188ed1a559e8c5531413740019c/docs/agents/engineering-contract.md) |
| Parallel Implement research, 2026-07-24, second round | [Skill and ledger at the recorded revision](https://github.com/stevennitesh/programming-agent-skills/tree/94d68e78d8812e9a2ceffd093e729402cac1cff2/skills/custom/parallel-implement) |
| Prototype construction evidence, 2026-07-22 | [Frozen B0](https://github.com/stevennitesh/programming-agent-skills/tree/e2477564c8143e9e3a89a7180540d7c9839e6208/docs/validation/evals/prototype-b0) and [experimental C1](https://github.com/stevennitesh/programming-agent-skills/tree/693983695de2e719c1aeb793785b155e6cc07ee3/skills/experimental/prototype) |
| Ponytail vocabulary, July 2026 | [Ponytail source tree](https://github.com/DietrichGebert/ponytail/tree/16f29800fd2681bdf24f3eb4ccffe38be3baec6b) and [repository engineering contract](https://github.com/stevennitesh/programming-agent-skills/blob/9a8a37f2c2a3f78838eef9cca766830a08855aa7/.archive/docs/agents/engineering-contract.md) |

For the [Ponytail packet](../research/language/ponytail-skill-pack-vocabulary.md),
resolve paths after `.tmp/ponytail/` from the root of the pinned upstream tree.
The file names and line numbers refer to that revision. For example, the first
citation leads to [the upstream skill at line 20](https://github.com/DietrichGebert/ponytail/blob/16f29800fd2681bdf24f3eb4ccffe38be3baec6b/skills/ponytail/SKILL.md#L20).

The [Prototype transcript](../validation/transcripts/2026-07-22-prototype-b0-c1-construction-evidence.md)
also cites a longer-description control. The directory at that path changed
before promotion. To reproduce the earlier control, copy experimental C1 and
replace only line 3 of `SKILL.md` with [the longer description](https://github.com/stevennitesh/programming-agent-skills/blob/e2477564c8143e9e3a89a7180540d7c9839e6208/docs/validation/evals/prototype-description-pre-prune/SKILL.md#L3).
The resulting file matches the SHA-256 in the transcript.

## Retired tools and procedures

The [December 2026 snapshot](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7) preserves the following
materials together with the dependencies they used. To inspect them offline
in a clone containing that commit, use the original path, for example
`git show 9a8a37f:scripts/research_catalog.py`.

| Historical question | Where to look |
| --- | --- |
| How were the old guidance and vocabulary reconciled? | [Documentation review](https://github.com/stevennitesh/programming-agent-skills/blob/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/astra/documentation-status.md), [glossary](https://github.com/stevennitesh/programming-agent-skills/blob/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/agents/legacy-pack-context.md), [completed plans](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/.archive/docs/plans), [portable fallback](https://github.com/stevennitesh/programming-agent-skills/blob/9a8a37f2c2a3f78838eef9cca766830a08855aa7/AGENTS_PORTABLE_FALLBACK.md) |
| What informed the original pack design? | [Composition baseline](https://github.com/stevennitesh/programming-agent-skills/blob/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/synthesis/skill-pack.md), [skill drafts and decisions](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/synthesis/skills), [earlier work](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/.archive) |
| How did the composition epoch work? | [Procedure](https://github.com/stevennitesh/programming-agent-skills/blob/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/synthesis/methods/fresh-composition-epoch.md), [migration records](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/.archive/fresh-composition-epoch), [shared schemas and fixtures](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/validation/shared), [integration records](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/validation/skill-pack) |
| How did the empty research catalog work? | [Catalog and reconciliation records](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/research/skill-pack-composition), [implementation](https://github.com/stevennitesh/programming-agent-skills/blob/9a8a37f2c2a3f78838eef9cca766830a08855aa7/scripts/research_catalog.py), [tests](https://github.com/stevennitesh/programming-agent-skills/blob/9a8a37f2c2a3f78838eef9cca766830a08855aa7/tests/test_research_catalog.py) |
| Where are the original campaigns? | [Repo bootstrap](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/validation/skills/repo-bootstrap/campaigns), [To Spec](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/validation/skills/to-spec/campaigns), [To Tickets](https://github.com/stevennitesh/programming-agent-skills/tree/9a8a37f2c2a3f78838eef9cca766830a08855aa7/docs/validation/skills/to-tickets/campaigns) |

The [source packets](../research/skill-pack-composition/sources/),
[per-skill evaluation evidence](../validation/skills/) and their
[remaining synthesis references](../synthesis/README.md) are still available
locally. Use [ADR applicability](../adr/README.md) when an older decision
matters to current work.
