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
| GSD Core comparison (SRC-0003) | [Custom skills](https://github.com/stevennitesh/programming-agent-skills/tree/33d4ea82af546188ed1a559e8c5531413740019c/skills/custom) |
| Parallel Implement research, 2026-07-24, second round | [Skill and ledger at the recorded revision](https://github.com/stevennitesh/programming-agent-skills/tree/94d68e78d8812e9a2ceffd093e729402cac1cff2/skills/custom/parallel-implement) |
| Prototype construction evidence, 2026-07-22 | [Experimental C1](https://github.com/stevennitesh/programming-agent-skills/tree/693983695de2e719c1aeb793785b155e6cc07ee3/skills/experimental/prototype) |

The terms, paths and procedures below describe the retired workflow.

## Pack vocabulary

**Skill pack**

A coordinated set of skills, setup contracts, validators, and reference that produces one engineering operating model.
_Avoid_: prompt collection, script bundle

**Fresh Composition Epoch**

A pack-wide epistemic reset in which prior research, synthesis, validation, and
change conclusions are historical intake until independently rediscovered or
explicitly revalidated. The preserved legacy method lives in
[`fresh-composition-epoch.md`](../../docs/synthesis/methods/fresh-composition-epoch.md).
_Avoid_: clean slate, destructive reset, pack-wide change-control method

**Pack Composition Baseline**

The approved pack-level synthesis of selected capabilities, roles, ownership
boundaries, relationships, exclusions, collisions, gaps, and required
integration proof. It constrains one-skill work without copying its procedure.
_Compatibility alias_: Pack Composition Contract
_Avoid_: skill inventory, route list, change-control charter

**Evidence Catalog**

An index of reusable Evidence Records by the behavior or failure they address,
conditions, evidence class, freshness, limits, and source pointers. It supports
retrieval and never selects skill composition or behavior.
_Compatibility alias_: Research Catalog
_Avoid_: recommendation engine, synthesis index, source dump

**Evidence Record**

A reusable evidence unit describing one behavior or method, the failure it may
prevent, applicability, counterconditions, claim-owning evidence, freshness,
limits, and source pointers.
_Compatibility alias_: Research Card
_Avoid_: adopted behavior, H1 unit, source summary

**Active skill in the legacy pack**

A skill selected by the historical custom composition. Its old installation and
mirror contracts explain that system; the current managed installer deploys only
`skills/astra/`. Custom source is available in Git history.
_Avoid_: custom variant, production experiment

**Experimental skill**

An inactive alternative under `skills/experimental/` that shadows one active skill name while its design is evaluated. It is preserved and hash-tracked, but never routed or installed until explicitly promoted into `skills/custom/`.
_Avoid_: active skill, installed skill, archive

**Target repo**

A repository configured to use the pack for shaping, implementation, triage, review, or maintenance.
_Avoid_: client repo, downstream repo

**Setup surface**

The legacy target-repo contract configured by the custom `$repo-bootstrap`: primer, commands, tracker configuration, label vocabulary, domain routing, engineering contract, and work-state policy.
Compatibility comes from the applicable configuration and owner checks, not one aggregate marker.
_Avoid_: generated docs, bootstrap output

**Agent primer**

The short repo `AGENTS.md` surface that points to commands and owning contracts before a skill acts.
_Avoid_: manual, full contract, router

**Engineering contract**

The target repo's source of engineering taste, shared runtime language, and convergence discipline.
_Avoid_: style guide, copied philosophy

**Local contract slice**

The part of a shared contract a skill must enforce because it directly governs that skill's work.
_Avoid_: duplicated contract

**Delegated implementation handoff**

Plain ticket-specific context sent by a delivery coordinator to one fresh
implementation worker. `$implement` owns its contents and return contract; it
is not a machine-validated execution protocol.
_Avoid_: capsule, assignment schema, planner transcript

**Implementation worker**

The delegated agent that implements one bounded handoff. The coordinator owns
acceptance and delivery; `$implement` owns the worker contract.
_Avoid_: delivery coordinator, change-control owner, reviewer

**Concurrent worker lane**

An isolated exact-base Git worktree for a writer that may overlap another
writer in time. The lane helper owns preparation and cleanup;
`$parallel-implement` owns scheduling and integration.
_Avoid_: worker runtime, scheduler, execution ledger

**Change review candidate**

A caller-selected implementation diff or PR. `$change-review` owns read-only
judgment of the identified content; its formal branch requires one fixed
candidate and returns the terminal decision.
_Avoid_: low-priority review, risk-free review

**High-assurance review candidate**

A fixed code candidate explicitly sent to `$high-assurance-review` for two
fresh whole-candidate reviews and one verified decision. Typical candidates are
an integrated ticket-graph result or an exact PR before merge; neither PR
presence nor risk implicitly selects the route.
_Avoid_: automatic escalation, every risky change

**Supported high-risk trigger**

A supported reachable scenario with concrete material impact. After review is
admitted, it may expand candidate-scoped coverage; it never activates review.
The reviewing skill applies it only to reachable behavior inside the accepted
request and repository contracts.
_Avoid_: hypothetical edge case, risk label, PR route

**Router skill**

An explicit-only skill that returns one next route and leaves downstream work unstarted.
_Avoid_: dispatcher, automatic router

**Skill Change-Control Method**

The controllerless one-skill authoring method owned by
[`deploy-prompts.md`](../../docs/synthesis/methods/deploy-prompts.md). Its ordered
reasoning and proof obligations are not persisted semantic lifecycle state.
_Compatibility aliases_: Deploy Campaign; Contract Lock; Candidate Lock;
Behavioral Proof; Release (for this method stage only)
_Avoid_: mega-prompt, self-chaining prompt, pack-wide method

**Legacy global AGENTS template**

The complete template seeds a missing global `AGENTS.md`; later installs update
only the pack-owned bootstrap section without replacing delegation or personal
rules.
_Avoid_: pack manual, copied route map

## Vocabulary owners

- Fresh Composition Epoch, Pack Composition Baseline, Evidence Catalog, and
  Evidence Record vocabulary belongs to this context and
  [ADR-0014](../../docs/adr/0014-source-native-vocabulary-names-active-pack-concepts.md).
  [ADR-0009](../../docs/adr/0009-fresh-composition-epochs-revalidate-skill-pack-knowledge.md)
  remains the Fresh Composition Epoch decision. The accepted
  `docs/synthesis/skill-pack.md` payload is the legacy Pack Composition
  Baseline owner for that recorded workflow.
- Skill Change-Control Method proof-obligation vocabulary belongs to
  [`deploy-prompts.md`](../../docs/synthesis/methods/deploy-prompts.md) and
  [ADR-0014](../../docs/adr/0014-source-native-vocabulary-names-active-pack-concepts.md).
  [ADR-0010](../../docs/adr/0010-deploy-campaigns-advance-through-proof-gates.md)
  remains the controllerless proof-ordering decision.
- Change review candidate, High-assurance review candidate, and Supported
  high-risk trigger belong to this context and
  [ADR-0016](../../docs/adr/0016-ordinary-and-formal-review-share-one-lean-judgment-owner.md).
  The caller owns activation, each review skill validates its admitted
  candidate, and risk expands only applicable candidate-scoped judgment.
- For authoring agent instructions in this repository, use
  [Astra writing-for-agents](../../skills/astra/writing-for-agents/SKILL.md).
  Its conditional [skill-authoring reference](../../skills/astra/writing-for-agents/references/skill-authoring.md)
  covers discovery and packaging. The custom version is historical.
- Shared engineering judgment previously lived in
  [the archived repository contract](../../.archive/docs/agents/engineering-contract.md).
  Current project constraints belong to `AGENTS.md` and their specific owners;
  specialized workflow vocabulary remains with the skill or decision that defines
  it. Project-specific domain language and decisions remain with routed domain
  records. The archived contract does not govern current work.
- Delegated implementation handoff language and worker evidence Returns belong
  to `$implement` and its disclosed reference. Concurrent-lane preparation and
  cleanup are shared mechanics. Parallel delivery scheduling, concurrency
  qualification, serial landing, recombination, and parent closeout belong to
  `$parallel-implement`. [ADR-0012](../../docs/adr/0012-shared-delegated-execution-separates-delivery-authority-from-executor-transport.md)
- Domain vocabulary belongs to routed `CONTEXT.md` files and ADRs in each target repo.
