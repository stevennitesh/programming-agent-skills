# Visual atlas

Use [atlas.py](../scripts/atlas.py) for the self-contained HTML report.
Its subcommand help gives exact syntax. The helper validates ownership,
source identities and relationships, renders the report and reads back guarded
writes. Never hand-edit generated HTML or embedded state.

## Map

Keep the active report at `.tmp/audit-codebase/<run-id>/report.html` inside
the repository. Use a new run for a new map or an older report format.
The current report and state use format 6 and manifests use version 1.
For an existing current-format atlas, [inspect it first](maintenance.md#inspect-the-relevant-work).

Prepare the map with an unused report path. This example runs from the repository root.

```text
python <atlas.py> prepare-map --repo-root . --report .tmp/audit-codebase/review-1/report.html
```

Edit the returned `map.json` beside the report. Keep its inventory identity.
The initial single owner is provisional. Give the map a title and name each
system. For each subsystem supply its ID, system, name, purpose and owned paths.
Group by runtime or domain responsibility. Add authority, callers, interfaces,
dependencies with evidence and ways to test the boundary where useful.

Assign every tracked path to one subsystem or give an evidenced exclusion.
Give shared infrastructure one structural owner and name its consumers.
Review exclusions against the requested scope. Explain inaccessible inputs
or relevant untracked work outside the map.

Publish the completed draft using its actual path.

```text
python <atlas.py> render-report --repo-root . --report .tmp/audit-codebase/review-1/report.html --manifest .tmp/audit-codebase/review-1/map.json
```

[Check and preview](maintenance.md#check-and-preview-the-report) the map.
Show what was mapped and what has actually been inspected. For a guided
choice, [hand back](../SKILL.md#finish-the-requested-scope). When the user
already selected a scope, continue with the [audit packet](audit-packet.md).

## Analyze one selected candidate

[Prepare the analysis](workflow.md#prepare-the-selected-stage) before relying
on current source. Revalidate all affected owners, including any additional
proof inputs. Compare only materially different options. Use
[codebase-design](../../codebase-design/SKILL.md) for an unresolved ownership
or migration choice and [prototype](../../prototype/SKILL.md) for a needed
new observation.

Record the conclusion in the prepared packet and publish with `analyze-candidate`.

| Result | Evidence |
| --- | --- |
| `analyzed` | Supported recommendation and proof, with material tradeoffs and limits. |
| `disproved` | Current evidence that rules out the proposal. |
| `blocked` | The exact missing decision or observation in a nonempty `question`. |

Omit `question` or leave it empty for the other results. Continue through
implementation only when authorized and [record outcomes separately](maintenance.md#record-fixes-and-delivery).

If a visual helps, add `comparison` to the candidate or analysis with
`caption`, `before` and `after`. Each side has `nodes` with `id` and `label`,
and `edges` with `from`, `to` and `label`. Show the proposed change in
responsibility or data flow. The helper renders escaped SVG and rejects
raw HTML or scripts. An analysis comparison refines the candidate's diagram.

## Source identity and publication

A new map requires an unconflicted index. Scoped packets check conflicts
only on their selected paths. Inventory binds index modes and object IDs,
working content, executable bits and materialization. Staged changes can
invalidate evidence even if working bytes are restored.

- Missing tracked files retain their index entry and absence. Symlinks bind
  the link target without following it.
- Gitlinks bind the recorded commit and any initialized checkout and tracked
  content. Checkouts must resolve beneath the repository root. An unexpected
  regular file binds its bytes and executable bits. Empty deinitialized
  directories are supported. Populated ones without checkout metadata are
  rejected. The helper does not initialize dependencies or restore files.
  Disclose any behavior you could not inspect.

If a write fails or its result is uncertain, inspect the report before retrying.
Preserve source guards, the report digest, the writer lock and readback.
Use a new `--output` filename for another draft. Archive copies require
separate authority and serve only for viewing or history.
