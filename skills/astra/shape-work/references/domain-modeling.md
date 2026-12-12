# Domain meaning and decision records

Use for a disputed term, a change in meaning or a settled decision worth
recording. A direct request can end here without a feature interview,
specification or tickets.

## Identify what governs the decision

Follow the project's domain guidance and accepted decisions. Compare them
with the request and the behavior shown by code or tests. If they disagree,
explain the consequence. Implementation alone cannot settle intended meaning.

Reuse a settled choice. Ask only about contradictions or missing decisions
that would change the result. Use [codebase-design](../../codebase-design/SKILL.md)
when the technical choice itself is still open.

## Clarify a term through behavior

Find a case where the competing definitions give different answers. For
example, an import can finish processing every row while rejecting some.
Does “complete” mean processing ended, every row was accepted, or the user
can safely start the next step? Check which actions depend on the answer.

Keep the project's terms consistent within each context. Preserve distinct
meanings across contexts when responsibilities differ, even in the same
codebase. State the rules, relationships and permitted transitions needed
to apply a definition. Prefer a short example or state table when clearer.

## Capture a consequential choice

Use an architecture decision record (ADR) when the rationale will matter
later, such as a tradeoff that is costly to reverse. Routine terminology
can stay in its current definition.

Record the context, decision, reasons, consequences and where the choice
applies. Include alternatives only when they explain the choice. Distinguish
a proposal from an accepted constraint. Avoid making incidental details
permanent.

## Return or update

For analysis alone, explain the recommended meaning, where it belongs and
what remains unresolved. Before changing meaning that active work or prior
verification depends on, use [Active delivery revisions](active-delivery-revisions.md).
For contradictions or superseded decisions, use
[Document reconciliation](document-reconciliation.md). For a requested
update, follow the saving guidance in [Durable decisions](durable-decisions.md).
