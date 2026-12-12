# Issue tracker: Local Markdown

For tracker-backed work, keep parent and issue files under version control.

## Files and relationships

| Record | Path |
| --- | --- |
| Parent | `<tracker-root>/<feature-slug>/SPEC.md` |
| Issue | `<tracker-root>/<feature-slug>/issues/<NN>-<slug>.md` |

- Link parents and children in both directions. List dependencies under
  `Blocked by:`. Check all dependencies before marking work ready.
- Categories and states use `<mapping>`.
- When claims are required, record the run and actor in `Claimed by:`.

## Changes

During parallel delivery, only the coordinator writes tracker files in
the root integration checkout. Worker copies are read-only snapshots.
The execution workflow owns tracker commits. Publication alone does not
authorize commits.

For authorized publication, create the applicable file. Append comments
under `## Comments`. On authorized closeout, record the required evidence,
apply the configured completion policy and clear only the completing run's
claim, if present.

Reread changed files and affected dependents. Verify content, relationships,
state and claims. Inspect partial results before retrying and report any gaps.
