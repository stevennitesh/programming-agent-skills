# Refresh an existing PR

Before replaying commits, establish whether the goal still matters and
whether the implementation fits the current base.

## Compare the original change with current behavior

Identify the author, PR, base and source repositories, branches, observed
head, checks and reviews. Use the description, accepted requirements,
commits, feedback and complete diff to establish intent.

For assessment alone, use available read-only evidence and return the
recommendation without updating refs or changing the PR. For an authorized
refresh, inspect local work and who owns it. Isolate the work if needed.
Fetch the actual base and PR head and record both revisions and their common
ancestor.

Compare the original change with what landed on the base since divergence.
Look for replacement work, changed APIs or schemas, new dependencies and
deliberately retired behavior. Inspect related PRs when they could affect
the decision. A conflict-free replay can still restore obsolete behavior.

## Decide what should happen

- **Refresh** when the goal remains useful and the approach fits.
- **Rework** when the goal survives but the approach no longer fits.
  Identify the smallest useful revision. Continue within scope or explain
  the decision needed before changing the implementation.
- **Recommend retirement** when evidence shows the work is obsolete or
  superseded. Explain why. Closing the PR or removing its branch requires
  separate authority.

Use [codebase-design](../../codebase-design/SKILL.md) for unresolved ownership
or integration decisions and [Git cleanup](../../git-cleanup/SKILL.md) for
requested branch or worktree cleanup.

## Verify an authorized update

Preserve a recoverable pre-update tip. Merge or rebase against the actual
base using the authorized method. For active conflicts, use
[resolving-merge-conflicts](../../resolving-merge-conflicts/SKILL.md).
Inspect the resulting diff and compare commit series with `git range-diff`
when applicable. Verify the intended behavior on the combined version and
check for restored obsolete behavior or duplicated work.

Publish only when authorized. If an authorized rewrite is necessary, use
a lease tied to the previously observed remote head. On a failed lease,
refresh and reassess the new work. Never force the update unconditionally.

Report the recommendation, relevant base changes, resulting revision,
publication state, verification and remaining decisions. Resume any requested
delivery checks on the updated head. Refresh alone grants no merge authority.
