# Atlas maintenance

## Inspect the relevant work

The dashboard separates progress from evidence freshness. Use the subsystem
table for the audit, findings discovered there and findings affecting it.
The next action highlights the most recently audited subsystem with pending
findings, then the next unaudited subsystem in map order. Audit history links
to the recorded evidence. Verification history distinguishes fixes from Git
and deployment events.

When the user submits a copied fix request, check its run, subsystem and
finding IDs against current evidence. Skip resolved or deferred findings,
report changed scope and verify the authorized repairs. Opening the report
or copying a command grants no authority to act.

Use [atlas.py](../scripts/atlas.py) with `status` for IDs and counts. Select a
subsystem, candidate or finding with `inspect` for evidence. Both observe
current source without writing the report. Use `refresh` to publish updated
observations when authorized. A copied inspection command selects the run and
stable ID for review. Explain what changed, prior outcomes and any need for
reassessment. Implementation requires separate authority.

```text
python <atlas.py> status --repo-root <repo> --report <report.html> --gaps
python <atlas.py> status --repo-root <repo> --report <report.html> --outstanding
python <atlas.py> inspect --repo-root <repo> --report <report.html> --candidate <id> --history
python <atlas.py> inspect --repo-root <repo> --report <report.html> --subsystem <id>
python <atlas.py> status --repo-root <repo> --report <report.html> --changed-path <path>
```

If a trusted format 6 report needs the current renderer, use
`rebuild-view --repo-root <repo> --report <report.html>` when writes are
allowed. It validates the embedded state and regenerates HTML while preserving
records, history and saved observations. [Check the result](#check-and-preview-the-report).
For older formats, [start a new map](atlas.md#map).

### Account for the requested scope

- For a whole-repository audit, compare `summary.mapped_subsystems` with
  `summary.current_audits`. A fresh audit can be partial. Check
  `summary.coverage` by dimension and inspect owners with missing or changed
  coverage. Review exclusions and `map_drift` for newly tracked or removed
  paths. [Reconcile ownership](#reconcile-reviewed-ownership-changes) as needed.
- Check `--gaps` for remaining questions and [gap decisions](workflow.md#record-evidence-gap-decisions).
  Use `--outstanding` for unfinished work and pending delivery, including
  historical targets. `--history` includes prior revisions and ownership changes.
- Follow each result's more-record indicator with `--offset` and `--limit`
  (default 20, maximum 100). Use unfiltered `inspect --full` for complete
  retained state, including original exclusions when needed.

### Trace changes and proof

Wrappers should read public responses (`response_version: 2`) and preserve
command failures and error output before parsing success fields.

Changed-path filters select records bound to that path or directory. Inspect the
returned audit, analysis, and outcome source changes to establish what changed.
Path and subsystem selections include owners with no findings or candidates.
Finding inspection returns the originating audit packet and current observations,
including retained systemic findings. Assess verification of the fix separately.
Applicable finding-level proof inputs also make their candidate selectable.
Outcome evidence shows recent records. Use history for older detail.

Selected inspection bounds source paths separately with `--source-limit` (default
20) and `--source-offset`. An explicit source limit also controls subsystem
matching and changed-path observations; when omitted, those observations retain
their existing `--limit` bound. Source packets retain their digest and path totals;
`--include-fingerprints` adds the matching fingerprint page when those values are
needed. An unchanged prior packet says nothing about newly added code.

Read `current_completion` and `current_proof_freshness` for the evaluated work
state. Current proof freshness is `fresh` for sufficient current verification,
`changed` when that verification changed, and empty when there is no sufficient
current proof. `current_proof_outcome_ids` identifies the applicable decisions;
the helper considers implementation/reopen epochs, candidate membership, and
linked finding proof. `historical_outcome_freshness` and `historical_outcome_ids`
describe retained outcomes outside that proof. A changed historical receipt can
coexist with verified current work; neither the last verified event nor aggregate
historical freshness alone establishes current completion.

## Reconcile reviewed ownership changes

Use `reconcile-map` for additions, deletions, moves, splits, or merges. It retains
original audits, analyses, findings, source identities, and history; it does not
reset the run or transfer an old audit's coverage to a new owner.

Prepare a UTF-8 JSON manifest with `expected_report_sha256` from the inspected
report's `report_sha256` and `observation_identity` from current `inventory`.
Supply only reviewed changes. Use `--validate-only` to check before publishing.

```text
python <atlas.py> reconcile-map --repo-root <repo> --report <report.html> --manifest <changes.json>
```

```json
{
  "version": 1,
  "expected_report_sha256": "<current report digest>",
  "observation_identity": {
    "commit": "<inventory commit>",
    "tree": "<inventory tree>",
    "tracked_content_sha256": "<inventory digest>"
  },
  "ownership_changes": [
    {"path": "src/new.py", "owner": "validation", "reason": "New validation entry."},
    {"path": "src/removed.py", "owner": null, "reason": "Module removed."}
  ],
  "subsystems": [
    {"id": "validation", "dependencies": []}
  ]
}
```

`ownership_changes` moves each exact path to its named current owner; `null`
detaches a removed path or explicitly excludes a still-tracked path with its
reason. `subsystems` contains partial structural patches keyed by existing IDs;
a new ID needs a complete subsystem definition. Optional `systems`, `excluded`,
`title`, `coverage`, and `evidence_limits` replace those map fields. Full resulting
ownership must cover every tracked path exactly once or explicitly exclude it.
Remove or narrow a directory exclusion explicitly before assigning a path within it.

For a retired subsystem, add
`retirements: [{"id": "old", "replacement_ids": ["new"], "reason": "Reviewed boundary change."}]`.
Use multiple replacements for a split, a common replacement for a merge, or an
empty list for removed behavior. Patch current dependencies and ownership in the
same operation. Retired IDs stay reserved, original records remain inspectable,
and affected scopes resolve through their declared replacements. New owners start
mapped; retained audits whose ownership changed are marked changed until the
relevant scope is reassessed.
Changes to ownership, purpose, authority, callers, dependencies, interfaces, and
proof seams also affect freshness when source bytes stay unchanged. Inspection
and the report list changed structural fields separately from changed paths.
Re-analysis binds the current candidate scope; renewing the originating audit
requires reassessing that audit scope. Existing history supplies the structural
baseline, preserving the original evidence and source identities.

## Record fixes and delivery

For authorized fixes, implement and verify the selected work. To reuse command
evidence, [capture or carry a check](workflow.md#capture-or-carry-a-check).
[Prepare the outcomes](workflow.md#prepare-the-selected-stage) and publish
them together with `record-outcome`. Keep the original diagnosis and analysis
intact. Each event has a unique `id`, a `target`
of `{"kind": "candidate" | "finding", "id": "<stable id>"}`, a `type`, a
`summary`, and nonempty `evidence`. Events append; corrections use a later event.

| Type | Additional fields and meaning |
| --- | --- |
| `implemented` | Current `source_identity`; work changed, verification still needed. |
| `verified` | Current `source_identity`; evidence supports the stated fix. |
| `deferred` | Evidence and reason for leaving the work deferred; no verification claim. |
| `reopened` | Evidence for reopening work; begins a new work epoch. |
| `committed` | `reference`: full Git commit ID; records delivery, not fix verification. |
| `deployed` | `destination` and `reference`: deployed version or evidence reference. |

Keep the prepared `paths`, `sha256` and `fingerprints`. Implemented and verified packets must
cover current mapped ownership in the target's affected scope, plus any relevant
external proof inputs. A candidate's scope includes additions established by its
analysis and every finding bound by a group event; it resolves retired owners
through their replacements. Added ownership marks prior observations changed
until new evidence covers it. Judge what the bound evidence establishes.
Commit and deployment events only record the cited work.

```json
{
  "version": 1,
  "expected_report_sha256": "<current report digest>",
  "events": [{
    "id": "validation-fix-verified",
    "target": {"kind": "candidate", "id": "validation-fix"},
    "type": "verified",
    "summary": "Both entry paths reject invalid identities.",
    "evidence": ["Focused caller checks passed against the recorded source."],
    "source_identity": {"paths": ["src/validation.py"], "sha256": "<source digest>", "fingerprints": {"src/validation.py": "<path digest>"}}
  }],
  "delivery_requirements": [{
    "target": {"kind": "candidate", "id": "validation-fix"},
    "commit": true,
    "deployments": ["local install"],
    "reason": "User requested commit and installation."
  }]
}
```

Include delivery requirements only for requested effects. They replace expectations
for that target while retaining the previous record in history. A requirements-only
manifest is allowed. Pending delivery remains visible alongside verified or
deferred work; neither commit nor deployment implies the fix was verified.

Candidate events bind the finding IDs present when recorded. They also apply to
those findings, including historical IDs. A later finding added to the candidate
does not inherit old verification. Record narrower finding outcomes for partial
completion; verify the candidate as a group only when the evidence covers that group.
The helper captures finding content and candidate analysis in receipts and verified
outcomes. Revising a claim, recommendation, or required proof changes verification
even when source files stay unchanged; display-only edits do not. Run a relevant
check for the revised contract. Narrow finding proof stays useful, but old proof
cannot complete a revised candidate analysis. Candidate checks and outcome packets
include proof inputs already declared in its analysis.
Changed verification inputs require inspection, while an original audit changed by
its verified fix remains historical evidence. Reimplementation or reopening starts
a new epoch, including narrower work on a bound finding, so old group delivery
records cannot complete the renewed work. Group verification reflects the current
finding outcomes and must collectively cover the candidate's analyzed scope.

## Check and preview the report

After publication, run `check-report`. This read-only check validates canonical
state, relationships, anchors, IDs and copyable selections. Review changed
records and ownership separately. A valid report can contain stale evidence
or map drift.

Try the host's supported HTML preview once. Check changed content, links and
selections visually. For renderer changes also [check layout and interactions](renderer.md)
at useful widths. A queued or opened tab alone leaves the preview pending.
If preview is unavailable, record the limitation. Avoid improvised servers
and repeated tab recovery.

Record observations directly without preparing a preview manifest:

```text
python <atlas.py> record-preview --repo-root <repo> --report <report.html> --environment <host> --capability html-preview --unavailable --reason "Host cannot render local HTML" --evidence "Supported preview operation reported unavailable."
python <atlas.py> record-preview --repo-root <repo> --report <report.html> --environment <host> --capability html-preview --pending --reason "Preview request accepted; rendering unobserved" --evidence "Supported preview operation queued the tab."
python <atlas.py> record-preview --repo-root <repo> --report <report.html> --environment <host> --capability html-preview --verified --viewed-report-sha256 <actually-viewed-digest> --reason "Changed reading path checked" --evidence "Inspected titles, links, and selections on the viewed revision."
```

The helper fills the version and current publication guard. Verified observations
require the actual viewed revision; capturing a digest after a different revision
was viewed does not establish visual proof. The command records observations; the
host owns opening and inspecting the preview. `record-preview` also accepts the
usual guard fields plus `preview` with `environment`, `capability`, `state`,
`reason`, and nonempty `evidence`. Use `state: "unavailable"` for a host limitation;
use `state: "pending"` for an accepted request whose rendering remains unobserved.
Neither state takes a viewed-report digest or establishes visual proof.
Identical records for the same environment/capability are no-ops. Reconsider when
the host or capability changes, rather than repeating the same blocked check.
Use `state: "verified"` with `report_sha256` naming the actual viewed revision.
The record names that revision before metadata publication; it does not claim
every later report was visually checked. Prior capability observations remain in
history when replaced. Repeated mentions are not attempt counts.

## Edit presentation without another audit

```text
python <atlas.py> edit-presentation --repo-root <repo> --report <report.html> --kind candidate --id <id> --title "Clearer display title"
python <atlas.py> edit-presentation --repo-root <repo> --report <report.html> --kind candidate --id <id> --clear
```

Kinds are `candidate`, `finding`, and `subsystem`. Display labels live separately
from the original records. Their IDs, evidence, analysis, source identities,
outcomes, and selection commands remain intact; a small presentation event records
the edit. Inspection includes the original and displayed title. Repeating an edit
is a no-op; clearing restores the original label. This operation does not change
diagnosis, scope, classification, or strength. Such judgment changes belong in an
audit or analysis. Source observations still reflect real changes.
