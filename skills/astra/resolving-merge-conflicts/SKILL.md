---
name: resolving-merge-conflicts
description: Inspect or resolve conflicts in an active Git merge, rebase, cherry-pick, revert or unmerged index. Exclude starting an integration and diagnosing failures after a completed merge.
---

# Resolving merge conflicts

## Decide where to stop

In the intended worktree, compare Git status, operation metadata and
unmerged entries (`git ls-files -u`). Ask Git for metadata paths in linked
worktrees. A staged resolution can still await continuation, and
`REBASE_HEAD` can survive completion. If neither an active operation
nor unmerged entries remain, report the state and stop.

| Request | Stopping point |
| --- | --- |
| Inspect, explain or review | Report findings without changing files or Git state. |
| Resolve without staging | Edit the requested files. Leave the index untouched and report any entries Git still marks unmerged. |
| Resolve only | Stage the resolution without committing or continuing. |
| Preserve no-commit behavior | Keep the resolution prepared. Check [no-commit safeguards](references/operations.md#no-commit-and-empty-replays) before proceeding. Continuation can create a commit despite saved options. |
| Finish the active operation | Resolve, stage and use its native continuation within the original options and repository policy. |

Before writing, confirm exclusive control and identify unrelated staged,
unstaged and untracked work. Recheck after unexpected changes.

## Resolve the intended behavior

Use [object roles and continuation](references/operations.md#object-roles-and-continuation)
to identify the commits behind each side. Compare both changes with the
base. Preserve compatible intent, honor deliberate removals and reconcile
affected callers. Ask only when a consequential choice remains unsettled
by the requirements and source history.

Review automatic resolutions too. For path or mode changes, generated
files, filters, submodules, reused resolutions or restored local changes, see
[special conflicts](references/operations.md#special-conflicts).

## Verify and finish

Stage only the requested resolution changes. Check the lines being delivered
for stray markers, allowing intentional examples and fixtures. For a
[changed contract](references/operations.md#example-of-a-combined-contract),
exercise the producer and consumer together with a check that would catch
a plausible wrong resolution.

Before continuing, confirm that no unmerged entries remain. Inspect the
staged diff and verify the staged content if the worktree differs. If
continuation would absorb unrelated work or Git refuses to proceed because
of it, preserve that work and report the blocker.

For an [empty replay](references/operations.md#no-commit-and-empty-replays),
account for the missing change first. When asked to finish, continue through
subsequent conflicts, refreshing state at each stop. Respect intentional
pauses. For failures, abort, skip or other recovery choices, see
[recovery](references/operations.md#recovery).

Scale intermediate checks to risk and per-commit policy. Run required checks
on the final result. Repair resolution errors and repeat affected checks.

Recheck status, index and operation state. Report the stopping point,
resulting revision if any, key choices, verification, preserved unrelated work
and remaining blockers.
