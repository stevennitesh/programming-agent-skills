# Delivery endpoints

## Keep the PR open

When the user reserves the merge decision, leave the PR open. Do not merge,
enable auto-merge, enter a merge queue or delegate those actions. This also
applies to an update that must leave the PR unmerged.

Check for existing automation before each action that could let the PR merge,
including a push or change from draft to ready. Disable auto-merge or remove
a queue entry only when authorized. Verify and report the result. If you
cannot prevent an automatic merge within scope, explain the blocker before
taking the triggering action. Other people may still merge independently.

## Prepare for the human to merge

Complete the requested repairs, verification, publication and review.
Refresh the live base, head, open and draft state, checks, reviews,
mergeability and automation state at handoff.

- **Ready for human merge** requires the requested conditions to pass on
  the identified version. Confirm the PR is open, ready for review, outside
  the merge queue and free of auto-merge.
- **Waiting for required approval** applies when only an identified human
  approval remains.
- **Blocked** means another condition remains unsatisfied. Explain what
  you tried and what is needed.

If the PR was already merged or closed, report the observed result.
Release any owned watches through [PR monitoring](pr-monitoring.md).

## Complete requested work after merge

Start from the verified merged revision and current target. A squash or
rebase can change commit identities. If the target advanced, distinguish
the delivered revision from the one used for each subsequent step.

- Use [Git cleanup](../../git-cleanup/SKILL.md) for requested synchronization
  or branch and worktree cleanup. Verify the intended local branch against
  its remote target and check the resulting refs and worktrees.
- For installation, follow repository instructions using the requested
  revision or an authorized revision containing the change. Verify the
  installed version or contents on the intended host.

Respect dependencies and the requested order. Report each result separately,
including any step that remains blocked.
