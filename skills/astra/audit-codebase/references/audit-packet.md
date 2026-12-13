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

Summarize the behavior traced in `source_trace.summary`. This example shows
a confirmed defect and an unresolved path under the same requirement.

```json
{
  "source_trace": {"summary": "The API rejects invalid identities before writing. Batch import bypasses that check. Replay delegates validation to an external plugin."},
  "lenses": [{
    "class": "reliability", "state": "evidence gap", "finding_ids": ["unchecked-entry"],
    "reason": "The auditor could not verify replay because the plugin is unavailable. Repeat the invalid identity probe when the plugin is available."
  }],
  "findings": [{
    "id": "unchecked-entry", "kind": "defect", "primary_class": "reliability",
    "title": "Batch import bypasses identity validation",
    "expectation": "Every write path must reject invalid identities.",
    "scenario": "A batch contains an invalid identity.",
    "locations": ["src/validation.py:42"],
    "evidence": ["Batch import wrote the same invalid identity the API rejected."],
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

Before marking a lens `complete`, [review coverage](../SKILL.md#finish-the-requested-scope)
and supply evidence or finding IDs. If a material case remains unverified,
use `evidence gap` with a reason and keep any confirmed findings.
`not applicable` also needs a reason. Each referenced finding's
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
