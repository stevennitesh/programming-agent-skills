# Recovery

Reconstruct the run from the actual checkouts, integration target, running
processes and applicable tracker state. Establish ownership from retained host
identities or helper packets. A directory name alone is insufficient.

Preserve the agreed staffing, budget, routing and review when replacing a
worker. Use the [routing contract](../../controlled-delegation/references/model-policy.md)
when it applies. Shared routing alone imposes no team limits.

## Resume after an interruption

Before redispatching work or repeating an integration, compare the returned
candidate and base with the target history, actual changes and resulting
behavior. A pending tracker item can outlive a successful integration.

- If work is present only in the worker's checkout, confirm release and
  assess the existing result before assigning more work.
- If the change already reached the target, resume with the first unfinished
  check, tracker transition or cleanup step. For a squash or patch, verify
  the resulting content and behavior. Helper cleanup still requires ancestry.
- If integration stopped midway, preserve the state and stop competing
  writers. For an active conflict, the integration owner uses
  [Resolving merge conflicts](../../resolving-merge-conflicts/SKILL.md)
  within scope and rechecks the combined result.
- If the target advanced, retain the original base, reconcile affected work
  against the new revision and refresh any checks or cleanup eligibility
  that depended on the old one.

## Recover worker access

Silence or a missed checkpoint cannot establish release. Before replacing a
worker, confirm that the prior worker and attached writers have stopped.
Inspect preserved work before transferring exclusive access. For dirty or
unexpected returns, keep the original worker when useful. Never reset work
or manufacture a commit to regain eligibility.

Resolve requirement, permission or setup gaps with their owner. Repeat
affected [readiness checks](agent-lanes.md#establish-readiness-before-implementation-dispatch)
when paths, data, dependencies, permissions or write destinations change.
If isolation fails, preserve recoverable state and continue serially within
authority.

## Recover preparation or cleanup

- For host-managed worktrees, inspect the operation, returned identity and
  resources. Use the host's recovery tools. Avoid duplicate creation and
  preserve any checkout whose ownership remains uncertain.
- For an interrupted helper command, inspect the active marker and command
  evidence. Confirm the process tree has stopped and retain needed output
  before clearing the marker. An absent PID is insufficient. Rerun affected
  checks. A missing readiness record alone does not invalidate a manifest.
- For helper worktrees, inspect registration, manifest, receipt, checkout and
  runtime state. Run `status --run` for every retained root and run pair.
  A `preparing` entry alone cannot establish successful creation. Retry only
  when the helper confirms eligibility. A pending receipt remains unfinished.

Follow [checkout cleanup](agent-lanes.md#cleanup) and, for helper lanes,
[full inventory verification](helper-lanes.md#cleanup). Preserve unresolved
state and report what remains and how to resume safely.
