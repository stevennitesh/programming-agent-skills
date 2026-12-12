---
name: shape-work
description: Explore and challenge a product idea, settle behavior and acceptance, write a specification, clarify domain meaning or record an accepted decision. Exclude architecture selection, routine implementation and general documentation cleanup.
---

# Shape work

Reuse settled decisions. For discussion alone, return conclusions and open
questions without edits. Before revising requirements that tickets, active
assignments or prior verification depend on, coordinate with the execution
owner using [Active delivery revisions](references/active-delivery-revisions.md).

## Choose the requested result

- **Explore an idea.** Establish the problem and what would count as success.
  Check whether existing behavior, a smaller change or removing an unnecessary
  step would solve it. Explain the tradeoff, your recommendation and what
  could change it.
- **Define agreed behavior.** Describe the scope, exclusions and observable
  result. A short recap can suffice. Deliver a specification when requested.
  For written records or decisions spanning sessions, use
  [Durable decisions](references/durable-decisions.md).
- **Clarify or record a decision.** Use
  [Domain meaning and decision records](references/domain-modeling.md) for
  terminology, conflicting definitions or an accepted architecture decision.
  Capture settled rationale without reopening the design.

## Resolve consequential uncertainty

Check the request, earlier decisions and project evidence first. When the
goal is unclear, understand why the user wants a change before proposing
options. Ask when different answers would materially change behavior, scope,
acceptable risk or verification. Explain the consequence and recommend an
option when supported.

For example, if an import fails after saving some rows, what should a retry
do with those rows? Explain how each choice affects duplicates and recovery.
Leave routine implementation choices to the implementer.

Call out material assumptions while the user can still correct them. Keep
unanswered proposals open and continue independent work.

Use [codebase-design](../codebase-design/SKILL.md) for unresolved technical
ownership or architecture and [prototype](../prototype/SKILL.md) when a
new observation is needed to decide.

## Check the agreement

Identify a plausible wrong result that would still fit the wording. Make
the difference observable. For data crossing boundaries, persisted state,
measurements or competing completion criteria, see
[Acceptance meaning](references/acceptance-meaning.md).

For conflicting or replaced guidance, use
[Document reconciliation](references/document-reconciliation.md).
[Context hygiene](../context-hygiene/SKILL.md) owns broader upkeep.

Use [ticketing](../ticketing/SKILL.md) for requested decomposition. Continue
already authorized work within scope. Shaping grants no further implementation,
delegation or publication authority.
