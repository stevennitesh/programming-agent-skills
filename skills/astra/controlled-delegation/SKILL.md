---
name: controlled-delegation
description: Delegate a coherent change to one primary worker with at most one active supporting agent. The lead waits, resolves consequential decisions and reviews the result. Exclude routine direct work, native Ultra orchestration and coordination across active checkouts.
---

# Controlled delegation

Use only when requested. Keep the selected lead. A request for native Ultra
orchestration belongs to [Ultra routing](../ultra-model-routing/SKILL.md).
If explicitly combined with [parallel-implement](../parallel-implement/SKILL.md),
that workflow owns scheduling, checkout access, concurrent writes, integration
and recovery. Keep the agreed staffing, routing, budget and final review.

## Before dispatch

- For a material budget, usage measurement or route comparison, use
  [Telemetry](references/telemetry.md) to check limits and establish a baseline.
- Establish the starting revision and relevant existing local changes. Keep
  enough evidence to distinguish the full assignment from unrelated work.
- Apply [Shared model routing](references/model-policy.md) to the primary
  worker and any authorized support, including independent reviews.
- Give the primary worker the outcome, scope, permissions, constraints,
  starting state, sources, write ownership and evidence to return. Include
  decisions the worker cannot retrieve. Allow at most one active helper.
  Include the [worker return](references/worker-assignment.md#worker-returns)
  in the brief. Use the same reference for support, migrations, checkpoints
  or a transfer of write access.

## While the worker owns the change

The worker chooses the implementation and checks, fixes in-scope failures
and completes related cleanup. Use the host's event-driven wait for user
steering, a decision, a blocker, an agreed checkpoint or the worker's return.
Avoid polling the checkout.

The lead coordinates work, decides within scope and accepts the result.
Use [codebase-design](../codebase-design/SKILL.md) for
consequential design decisions and [shape-work](../shape-work/SKILL.md)
for unsettled requirements. Only the responsible owner can change the goal.
When a correction affects active work, follow [Active delivery revisions](../shape-work/references/active-delivery-revisions.md)
to pause affected work, reconcile assignments and refresh affected proof.

Answer questions and leave implementation with the worker when possible.
For interrupted, blocked or uncertain assignments, use [Recovery](references/recovery.md).

## Accept the complete result

Default to one stable return. The worker identifies the resulting revision
or local changes, what the checks established and what remains uncertain.
Before the lead inspects the mutable checkout, the worker stops its writers
and subprocesses and explicitly releases it.

Use [change-review](../change-review/SKILL.md) on the full change since
the starting state, including earlier commits and uncommitted edits.
Review directly when sufficient. Use independent review when needed or
required. For shared validation, require regression coverage that distinguishes
the changed behavior. Return corrections to a suitable worker with renewed
write ownership and reuse still-valid evidence.

Accept once the result meets the requirements, checks pass, required fixes
are verified and the responsible owner has addressed material risks.
Continue authorized work and report remaining limits. Publication, merge
and deployment each require authority.
