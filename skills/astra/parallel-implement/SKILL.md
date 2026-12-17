---
name: parallel-implement
description: Coordinate implementation across separate checkouts in one repository. Start isolated worktrees or manage existing active checkouts, integrate released changes and verify the combined result. Exclude ordinary delegation and cleanup of finished branches.
---

# Parallel implement

Use only when requested. One lead owns the integration checkout, scheduling,
recovery and the combined result. Writes and external effects require authority.
For a request to integrate or organize already-finished branches, use
[git-cleanup](../git-cleanup/SKILL.md).

Apply [shared model routing](../controlled-delegation/references/model-policy.md)
to each authorized child, including independent reviewers.
When explicitly combined with [controlled-delegation](../controlled-delegation/SKILL.md),
preserve the agreed staffing, budget and final review. Shared routing alone
imposes no staffing limits.

## Can the work run concurrently?

Pin the integration branch and revision. Preserve unrelated work in place,
using a separate clean integration checkout when needed. For authorized tracker
claims or closeout, follow [Tracker delivery](references/tracker-delivery.md)
before dispatch. The lead owns tracker changes.

Compare planned writes, shared contracts and dependencies. Different files can
still share a schema, fixture, database or service. Give each checkout and
shared writable resource one active writer at most. Serialize work when changes
or checks could interfere. Integrate prerequisites before starting dependents.

## Who owns each checkout?

Use [Agent lanes](references/agent-lanes.md) to establish ownership of existing
checkouts or choose a compatible worktree before creation. Verify readiness
before assigning implementation. Give each worker the scope, acceptance criteria,
checkout, base, write boundaries and checks. Include the [worker return](../controlled-delegation/references/worker-assignment.md#worker-returns)
in the brief so unfinished work and checkout release remain distinct.

## Is the change ready to integrate?

Confirm the writer has stopped its processes and released the checkout before
integration or reassignment. Compare the actual diff against the agreed scope
and evidence for the exact commit or captured patch. Use
[Recovery](references/recovery.md) for interrupted work, uncertain ownership,
dirty returns, conflicts or partial operations.

Integrate accepted changes one at a time while independent work continues.
Read back the target after each integration. Start newly eligible work and
reassess pending changes against the updated contracts, inputs and runtime.
Refresh affected evidence before integrating them, even after a clean merge.

## Does the combined result work?

Once writers have stopped, verify the accepted behavior on the integrated
revision. Exercise important handoffs through the ordinary consumer using
actual outputs from the other changes. Use [change-review](../change-review/SKILL.md)
when requested, required or needed to settle a material integration risk.
Use [pr-delivery](../pr-delivery/SKILL.md) for authorized PR work.

Verify authorized tracker transitions and [cleanup or release](references/agent-lanes.md#cleanup).
Report the integration revision, decisive checks, each checkout's disposition
and anything outstanding. On interruption, preserve ownership, evidence gaps
and the next safe action in the handoff.
