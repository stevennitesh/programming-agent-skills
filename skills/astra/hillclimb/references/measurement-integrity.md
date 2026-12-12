# Measurement integrity

Use the relevant sections for a one-off comparison or an optimization
search. The calling task determines what may change. Match the amount of
evidence to the claim.

## Count completed work

Compare the same workload, output requirements, configuration and operating
conditions. Check the outputs independently. Look for skipped validation,
stale results, lost precision or omitted work. Include downstream costs
when work moves to a later stage or another process.

Count requested tasks separately from attempts. Include failures, timeouts
and incomplete tasks in completion rates. Include retry costs in total time
or spend. For cost per completed task, divide total spend across all
attempts by successful completions. If none completed, report that the
rate is undefined. When reporting latency for successful requests, show
how many succeeded out of all requests and account for the rest.

For example, p95 among successful requests might fall from 200 ms to 100 ms
while 10 of 100 requests now time out. If all 100 previously succeeded and
must still succeed, reject the change.

## Check whether the result is plausible

Estimate the contribution of the work that changed. If a sequential step
takes 10 seconds of a 100-second job, eliminating it can save at most 10
seconds when everything else stays fixed. A larger gain warrants checking
what else changed, including cache hits, skipped work and timing boundaries.

Separate profiling from reported timings when instrumentation affects them.
Before trusting a flat score, check that the method can detect a difference
large enough to matter. For a quality rubric, try a known good result and
a plausible but incomplete answer. Keep expected results independent of
the candidate.

## Account for variation

Control warmup, cache state, process reuse, ordering, background load and
resource contention when they could change the decision. Separate checkouts
can still compete for resources. Pair or alternate runs when conditions drift.

Report the relevant range or distribution and sampling limits. Tail latency
and rare failures need enough observations to support the claim. Treat a
difference within the observed noise as inconclusive.

## Confirm improvements independently

Inexpensive proxy measurements can screen candidates. Confirm the chosen
version on the workload the claim covers. Repeating a deterministic check
on identical inputs adds no evidence about other inputs.

After tuning, use fresh runs for variable results. To claim generalization,
reserve representative cases outside the search. Respect frozen evaluation
sets and their access rules. If an evaluation result influenced tuning,
treat it as development evidence. Obtain independent confirmation within
authority or narrow the claim. A fixed workload is sufficient when that is
the entire objective.

## When the benchmark changes

Repair measurement problems within scope. If the workload, harness or
scoring method changes materially, rerun both baseline and candidate under
the corrected method. Preserve the original observations with their conditions.
Separate the effect of the correction from any implementation gain. Keep
the agreed success criteria intact.

## Protect confirmed gains

Use the existing test or benchmark when a material gain needs regression
protection. Base thresholds on confirmed results under representative
conditions. Allow for variation. A periodic comparison can be more useful
than a noisy CI gate.

Reassess thresholds when requirements or operating conditions change.
Replace misleading checks while preserving their correctness and quality
obligations. Never relax a valid check just to pass a regression.
