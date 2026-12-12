---
name: git-cleanup
description: Assess and organize existing Git branches and worktrees. Retire authorized candidates and integrate worthwhile changes when requested. Exclude routine commits and pushes, active coordination and conflict resolution.
---

# Git cleanup

Use only when requested. An assessment alone stays read-only, including
remote checks. Carry out authorized cleanup without asking again. If the
user approves an earlier recommendation, recheck those candidates and
stay within the approved local and remote scope. Cleanup alone grants no
authority to discard unique work, rewrite history, publish or close PRs.

## Decide what can go

For a named branch, check its refs, destination, dependencies and checkouts.
For a broader inventory, cover the requested branches and worktrees.

- Confirm the repository, remotes, target and candidate commit IDs. Assess
  differing local and remote tips separately. Check live remote state when
  relevant and disclose freshness limits. Fetch as needed for authorized
  changes.
- Check for open PRs and workflows that still depend on the branch. Even
  after its own PR merges, a branch can remain the base of another PR.
- For each checkout considered for removal, identify its exact path, HEAD,
  writer and any unfinished Git operation. Assess detached commits even
  without a branch. Inspect staged, unstaged, untracked and relevant ignored
  contents, including local data and investigation notes. Confirm what an
  archive would actually preserve.

For rewritten history, inconclusive ancestry or distinct work, use
[Integration evidence](references/integration-evidence.md). Age, a missing
upstream or a closed PR alone cannot establish integration.

| Decision | When it applies |
| --- | --- |
| Retire | The work is integrated or demonstrably superseded. Remaining contents are disposable and nothing still depends on the candidate. |
| Retain | Protect active or shared checkouts, unfinished operations, unique work, dependencies and requested history or alternatives. |
| Integrate | The user wants useful changes carried forward and they still fit the target. Verify them before considering retirement. |
| Investigate | Evidence is missing, contents are inaccessible or ownership is unclear. Keep the candidate, name the gap and continue with independent work. |

## Integrate only when requested

Select changes against current requirements and dependencies. Use
[change-review](../change-review/SKILL.md) when technical review is needed,
[codebase-design](../codebase-design/SKILL.md) for unresolved reuse or ownership,
and [Refresh an existing PR](../pr-delivery/references/refresh-existing-pr.md)
for an authorized base update. If an operation conflicts, use
[resolving-merge-conflicts](../resolving-merge-conflicts/SKILL.md).

Verify the combined behavior at the intended destination before retiring
the source. Leave requested publication and delivery to
[pr-delivery](../pr-delivery/SKILL.md).

## Apply authorized changes

Recheck source and destination IDs, dependencies, checkout contents and
write ownership immediately before acting. Reassess anything that changed.

- Release checked-out branches before deletion. Preserve primary and shared
  checkouts. Switch a task-owned checkout to the verified target only when
  unrelated work stays intact. Never stash, reset or commit unrelated work
  to enable cleanup.
- Remove or archive managed worktrees through their lifecycle owner.
  [Parallel implement](../parallel-implement/SKILL.md) retains control of
  its lanes and their integration and cleanup requirements.
- Guard ref deletion with the exact observed object ID. If the operation
  lacks that guard, establish exclusive control or retain the ref. Never
  bypass a failed guard with force.
- For requested synchronization, update the intended local branch against
  its verified remote target. Preserve local commits and unrelated changes.
  Reconcile divergence only within scope.

## Verify the result

Check both Git registration and the original path after worktree removal.
Preserve and report unexpected files or a replacement checkout. If either
check fails, report what remains uncertain. After an ambiguous result or
interruption, inspect what happened before retrying.

Read back affected local and remote refs, PRs and working-tree status.
Verify synchronization by commit identity and divergence. Summarize what
changed and what remains, distinguishing local results from verified remote
effects. For a broad inventory, group candidates by decision and explain
what needs to stay.
