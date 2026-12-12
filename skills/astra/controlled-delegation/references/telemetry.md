# Telemetry

## Before dispatch

For a requested measurement, route comparison or material budget, establish
the outcome, actors, starting observation and stopping condition. Check
what the host can measure or enforce. If a required hard limit cannot be
enforced, disclose that before incurring the affected cost.

Prefer host usage, timing and cost metadata. Distinguish requested settings
from observed ones. Keep unavailable measurements explicit.

## Interpret the fallback

If the host lacks direct telemetry and local session metadata is available,
use the [read-only helper](../scripts/telemetry.py) with `--thread-id` or
`CODEX_THREAD_ID`. Supply `--session` for an exact file when bounded lookup
cannot locate it. Inspect the JSON status and warnings even on a successful
command.

- `context` and `usage` are separate observations from a bounded tail.
  `usage.preceding_turn_id` identifies the last context visible before
  those counters, or is null when unknown.
- `usage_precedes_latest_context` means a newer context appeared without
  fresh counters. The earlier snapshot remains available with `partial`
  status. Do not attribute it to the newer turn or model.
- A cumulative total can span turns. Never add successive totals, cached
  subsets or last-use counters together. Record order alone cannot prove
  per-turn usage, actual charges or budget compliance.

## Compare equivalent outcomes

Compare the same work, acceptance and review obligations under direct,
controlled or native Ultra execution. Include failed attempts, replacement
and repair cycles. Separate lead, primary and support usage when available.
Look for repeated lead activity, checkout inspection or large handoffs
while the worker owned implementation. Report elapsed time separately from
overlapping actor durations and distinguish quota usage from estimated
API cost.

For review comparisons, use identical snapshots with clean cases and known
defects. Keep later fixes out of reviewer context. Compare unique verified
findings by severity, disproved findings, repair time and available usage.
Explain any differences that limit a quality or savings claim.
