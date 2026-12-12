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

- Lead with coverage and a keyboard-accessible dependency map. Keep large
  maps independently scrollable and node labels legible.
- Count current inspected and inapplicable dimensions over six per mapped
  subsystem. Keep changed evidence and original gap assessments out of the
  numerator. Show gap decisions and verified fixes separately.
- Arrows run from a subsystem to its dependency. Check both directions in
  the selection panel, including cycles and subsystems with no connections.
- Distinguish audited, unaudited and changed subsystems. For each of the six
  dimensions show complete, inapplicable, missing evidence and uninspected
  coverage. Keep defect, opportunity, retained complexity and gap counts separate.
- Make subsystem, finding and candidate cards searchable. Show partial coverage
  and related work. Link proposals to their findings and show direction,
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

Check layout, keyboard navigation, filtering, links, disclosure and copy
controls on representative reports. Record what was actually observed using
the [preview procedure](maintenance.md#check-and-preview-the-report).
