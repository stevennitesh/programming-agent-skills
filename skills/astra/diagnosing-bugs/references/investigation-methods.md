# Investigation methods

## Reproduction and instrumentation

Narrow the gap between the last correct state and the first confirmed
error. Inspect a boundary where competing explanations predict different
results. Before interpreting a missing event, check that the probe ran on
the affected path and could see it. Sampling, filtering and buffering can
hide or reorder events. For hangs, compare task snapshots, lock ownership
or progress counters over time to distinguish waiting from slow progress.

Vary the suspected factor while holding other relevant conditions stable.
If several factors change together, limit the conclusion to what the
comparison shows. When reducing inputs or injecting a partial failure,
check that the smaller case still fails for the original reason. Interactions
between inputs may be essential.

For rare failures, retain relevant inputs, seeds and event order when safe.
Identify which timing, recovery steps and external effects a replay preserves.
If only a person can reproduce the problem, ask for the smallest action and
observation that would settle the question.

## Intermittent and asynchronous failures

Keep the first failure even when a rerun passes. Record failures relative
to attempts or exposure under each condition. A short clean run gives
limited evidence about a rare failure.

Compare an isolated test with the failing sequence. Narrow down which
earlier tests leave shared state behind and who owns cleanup. For a suspected
race, try controlling the order of operations. Check whether stress introduced
a different failure through overload. Logging, pauses and sleeps can change
the schedule and hide the race.

Wait for the event that proves the required work finished. For example,
check the UI after it processes the reply. If cancellation must stop a
worker, verify it stopped. A fixed delay proves only that time passed.
Extending a test wait alone cannot repair a production race.

If assertions run in a callback, verify it ran and its failures reach the
test. A worker may catch an assertion and return successfully. In that case,
capture the error in the callback and raise it on the test thread after
pending work finishes. When a false pass is plausible, try a safe, deliberately
wrong result and confirm the test fails for the expected reason.

## Cross-system and environment-specific failures

Follow the same operation across dispatch, execution and delivery. Compare
what the producer sent with what the consumer decoded, stored and acted on.
Identify which layer reported success or failure. Before a retry, distinguish
rejection, work still running, an unknown outcome and a completed action
whose response was lost. Never replay a request with external effects
without authorization.

Compare the running code, dependencies, effective configuration, permissions,
data and filesystem or network behavior with a working environment. Inspect
stored state, caches, locks and migrations before clearing or restarting
anything. A clean restart can erase evidence and leave the cause intact.

## Regressions and performance

Compare working and failing versions on the same case. Separate pre-existing
failures from those introduced by the change. If history bounds the transition
and the check reliably detects the reported failure, consider Git bisection.
Protect active work and skip revisions that cannot build or run the check.
Inspect how the first bad revision changed behavior before attributing cause.

For a slowdown, compare equivalent completed work and measure how much the
suspected change contributes to elapsed time. A profiling hotspot may have
been equally expensive before. For slow CI, separate queue time, setup and
execution using existing job timings. Follow the jobs that determine finish
time when work runs in parallel.

For noisy timings, retries, incomplete work, proxy metrics or a changed
benchmark, use [Measurement integrity](../../hillclimb/references/measurement-integrity.md).
Start [hillclimb](../../hillclimb/SKILL.md) only when explicitly requested.

## When progress stalls

Find the assumption shared by failed attempts. Recheck whether the test
detects the original failure, which code and configuration actually ran
and whether the probe could have observed the event. Keep track of rejected
explanations during long investigations.

If failures cluster on one worker or input class, compare failures per
attempt across groups. A busy worker may simply have more chances to fail.
If the rate is still higher, test what assigns work to that group and
which conditions explain the difference.
