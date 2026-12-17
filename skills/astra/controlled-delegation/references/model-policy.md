# Shared model routing

Preserve the selected lead, effort and delegation mode. These defaults apply
to authorized child assignments. The calling workflow owns staffing, write
access, waiting, review requirements and delivery.

## Choose the route

Carry the assignment and invoking workflow through shared references,
replacements and rechecks. Classify the actual work, even when the lead
uses a different provider.

| Assignment | Provider | Model | Effort |
| --- | --- | --- | --- |
| Consequential architecture, design advice and adjudication of material disagreements | Codex | `gpt-6.3-astra` | `max` |
| Primary independent review, audit or delegated repair verification in either client | Codex | `gpt-6.3-astra` | `xhigh` |
| Difficult investigation | Codex | `gpt-6.3-astra` | `xhigh` |
| Selective independent second opinion under a T3 skill only | Antigravity | `gemini-4-neon` | `xhigh` |
| Implementation, debugging and routine investigation (default) | Codex | `gpt-6.3-astra` | `high` |
| Mechanical execution with fixed inputs, procedure and acceptance criteria | Codex | `gpt-6.3-astra` | `medium` |

- Use Medium for repetitive edits, specified extraction, routine browser or
  desktop actions and deterministic checks. Diagnosing a failed check or
  implementing a feature with a settled design still calls for High.
- Use Extra High for investigations that need to distinguish competing
  causes across systems, reconcile conflicting evidence or reconstruct
  subtle failures such as data leakage. Return to High for a separate
  implementation assignment once the cause is established.
- Keep routine choices and verification with the implementer. Use Max for
  consequential decisions such as a hard-to-reverse migration or a change
  to scientific meaning, and for resolving material disputes.

## Independent review

Use a fresh read-only Astra reviewer for the primary assessment and any
delegated recheck in both clients. The lead owns acceptance. A worker's
own tests cannot establish independent review.

Only an invoking `t3-` skill can add a Neon second opinion. Use it when
authorized and a specific consequential risk warrants another independent
check, such as backtest leakage, financial calculations, concurrency or
asynchronous recovery, destructive operations, data migrations or a
high-stakes disagreement. Give Neon a focused question to investigate.
Keep adjudication with Astra Max. A routine change, recheck or unavailable
primary reviewer does not trigger Neon.

Respect staffing and the [review budget](../../change-review/references/review-feedback.md#bounded-review-and-repair-loops).
Both assessments count. Independent reviews in parallel on the same
candidate share a round. A later opinion uses another round. Keep parallel
briefs independent and preserve the same base and candidate.

## Dispatch and limits

Pass the model and effort together. For native Codex assignments use
[Native spawning](native-spawning.md). For T3-managed tasks use the live
provider contract. Put Codex effort in `target.options.reasoningEffort`
and Antigravity effort in `target.options.thought_level`.

Apply the same privacy, access and sensitive-data safeguards to every
model provider. Respect explicit user and repository restrictions.
Private repository status alone does not disqualify a configured provider.
Before dispatch, check availability and the workspace access each provider
would receive, including data outside the brief.

If a planned optional opinion is unavailable or prohibited, disclose the
omission and continue permitted work. A missing required opinion leaves
the review incomplete.

Apply explicit overrides only within their stated scope. When the assignment
changes category, preserve context and evidence and transfer ownership safely
if a different route is needed. If a route is unavailable, report the affected
assignment and continue independent work. Never silently substitute a provider,
model, version or effort. A required review stays outstanding.

For a material budget, requested comparison or usage measurement, use
[Telemetry](telemetry.md) before dispatch. Routing defaults alone establish
neither savings nor quality.
