# Synthesis

The composition contract, relationship map, and per-skill synthesis below describe
the legacy custom pack. For current Astra composition and execution ownership,
start with the [Astra design brief](../astra/design-brief.md) and source skills.
The [methods index](methods/README.md) separates optional source distillation
from the retired composition and deployment procedures. The historical
ownership model and campaign stages below explain the retained records.

Synthesis docs are the decision-and-evidence bench between source discovery
and final skills. They preserve decision-changing source pressure,
current-runtime evidence, ownership collisions, material alternatives,
selected behavior, extraction placement, and validation design.

Runtime skills should compress hard. Synthesis retains the provenance needed
to reconstruct why behavior won without preserving duplicate presentation or
raw chronology. See
[ADR-0007](../adr/0007-synthesis-preserves-exhaustive-research-runtime-skills-compress.md).

Research owns source meaning and evidence. Synthesis owns downstream design
judgment. Runtime remains executable authority.

The general outside-source loop remains optional:

```text
source question
  -> optional facet map
  -> search and verify
  -> extract concepts and techniques
  -> distill source packet
```

A Deploy Campaign performs research only for a decision-relevant gap that
current applicable evidence cannot close.

## Files

| File Or Folder | Role |
| --- | --- |
| [`skill-pack.md`](skill-pack.md) | Legacy marker-bounded composition and epoch-specific acceptance owner |
| [`methods/`](methods/) | Source distillation and historical composition and deployment methods |
| [`skill-context-relationships.md`](skill-context-relationships.md) | Legacy custom-pack context pointers, relationships, and boundary owners |
| [`skills/`](skills/) | One whole-skill synthesis note per skill as coverage expands |

Canonical owner paths are `docs/synthesis/skill-pack.md`,
`docs/synthesis/skills`, and `docs/synthesis/methods/README.md`. This README
routes to those owners without supplying their procedures or decisions.

For one-skill work, `skills/<skill>.md` owns selected behavior and its adjacent
capability, relationship, and scenario claims. The pack synthesis keeps the
frozen integration-side relationship without persisting campaign progress.

## Synthesis Ownership

Give every decision one owner:

| Decision | Owning synthesis |
| --- | --- |
| A skill's outcome, admission, authority, process, outputs, completion, and use of another capability | `skills/<consumer-skill>.md` |
| Exact changes to one skill's runtime, references, helpers, templates, tests, evaluations, and installation surfaces | `skills/<file-owner>.md` |
| A provider capability consumed by another skill | Consumer records required outcome; provider records concrete representation and verification |
| One invocation or Return edge | Participating syntheses own their boundaries; the relationship index records the accepted edge |
| Repo-setting schema and reconciliation behavior | `skills/repo-bootstrap.md` |
| One target repository's literal settings | That repository's approved setup state |

Use **consumer requirement, owner implementation**. A consumer names why and
when it needs a capability, the observable result, and its reaction when
absent. It does not prescribe the provider's implementation. Cross-document
references are contracts, not copies.

Synthesis is design authority only until implemented. Canonical runtime files
remain executable authority; target-repository settings remain instance
authority.

## Legacy campaign extraction

The retired `Run Deploy Campaign on <skill>` request selected one campaign.

```text
Contract Lock
  -> Candidate Lock
  -> conditional Behavioral Proof
  -> Release
```

The four obligations govern reasoning and proof; they are not persisted
semantic lifecycle state. Contract Lock binds intent and current authority.
Candidate Lock freezes exact bytes and completes deterministic and integration
proof before any behavioral dispatch or promotion. Behavioral Proof routes
only wording-dependent claims to the existing conditional evaluation owner and
uses real disposable state for effect claims. Release promotes only the exact
tested candidate after a cheap cut scan.

Exact evidence is reusable only when bytes, claim, task, model, host, protocol,
configuration, tools, authority, environment, rubric, and proof check identity match.
Research, behavioral sampling, pruning, installation, and Git delivery remain
conditional and retain their existing authorities.

## Note Types

Use whole-skill synthesis when source pressure and current-runtime evidence are
strong enough to select a coordinated design. Preserve current authority,
candidate decisions, decision-changing research, material alternatives,
ownership, affected surfaces, and proof design.

Existing synthesis notes are reconciled in place only when their skill enters
the workflow. Do not mass-rewrite them or fabricate historical evidence.
Older source-map synthesis remains historical evidence unless an owning method
promotes it.

## Output

A whole-skill synthesis note should contain:

- orientation, intended behavior, current authority, and hard ownership boundary;
- exact candidate identity and executable definition;
- independent research registry, method classifications, alternatives,
  counterpressure, and professional claim limits;
- one ledger row per semantic behavior unit;
- current, upstream-observed, independently supported, contested,
  pack-specific, unverified, and locally experimental dispositions;
- selected changes with origin, owner, wrong condition, and proof;
- prior-evidence dispositions and exact reusable proof check identities;
- decision trace, rejected and deferred alternatives, affected-surface map,
  and deliberate non-changes;
- proof map separating deterministic, behavioral, real-state, integration, and
  material-cut evidence; and
- remaining research, behavioral, model, host, and transfer gaps.

## Rule

Research may be exhaustive. Synthesis is decision-complete, not
transcript-complete. Runtime is behavior-complete and compact. Validation owns
exact outputs and chronology. After promotion, reconcile synthesis to the
active canonical candidate and remove superseded construction detail without erasing
decision-changing provenance.
