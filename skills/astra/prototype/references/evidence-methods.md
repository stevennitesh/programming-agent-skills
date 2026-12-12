# Evidence methods

Read the section relevant to the decision. Match the amount of evidence
to the claim.

## State changes and integration

Start from a known state. Observe the action, response and resulting state
through the interface that matters. Reset to equivalent conditions when
comparing approaches. For a demonstration, make the relevant changes visible
and give the user a repeatable scenario.

Keep incidental I/O out of a logic model. When testing concurrency,
persistence, serialization or a remote protocol, exercise that mechanism
in an authorized isolated environment. Check that the intended condition
occurred. For example, two successful writes say little about contention
if the writers ran one after the other.

If the conclusion depends on components working together, pass actual
output from one to the next. Check shared state, ordering or competition
for resources when these could change the result. One observed sequence
cannot rule out other outcomes.

## Visual layout and interaction

Use representative data density, surrounding layout and screen sizes.
Use project components when their behavior matters. Make simulated effects
clear. For comparisons, hold the task and data constant while varying
the design choice.

Inspect the rendered result. A screenshot can show layout. For keyboard
navigation, focus changes or task completion, drive the interaction and
observe the result. Ask for human judgment when preference is the question.

## Performance and other variable measurements

Name the workload, environment, metric, unit and decision criterion. Leave
unsettled thresholds open. Verify that each candidate completes equivalent
useful work and produces valid output. For example, stopping the timer when
an export job is accepted measures submission latency. To measure the whole
export, time it through completion and verify the exported records.

When failures, retries, noise, proxy workloads, repeated selection or
benchmark changes could affect the conclusion, use the relevant sections of
[Measurement integrity](../../hillclimb/references/measurement-integrity.md).
Reading that reference does not start an optimization loop. Limit the
claim to the conditions tested.
