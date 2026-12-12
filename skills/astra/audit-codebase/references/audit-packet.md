# Audit packet

Before investigating a mapped subsystem, use [atlas.py](../scripts/atlas.py)
to bind the packet to the source you will inspect.

```text
python <atlas.py> prepare-audit --repo-root <repo> --report <report.html> --subsystem <id>
```

The command returns the path to `audit-<id>.json` beside the report.
Keep the generated version, report digest, subsystem ID, source identity and
publication guard. Include every affected owner with `--affected-subsystem`
and additional proof inputs with `--path`. If the scope expands, prepare
a new packet with those inputs and inspect them. See [stage preparation](workflow.md#prepare-the-selected-stage)
for multiple owners, long path lists or a new output name.

Summarize the behavior traced in `source_trace.summary`. For example, these
fields describe a defect and a proposed remedy in the generated packet.

```json
{
  "source_trace": {"summary": "Traced identity validation through both entry paths."},
  "lenses": [{"class": "reliability", "state": "complete", "finding_ids": ["unchecked-entry"]}],
  "findings": [{
    "id": "unchecked-entry", "kind": "defect", "primary_class": "reliability",
    "title": "Alternate entry bypasses identity validation",
    "expectation": "Both entries must reject invalid identities.",
    "scenario": "Invalid identity enters through the alternate caller.",
    "locations": ["src/validation.py:42"],
    "evidence": ["Focused alternate-entry probe accepted the invalid identity."],
    "impact": "Invalid state reaches the write boundary.",
    "affected_scope": ["validation", "delivery"]
  }],
  "candidates": [{
    "id": "centralize-validation", "title": "Enforce validation at the shared write boundary",
    "primary_class": "design", "strength": "strong",
    "finding_ids": ["unchecked-entry"], "direction": "Move the check to the existing write owner."
  }]
}
```

Link each candidate to at least one defect or opportunity. Supply a direction
and strength (`strong`, `worth exploring` or `speculative`). Include risks
and required proof when material. Linked findings supply the evidence and
combined scope. Explicit `affected_scope` can expand that scope.

A finding needs ID, kind, class, title, locations, decisive evidence, impact
and affected scope. Its additional fields depend on the claim.

| Kind | Required detail | Conditional detail |
| --- | --- | --- |
| `defect` | `expectation`, `scenario` | `severity` |
| `opportunity` | No additional required fields | `scenario` and `severity` are not allowed. |
| `retained complexity` | `protected_constraint` | `ceiling`, `revisit_trigger` |
| `gap` | `missing_evidence` | `boundary_reason`, `reentry` |

Text such as `impact`, `scenario`, `missing_evidence`, and `evidence_limits` is a
JSON string. `locations`, `evidence`, `affected_scope`, `proof`, `finding_ids`,
and candidate `risks` and `required_proof` are arrays of nonempty strings.
Required arrays and text must be nonempty. Omit unsupported optional claims.
For an open gap, `boundary_reason` explains the limit and `reentry` states
when to revisit it. A later [gap decision](workflow.md#record-evidence-gap-decisions)
supplies the current condition without rewriting the original finding.

Record only relevant lens assessments. `complete` needs evidence or finding IDs.
`evidence gap` and `not applicable` need a reason. Each referenced finding's
`primary_class` must match the lens's `class`. Use direct `evidence` for an
observation classified under another lens. A candidate can link findings of
different classes. Omitted dimensions render as **not inspected**.

Add trace lists, systemic findings, a recommendation or evidence limits when
useful. The helper calculates coverage.

Publish the completed packet and [check the report](maintenance.md#check-and-preview-the-report).

```text
python <atlas.py> audit-subsystem --repo-root <repo> --report <report.html> --manifest <packet.json>
```

If a guard rejects the packet, inspect the changed inputs before reusing
judgments. For independent owners use [batch publication](workflow.md#publish-independent-results-once).
For additions that keep the original coverage use [append findings](workflow.md#append-a-narrow-follow-up).
