# Helper lanes

Use the [lane helper](../scripts/lane_worktree.py) only for worktrees it creates.
Check [Agent lanes](agent-lanes.md) for compatibility before creation and
`--help` for current command syntax. Keep host-managed worktrees separate.

## Prepare

Choose a permitted `--root` outside the repository. The lead performs helper
mutations sequentially. Prepare each checkout from the exact integration
HEAD. Give the worker the full returned packet and retain it through cleanup.

For multiple lanes, use the same optional `--run` name on each `prepare`.
The inventory belongs to one repository, root and run. If work spans roots,
retain every root and run pair. Reusing a name across roots creates separate
inventories. Without a named run, retain every explicit lane path.

The manifest binds the lane to its Git registration. Use a new name for a new
assignment after cleanup. A successful `prepare` verifies Git identity, clean
state and writable directories. Establish dependencies, data access and project
health before dispatch through `ready` or equivalent repository checks.

Keep temporary files, caches, generated databases, logs and test output in
the returned disposable paths. Keep borrowed environments, permanent data
and retained results elsewhere. The helper rejects runtime reparse points.

## Readiness and command execution

- `ready` runs supplied setup commands and at least one health check, stopping
  at the first failure. Use `--checks-only` when setup and its inputs remain
  valid. Choose checks for import resolution, data meaning and the actual
  prerequisite path.
- `exec` runs only the command after `--` in the lane environment, even with
  uncommitted changes. It neither runs setup nor requires a readiness record.
  Supply the same profile or overrides when the environment must match.

Both accept an optional JSON `--profile` and one-off `--env KEY=value`,
`--input KEY=path`, `--output KEY=path` and `--timeout` overrides. For
`ready`, supply repeatable `--setup` and `--check` JSON argument arrays.
Use [Execution profiles](execution-profiles.md) when choosing settings.
Profiles are never auto-discovered. Commands run without a shell unless
one is explicitly invoked.

The runner sets lane-specific temporary and common cache paths. Declared
inputs stay in place and become environment variables after a small access
check. Output directories must be inside disposable runtime storage. The
runner cannot sandbox commands or guarantee read-only consumption of inputs.

Command evidence includes exit status, timing, timeout state and a bounded
output tail. Preserve needed evidence before removing runtime storage.
Readiness records describe the last observation and may be stale.

Commands are synchronous. Do not leave background services running. On Windows
the command starts after its launcher joins a dedicated Job Object. Closing
the job ends its process tree. Elsewhere timeout handling targets the process
group. Independently launched or escaped processes require separate checks.
An active or interrupted command marker blocks new commands and cleanup.
Use [Recovery](recovery.md) before clearing it.

## Inspect and integrate

Use `inspect` for a single lane or `status --run` for each named inventory.
Check the operation succeeded and the target stayed current. An `ok` result
alone cannot authorize a handoff or removal.

| Action | Required flag in `inspect` | Required flag on each relevant `status` row |
| --- | --- | --- |
| Resume or integrate normally | `mechanical.resume_or_land_eligible` | `resume_or_land_eligible` |
| Clean up | `mechanical.cleanup_eligible` | `cleanup_eligible` |

Status retains the original candidate and integration commits for cleaned
lanes, checks the original integration and current ancestry, and reports the live tip
as `observed_lane_head`. During interrupted cleanup a valid receipt supplies
the removed candidate and run identity. Invalid metadata or failed observations,
including duplicate inventory keys or unreadable readiness records, fail status.
Absent readiness records,
failed checks and dirty, active or unintegrated work can still be reported.

Confirm worker and process release separately. Require a task-scoped commit
and focused evidence. The lead checks compatibility with intervening changes
and preserves the original commit's ancestry through integration.

## Cleanup

Establish that all selected writers have stopped. Untracked work, ignored
artifacts and index flags that can hide changes block cleanup. Remove only
artifacts known to be owned and disposable, then inspect again. Preserve
older lanes lacking registration evidence for Git recovery.

Use `cleanup --integration-head` with the full verified commit ID. The helper
checks it before deleting runtime artifacts and before removing the worktree.
For a named run, supply `--run` and optionally limit cleanup with repeated
`--completed` paths. Omitting that subset selects the whole inventory.
For unnamed lanes, specify each completed path explicitly.

A receipt binds retry to the original checkout, run and verified commit.
After Git unregisters a lane, recovery can finish if its path is absent or
a verified empty directory. Preserve moved registrations, residual files,
unrelated replacements and malformed or older receipts. Use Git recovery
when ownership remains uncertain.

After cleanup attempts, run `verify-cleanup` against the full verified
`--integration-head`. Check every root and run with `--run`, or every unnamed
lane in each root with repeated `--lane` paths. Include earlier completions
even after cleaning a subset. Retain the inventories for retries and handoff.

Report completion only when every check returns `finish_clean: true` for
the same verified final revision, including delivery HEAD H when required
by [Tracker delivery](tracker-delivery.md). Account for host-managed resources
through their own lifecycle.
