# Assessment

Use for a single issue, a queue overview or corrections to existing items.
An assessment returns findings. Apply changes only within authorized cleanup.

## Find what changed

For a queue, prioritize items where a decision or action may have changed.
Examples include new reports, conflicting labels, answered questions and
blockers that may have cleared. Explain filters, pagination, sampling and
overlapping counts. Identify unexamined work and distinguish candidates for
investigation from confirmed findings.

For a selected item, compare the request and prior triage with later
discussion, linked work, current state and ownership. Reuse established
facts. Avoid repeating a question or posting the same reply when nothing
relevant has changed. Ask only for missing information that could affect
the decision. Continue with independent items.

Use focused checks when they could change the finding. Recommend deeper
diagnosis or code review when needed. Start it only when authorized.

## Decide what the evidence supports

- **Possible duplicate.** Compare the trigger, affected behavior, version
  and evidence of a shared cause. A similar report after a fix may be a
  regression. Leave uncertain matches open. Before closing a duplicate or
  superseded item, preserve unique requirements and evidence on the surviving
  item and repair dependencies so closure cannot falsely unblock work.
- **Possible completion.** Verify the requested outcome where it matters.
  A fix on the main branch can still be absent from the reporter's release.
  Say which revision, release or installation you checked. For a parent,
  verify required children and the behavior that depends on them together.
- **Readiness or blockers.** Use the [Work-item brief](work-item-brief.md).
  Identify who can act now and what evidence would clear each remaining
  blocker. Preserve active assignments.
- **Directed changes.** Check for policy, dependency and ownership conflicts.
  Distinguish an authorized rejection or administrative closure from verified
  completion.

Age, silence, missing evidence or a failed reproduction alone cannot establish
a reason to close. Leaving an item unchanged can be the right result.

For authorized corrections, use [Tracker publication and repair](tracker-publication.md).
