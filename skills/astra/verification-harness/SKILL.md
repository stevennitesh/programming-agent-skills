---
name: verification-harness
description: Build or improve reusable tools and instructions for agents to launch, exercise and verify product interfaces. Use for repeatable UI, CLI, API or MCP verification. Exclude routine test execution, one-off experiments and human-only setup.
---

# Verification harness

When explicitly requested, give a fresh agent a repeatable way to exercise
the requested interfaces and tell whether the product behaved correctly.
Use [prototype](../prototype/SKILL.md) for a feasibility question and
[wizard](../wizard/SKILL.md) for requested help with a private human step.

## Make the route repeatable

Before acting, confirm the intended build, instance, configuration and
account. Use authorized development or test identities. Never use private
credentials just to validate tooling. Check what a test or dry run can
actually change. Isolate mutable state and outputs. Check ownership before
replacing fixtures or removing resources.

If the repository has a supported route, try the smallest safe case with
its stated prerequisites. Fix the obstacle in the existing tool, configuration
or instructions. Add tooling only for capabilities still missing.

Document the shortest usable recipe alongside existing verification instructions.
Include prerequisites, inputs, how to run it, expected observations and who
owns cleanup. Use a [feature map](references/feature-map.md) when requested
or when multiple routes need a maintained index.

## Demonstrate the documented route

Exercise the supported interface against the intended product. Include
argument handling, tool discovery or schemas when they affect the user.
Check the action, the settled result and material side effects. For a
transition, establish the starting state and confirm the action changed it
as required. Identify any behavior or integrations a substitute bypasses.

Use [verification methods](references/verification-methods.md) for browser
previews and exports, asynchronous work, wrappers, shared fixtures or
Windows temporary storage.

Confirm the intended check ran and its result reached the caller. For new
or materially changed custom checks, show that the documented entry point
rejects the relevant error. Use disposable data, a deliberately wrong
expectation or equivalent existing evidence. Check target identity and
outcome separately. A driver can reject the wrong build yet accept a wrong
result on the right build.

If an existing session, cached state or manual setup might explain success,
repeat the relevant check from a fresh isolated state using only the documented
prerequisites. Document any dependency you uncover or remove it and retest.

## Handle failures and hand off

After an ambiguous result, check actual state and account for owned resources
before retrying. Recheck readiness if the target changed or behaved unexpectedly.
Repair ordinary tooling failures within scope. Distinguish missing prerequisites,
product defects and unresolved causes. A failed launch could be a product
crash. Preserve accepted expectations. Repair the product only when
authorized and rerun affected checks. Use
[diagnosing-bugs](../diagnosing-bugs/SKILL.md) for difficult investigations.

Keep only the evidence needed. Protect secrets and private data in logs,
screenshots, traces and request bodies. Clean up only resources you own,
including after failed attempts. Verify their final state and confirm required
evidence remains accessible. Unresolved cleanup prevents a claim of reliable
unattended reuse.

For requested human inspection, keep the preview and its dependencies healthy
after handoff. Provide the URL, target, owned sessions or process IDs, recovery
and shutdown instructions, cleanup owner and teardown condition.

Return a concise summary with paths, usage, target and environment, decisive
observations and gaps. Limit claims to exercised routes. For full coverage,
account for each requested view, control and export with a result or blocker.
Resume any authorized work the tooling unblocks. A tooling request alone
ends here.
