---
name: t3-controlled-delegation
description: In T3 Code, give one worker a complete change, wait while it owns the work and review the full result. Allow at most one active helper. Exclude routine direct work and coordination of multiple checkouts.
---

# Controlled delegation in T3 Code

Keep the selected lead. Agree who can dispatch the optional helper. The lead
owns that decision unless it explicitly assigns the slot to the primary worker.
Support defaults to read-only and cannot delegate further.

## Assign one outcome

Record the starting revision and existing edits. Apply
`controlled-delegation/references/model-policy.md` under the installed skills
root (parent of this skill directory) to the primary worker and any authorized
support. Follow its primary and second-opinion rules within the helper
limit. Follow T3's checkout and dispatch rules. For a budget or comparison,
use `controlled-delegation/references/telemetry.md` before dispatch. Its
fallback requires the native Codex session identity, even in a T3 thread.

Give the worker the scope, authority, starting state, evidence sources,
accepted decisions, write boundaries and checks to return. Keep inputs the
worker needs accessible in its checkout. T3 isolation starts from a commit
and omits local edits. Include the return states and release evidence from
`controlled-delegation/references/worker-assignment.md` in the brief. Use
that reference for migrations, support and checkpoints. When explicitly
combined with T3 parallel implementation, that workflow owns checkout
access and integration. Retain the staffing limit.

## Wait and accept

Use the native wait or the delegated task's returned next action. Retain
the task identity for cancellation. Resolve decisions and blockers without
polling or inspecting a checkout while the worker owns it. For changes to
accepted requirements, reconcile affected assignments and checks using
`shape-work/references/active-delivery-revisions.md`.

Require the worker to stop its writers and subprocesses and release the
checkout. Cancellation, silence or a timeout alone cannot establish release.
Use `controlled-delegation/references/recovery.md` before replacing a worker
or transferring uncertain work.

Review the whole change with change-review, including intermediate commits
and local edits since the starting state. Verify regression coverage and any
repairs. Respect T3's rules for small fixes and fresh delegated reviews.
Report the result, checks and remaining risks. Publication, merge and
deployment each need authority.
