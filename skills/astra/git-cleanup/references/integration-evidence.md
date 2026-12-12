# Integration evidence

## What reached the destination?

Compare the assessed source tip, relevant common base and target revision.
For a merged PR, confirm the source and destination repositories, base,
accepted head and resulting commit. Check that the result reached the
intended target. Assess later source commits separately.

- **Squash.** Compare the combined change with the squash result. Several
  commits can become one, so individual patch matches can miss the integration.
- **Rebase or cherry-pick.** Compare patches and affected paths. Account for
  conflict resolutions, edits and omissions.
- **Matching trees.** Equal trees establish identical tracked content at those
  revisions. They say nothing about preserved history or local files. If the
  destination also changed independently, explain the remaining differences
  before concluding that the candidate has no unique work.

## What still matters?

Separate historical integration from current intent. A deliberate revert
or replacement can explain why accepted behavior is absent today. Identify
the decision that superseded it before proposing to restore anything.

For mixed work, separate what landed, what became obsolete and what still
adds value. Identify dependencies and any useful experiments or findings
outside the production diff. When integrating, check those changes together
on the current target. Passing tests on the old branch cover only that version.
