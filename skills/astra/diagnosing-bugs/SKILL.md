---
name: diagnosing-bugs
description: Investigate difficult, intermittent or environment-specific failures, flaky tests and performance regressions. Establish the cause and verify authorized repairs. Exclude obvious local fixes, routine verification and open-ended optimization.
---

# Diagnosing bugs

Explain why the failure occurs under the reported conditions. For diagnosis
alone, leave the product unchanged. If expected behavior is unsettled, identify
the open decision. [Shape-work](../shape-work/SKILL.md) covers requests to
settle it.

## Identify the failure and test explanations

Compare actual behavior with the governing requirement. Separate the reported
failure from setup errors. Preserve evidence before retries or state changes.
Collect only what matters and redact credentials, authorization headers and
private data from diagnostic artifacts and reports.

Trace the first confirmed departure from expected behavior to the symptom.
Consider the product, the test, the environment and their interactions.
What observation would rule out the leading explanation? Compare with a
working case or use a targeted, reversible probe within authority if the
evidence is inconclusive. Production traces tied to the affected operation
can suffice when local reproduction is unsafe or impractical.

Use [Investigation methods](references/investigation-methods.md) for
reproduction and instrumentation, intermittent or asynchronous failures,
cross-system or environment differences, regressions and stalled investigations.

## Repair and verify

When a fix is authorized, correct the cause where the rule is enforced and
update affected callers. Inspect other callers that share the mechanism
before claiming a broader fix. Label a retry, guard or fallback as mitigation
if it only hides the symptom or leaves corrupt state upstream.

When practical, verify the repair through the original workflow using the
same focused check before and after the fix under comparable conditions.
For rare failures, a controlled replay may suffice. If the check itself
changed, try it on a known failing case or confirm the outcome independently.
Keep regression coverage that protects the behavior or satisfies project policy.

Follow the repository's isolation rules. Clean up temporary probes and
resources, preserve requested evidence and report anything left behind.
Repeat decisive checks if removing a probe could affect the result.

Report the cause, supporting evidence, any repair and what verification
established. State limits from sampling or replay. Continue while authorized
checks could resolve the uncertainty. If blocked, explain what remains
plausible and what you ruled out. Name the observation that would distinguish
the alternatives and why you couldn't obtain it.
