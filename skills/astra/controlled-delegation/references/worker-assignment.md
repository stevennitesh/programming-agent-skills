# Worker assignment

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
