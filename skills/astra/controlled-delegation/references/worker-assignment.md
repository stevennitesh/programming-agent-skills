# Worker assignment

## Worker returns

Include these distinctions in the assignment so a worker with a fresh
context knows what to return. Use the host's existing reply or handoff.

| State | What the lead needs |
| --- | --- |
| Complete | The outcome and evidence meeting the agreed checks. |
| Complete with concerns | The finished work, remaining uncertainty and what it could affect. |
| Needs decision | The unresolved choice, its owner and the work it prevents. |
| Blocked | The concrete obstacle, attempted recovery and prerequisite for resuming. |

Include the candidate revision or exact local changes, checks and results,
missing proof, and whether write access was released. Identify any remaining
writers or processes. Missing required verification keeps the task open even
when the edits are finished. A decision request can leave custody with the
worker. Never infer release or acceptance from a state label.

Before accepting, verify the result and resolve material concerns. Resume
only the affected work after a decision or recovery. Follow [Recovery](recovery.md)
when custody or progress is uncertain.

## Migration

Pass along the [design decision](../../codebase-design/SKILL.md), affected
callers and data, compatibility needs and retirement conditions. Verify
existing consumers after migration. Include displaced code, configuration,
tests and guidance in the same assignment. Preserve meaningful regression
coverage. Explain which consumers still need a retained path and when it can
be removed. A direct reference search alone can miss consumers.

## One support slot

The lead controls the optional slot. The brief may instead authorize the
worker to use it within a stated scope and budget. Agree who can dispatch
before either starts support. Reuse suitable help or finish the current
assignment before starting another. Support cannot delegate further.

Give support a question or settled production rule, fixed inputs and an
observable result. Ask for concise findings with sources and limits, or
the full requested artifacts for production work. Advisers recommend.
An author cannot independently review the same work. Follow
[change-review](../../change-review/SKILL.md) for independent review.

Support is read-only by default. Before a helper writes, the current
writer must stop its writes and subprocesses, release the checkout and
transfer exclusive access.
Coordinate any explicitly requested parallel work through its owner.

## Checkpoints and corrections

Use an interim review or decision when it could prevent meaningful rework.
Reuse the existing plan. Preserve accepted product stages while letting
the worker choose implementation phases.

- **Decision needed.** Send the question, evidence and recommendation.
  Continue independent work within scope.
- **Review requested.** Return a stable version and release write access.
  Include evidence for the checkpoint and any earlier integration it affects.
- **Corrections.** Give the worker the findings, exact version and renewed
  write access. Resume the accepted plan without seeking permission again.

Keep routine milestones with the worker. Review the accumulated result
after the final return even when earlier checkpoints passed.
