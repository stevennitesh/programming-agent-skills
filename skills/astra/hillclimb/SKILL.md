---
name: hillclimb
description: Improve performance, cost, accuracy, reliability or quality through measured experiments and keep the best verified result. Exclude one-off feasibility checks, root-cause diagnosis and routine implementation.
---

# Hillclimb

Find an improvement worth keeping while preserving accepted behavior.
Use [prototype](../prototype/SKILL.md) for a bounded feasibility question
and [diagnosing-bugs](../diagnosing-bugs/SKILL.md) to explain an existing
failure. Keep local trials reversible. External spending, effects on live
systems, publication and deployment require existing authority.

## Define the improvement

Identify the user outcome, metric and unit, representative workload and
behavior to preserve. Establish the baseline. Check correctness separately
from the score. For example, if the goal is fewer queries, count them and
verify that the same records come back.

Before comparing changes, decide what gain would justify extra complexity,
dependencies or operating costs. Honor the user's target, budget and stopping
conditions. Without a target, use a proportionate stopping rule. Ask the
user before trading away an accepted requirement.

## Choose experiments

Prioritize changes that could materially affect the user's outcome. When
choosing where to optimize, estimate how much each change could save.
Compare promising candidates with the best verified version on the same
workload. Reject changes that violate required behavior.

Use [Measurement integrity](references/measurement-integrity.md) when failures,
retries, noise, repeated tuning or proxy measurements could affect the
conclusion. Also consult it for surprising results, benchmark changes or
regression thresholds.

Keep experiments separate from unrelated work. For longer searches, record
the baseline, best version, conditions, evidence and remaining budget.
Reuse existing notes where possible. For expensive rejected approaches,
note why they failed and what would justify revisiting them.

## Confirm the result

Compare the exact final version with the original baseline under the same
valid method. Measure combined changes together. Attribute a gain to one
component only when the evidence isolates its contribution.

Reuse valid evidence for deterministic results. For variable results, confirm
with fresh runs independent of selection. Reserve independent cases when
claiming broader applicability.

## Retain or restore

Keep a verified improvement when it justifies its costs. Otherwise return
to the best verified alternative or the baseline. Clean up only changes
made for the experiment. If restoring the previous state could disturb
unrelated work, preserve it and explain what remains.

A narrow request may need only one confirmed gain. Continue toward an explicit
target within the agreed limits. Stop when the goal is met, the budget is
exhausted, progress is blocked or further trials are unlikely to change the
decision.

Report what you kept, the comparison, correctness checks and material limits.
State whether the target was met. For example, cutting latency from 300 ms
to 200 ms saves a third of the time but misses a 100 ms target.
Say when there was no useful gain or the evidence was inconclusive. For a
longer search, explain why it ended and how any benchmark repairs affected
the result.
