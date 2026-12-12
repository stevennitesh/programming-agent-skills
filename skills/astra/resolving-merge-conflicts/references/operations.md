# Operation details

## No-commit and empty replays

Recover the original options and requested stopping point from Git state
and task context. If commit authority is unclear, leave the operation intact.

- **Merge with `--no-commit`.** Leave the resolved index prepared.
  `git merge --continue` creates the merge commit.
- **Cherry-pick or revert with `-n` or `--no-commit`.** After a conflict,
  `--continue` can refuse staged changes or create a commit despite saved
  options. Preserve the index and remaining sequence unless the method is
  verified to honor the requested outcome on the installed Git version.
  Report outstanding items. Do not experiment on the user's sequence.
- **Empty replay.** Compare the intended change with the target. Distinguish
  a change already present, an intentionally empty commit and a change lost
  during resolution. Apply the configured empty-change policy only after
  accounting for the difference. Never skip or edit the remaining sequence
  just to advance it.

## Object roles and continuation

Use these roles for ordinary three-way conflicts. The last column applies
only when finishing the operation with commits is authorized.

| Operation | Stage 1 | Stage 2 (`ours`) | Stage 3 (`theirs`) | Continue |
| --- | --- | --- | --- | --- |
| Merge | Merge base, possibly synthesized | Current target | Merged side | `git merge --continue` |
| Rebase | Parent of replayed commit | Target with prior replays | Commit being replayed | `git rebase --continue` |
| Cherry-pick | Selected parent or mainline | Current target | Selected commit | `git cherry-pick --continue` |
| Revert | Selected commit | Current target | Selected parent or mainline | `git revert --continue` |

For an unmerged index without an identifiable operation, inspect the objects
and their origin. There is no continuation to infer. For root commits, merge
commits, reconstructed merges or unusual backends, verify which stages exist
and what they contain before choosing a side.

Preserve selected commits, mainline, messages and options. A plain commit
cannot substitute for replay continuation. If the original series includes
merges, inspect changes introduced by their resolutions. A patch comparison
such as `git range-diff` can miss them. Check the final behavior directly.

## Special conflicts

| Condition | What to check |
| --- | --- |
| Add, delete, rename or directory/file collision | Some stages may be absent. Inspect all affected paths, names, case, imports and registrations. Keep compatibility paths only for required consumers. |
| Generated file or lockfile | Resolve the source or dependency declarations first. Regenerate with project tools and check for unintended version changes or churn. |
| Attributes, filters or line endings | Compare stored and working copies under existing normalization rules. Preserve repository attributes and global settings. |
| Binary, executable or symlink | Verify the chosen object, mode and usable result. |
| Submodule | Verify the intended gitlink commit and history independently of the nested checkout. Fetch or change the submodule only within scope. |
| `rerere`, merge driver or mergetool | Review the result even if already staged. If authorized to forget an incorrect recorded resolution, limit `git rerere forget <pathspec>` to matching current conflicts. Resolve those paths again and preserve unrelated records. |
| Autostash restoration | The original merge or rebase may have finished. Inspect the index, worktree and stash. Preserve recoverable data, avoid repeating a finished operation and handle restoration conflicts only within scope. |

## Example of a combined contract

One change replaces `total` with `amount_cents`. The other adds currency.
Checking only that the display renders `USD 123` would pass with the obsolete
field. Check that the invoice exposes `amount_cents` and `currency`, omits
`total` and still renders `USD 123` through the ordinary display caller.

## Recovery

After an editor, hook or signing failure, check whether Git advanced before
retrying. Repair local tooling within scope. Preserve messages, hooks and
signing requirements.

Before abort, skip, quit, reset, stash changes, or changes to strategy,
mainline or history, identify what would be retained or lost. Proceed only
when that consequence is authorized. Otherwise explain the decision needed.
