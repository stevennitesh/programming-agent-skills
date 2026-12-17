---
name: t3-parallel-implement
description: In T3 Code, coordinate active checkouts in one repository or delegate to isolated worktrees. Integrate released changes and verify the combined result. Use git-cleanup for already finished branches.
---

# Parallel implementation in T3 Code

One lead owns integration and recovery. Preserve any requested staffing,
model, budget and review constraints. From the installed skills root (parent
of this skill directory), apply `controlled-delegation/references/model-policy.md`
to each authorized child. Apply its primary and second-opinion rules to
reviews of the integrated change. Resolve the remaining references under
`parallel-implement/references` in that root.

## Decide what can run together

Pin the integration branch and commit. Identify required local edits that
would be absent in a new worktree. Preserve them and resolve dependencies
before dispatch. Integrate prerequisites first. Serialize work when writers
or checks could interfere through a schema, data, fixture, cache or service.
For authorized tracker changes, apply `tracker-delivery.md` before claiming
work and keep the lead responsible for closeout.

For existing checkouts, use `agent-lanes.md` to verify identity, base,
writer, runtime and release conditions with the current owner. Preserve
each owner's checkout and lifecycle.

## Start isolated work

For a new T3 child checkout use the host's isolated worktree delegation.
T3 creates it at dispatch from the parent commit. Never prepare a second
checkout for that child or manage its worktree with the lane helper.
Keep the returned task and checkout identities with the integration record.

Give each worker its expected base, dependencies, write boundaries and
acceptance criteria. Include the worker return and release requirements
from `controlled-delegation/references/worker-assignment.md` at the installed
skills root. Require readiness in the assigned checkout before editing.

## Verify setup in the worker

Confirm checkout identity, revision and local instructions. Inspect configured
[T3 actions](https://t3.codes/docs/t3-json) and actual setup state for this
worktree. Creation actions can run asynchronously or be skipped for an
agent-created worktree below Full access.

- **Running:** wait for the existing setup to finish before using its outputs.
  Avoid competing installs. If its status is uncertain, establish ownership
  and progress before retrying.
- **Completed:** confirm success and run the relevant readiness check.
- **Failed:** preserve the error and any partial state. Diagnose before an
  authorized retry. Report a blocker if the prerequisite remains unavailable.
- **Skipped or unconfigured:** check the environment first. Perform only
  necessary, authorized repository setup. Never raise permissions to force
  a hook to run.

Verify import or build resolution, data access and isolation of writable
resources through the normal entry point. Report unresolved discrepancies
before implementation. If isolation fails, preserve work and proceed
serially within authority.

## Integrate and recover

Require release of each checkout and its running writers. Inspect the actual
diff and evidence for the returned commit or captured patch. Integrate one
change at a time, read back the target and refresh affected checks as the
base evolves. On interruption use `recovery.md` to determine what landed
before retrying. Preserve work with uncertain ownership or disposition.

Exercise the combined revision through its ordinary consumers using outputs
from the integrated changes. Verify authorized tracker transitions. Apply
the cleanup safeguards in `agent-lanes.md` through each checkout's owner.
Preserve required and ignored artifacts. Report the verified revision,
checks, outstanding work and disposition of every checkout, including any
cleanup T3 could not verify. PR delivery requires separate authority.
