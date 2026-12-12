# Agent lanes

A lane is a checkout and the runtime resources its worker uses. Retain its
identity, lifecycle owner, writer, base, candidate and resource locations
until verified cleanup or release. Keep that information in the existing
run record or handoff when interruption could lose it.

## Choose the lifecycle owner and base

**Existing checkouts.** Verify the repository, path, branch or detached tip,
exact commit and original base. Identify the active writer, in-scope changes,
uncommitted work and artifacts to preserve. Keep each checkout with its
existing owner until release. Use the host or helper that created it, or
repository Git procedures for ordinary checkouts.

Compare each change against the integration target. Refresh only when a
dependency, behavior, required check or repository rule demands it. For
separate clones, confirm authorized transfer of the exact commit or captured
patch to the integration checkout.

**New checkouts.** Choose a supported location and lifecycle before creation.

- Use host-managed worktrees when the host can establish identity, isolation
  and recovery. Retain its identifier and use its inspection and cleanup tools.
- Choose the [bundled helper](helper-lanes.md) only when workers may commit
  and the integration method preserves those commits as ancestors of the
  revision used for cleanup. Read its instructions before preparation. For
  patch-only returns or integration that discards ancestry, choose a compatible
  host workflow. Keep unrelated and host-managed checkouts outside the helper.

If safe isolation is unavailable, continue serially within authority. Verify
each new checkout starts at the exact integration HEAD at dispatch. Independent
siblings can share a base. Dependents start after their prerequisites land.
A detached HEAD is valid when the lifecycle supports it.

## Establish readiness before implementation dispatch

Use the smallest relevant check through the repository's normal entry point.
Confirm that the worker can read local guidance, use the intended runtime,
resolve imports or build inputs to this checkout and access the necessary
configuration and data. An editable install may still point to another checkout.

Distinguish missing prerequisites from existing failures. Repair setup within
authority. Pass effective commands, locations, results and limits to the worker.
Reuse evidence while relevant inputs hold. A worker with different permissions
or environment settings rechecks affected assumptions before editing.

## Share durable inputs and isolate writes

Reuse durable data through established paths or read-only access. Check a
representative sample or metadata when sufficient. Identify the snapshot when
consistency matters and reassess evidence if the inputs change.

A read can update an index, cache, lock, checkpoint or database. Redirect writes
to lane-owned locations, isolate a snapshot or serialize access. Assign ownership
of temporary files, logs, services and ports. Share caches or environments only
when concurrent use is supported and workers cannot alter one another's runtime.

Keep shared data and retained results outside disposable runtime storage.
Prefer configuration over filesystem links. When a link is necessary, use a
lifecycle that can remove the link without traversing or deleting its target.

Git worktrees share most refs, stash state and repository configuration. Workers
must not stash, switch or rebase shared branches, or change shared refs or
configuration. Lane-owned branches follow host and repository rules.

## Inspect and integrate

Worker status alone cannot establish that background writers and command
sessions have stopped. Inspect the actual checkout after release and before
transfer, integration, cleanup or resuming interrupted work. Use
[Recovery](recovery.md) when ownership or state is uncertain.

Use the lifecycle owner's identity and checks. If an authorized squash,
cherry-pick or patch changes commit identity, verify the intended content
and behavior on the target. [Helper lanes](helper-lanes.md) require the
original commits and their ancestry.

## Cleanup

Confirm writers and processes have stopped and accepted work is present in
the verified candidate. Preserve required evidence, ignored artifacts and
retained results. A clean Git status alone cannot establish disposability.

- Release reused checkouts without disposing of pre-existing resources unless
  separately authorized.
- Remove or archive authorized task-created worktrees through their owner and
  verify each checkout and runtime resource. For [helper cleanup](helper-lanes.md#cleanup),
  verify the complete inventory. For a version-controlled local tracker,
  [Tracker delivery](tracker-delivery.md) establishes the final revision to use.

Preserve and report active, dirty, unintegrated or uncertain work. Identify
any cleanup that remains incomplete.
