# Continue inherited work

Carry forward applicable permissions. Taking responsibility alone cannot
authorize publishing, rewriting history, merging, closing the original PR,
messaging another conversation or discarding work.

Before changing a PR or its branch, use [PR delivery](../../pr-delivery/SKILL.md)
to establish where to stop. If the PR must stay open, check
auto-merge and queue state before any action that could trigger a merge.

For interrupted jobs, follow an active run, verify completed outputs or
investigate a failure. If status is unclear, check the destination before
retrying. Avoid duplicating an operation with an unknown outcome.

## Confirm who can write

Before editing an inherited checkout, confirm its release and that the
previous writer and its mutating processes have stopped. Silence, interruption
or a handoff alone cannot establish release. Follow the owning workflow's
recovery rules for shared resources and active assignments.

If ownership is uncertain, keep that checkout read-only. Continue independent
work in a separate checkout when it has the required inputs and avoids
contested resources. For local-only work, identify the exact transfer or
release needed.

## Continue the work

Honor the requested in-place, stacked or replacement approach. Otherwise
reuse a suitable branch or PR. Preserve recoverable source revisions and
local changes before replacement or rewriting. Before integrating or
superseding the source, recheck it for new contributions and decisions.

Keep behavior that still serves the goal. For an outdated PR, use
[Refresh an existing PR](../../pr-delivery/references/refresh-existing-pr.md).
Use [codebase-design](../../codebase-design/SKILL.md) for unresolved reuse or
replacement decisions and [change-review](../../change-review/SKILL.md) for
technical assessment.

## Preserve contributor credit

Preserve Git authors and co-author trailers. Keep imported commits distinct
from your fixes. Link a replacement PR to its source and identify who
contributed the retained work.

For an authorized squash, collect distinct authors and co-authors from the
included changes. Exclude unrelated commits and parent changes that already
landed. Use verified identities and the host's supported controls. Never
guess addresses or substitute model attribution for human credit.

## Verify and finish

Reproduce the issue or check the affected workflow directly. Reuse evidence
while its inputs and revision still apply. After publishing a replacement
or completing a squash, verify contributor credit on the resulting PR or
commit and report any gaps. Leave authorized cleanup with its lifecycle owner.

Report what changed, what you verified and any remaining limits. Distinguish
local, published and deployed results. For another transfer, prepare a
[continuation handoff](../../writing-for-agents/references/continuation-handoffs.md).
