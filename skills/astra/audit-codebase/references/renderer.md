# Atlas renderer

Use when changing the generated report or testing its presentation.
For routine content updates use [check and preview](maintenance.md#check-and-preview-the-report).

[atlas.py](../scripts/atlas.py) embeds the adjacent [stylesheet](../scripts/atlas.css)
and [interaction code](../scripts/atlas.js) at render time. Keep all three
together when testing the helper. Only the resulting HTML is needed for viewing.

Keep the report self-contained and offline. Store immutable source snapshots
and evidence by content ID in the embedded state. Render deterministically,
escape user content and avoid external assets or network requests. Local
JavaScript may navigate, filter, reveal history and copy selections. It must
never execute commands or mutate audit records.

## Make decisions easy to find

- Lead with progress and the next action. Count each mapped subsystem with an
  audit once, even when inputs change. Show partial coverage and measure
  freshness against audited subsystems only. Keep the keyboard-accessible
  dependency map in its own view.
- Count current defects and opportunities once at discovery. Show affected
  subsystems separately, including owners that have never been audited.
  Keep deferred work in the total. Separate verification from delivery.
  Changed proof needs rechecking and retains its earlier verification history.
- In the sortable subsystem table, expand the selected row to show the
  evidence behind its counts. Keep activity in recorded order, newest first.
  Distinguish a file matching a fix snapshot from a later change. File
  overlap alone cannot establish why it changed.
- Count current inspected and inapplicable dimensions over six per mapped
  subsystem. Keep changed evidence and original gap assessments out of the
  numerator. Show gap decisions and verified fixes separately.
- Arrows run from a subsystem to its dependency. Check both directions in
  the selection panel, including cycles and subsystems with no connections.
- Distinguish audited, unaudited and changed subsystems. For each of the six
  dimensions show complete, inapplicable, missing evidence and uninspected
  coverage. Keep defect, opportunity, retained complexity and gap counts separate.
- Make subsystems, findings and proposed fixes searchable. Link proposals
  to their findings and show direction,
  affected scope, strength and any material risks, proof or analysis.
- Keep IDs, state and copyable audit, analysis and inspection commands visible.
  Collapse long details, provenance, exclusions and history. Opening a card
  should leave adjacent cards compact. Follow links through filters and closed
  disclosures to reveal their destinations.
- Show prior evidence when audit or analysis inputs change. Distinguish
  verified fixes, deferred work, unresolved gaps and requested delivery.
  Neither strength nor freshness establishes completion.

Use blue for inspection or analysis, green for verified fixes or closed gaps,
amber for changed inputs or unresolved questions, red for open defects or
failed checks and neutral colors elsewhere. Pair color with text.

Check layout, sorting, keyboard navigation, filtering, links, disclosure and
copy controls on representative reports. Confirm that each queue matches its
count and that copied fix requests select only open findings discovered in
the chosen subsystem. Record what was actually observed using
the [preview procedure](maintenance.md#check-and-preview-the-report).
