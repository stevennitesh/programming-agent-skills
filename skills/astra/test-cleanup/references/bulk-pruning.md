# Bulk test pruning

Use for suite-wide purges, broad audits of removal candidates and large
deletion batches. Apply the same criteria across the selected scope.
A deletion target says nothing about the value of the remaining suite.

## Establish coverage and track progress

Identify the selected suites, their runners and any platform-specific jobs.
When permitted, collect tests with the existing runner. Record the source
state, commands, collected identities and counts, known failures and relevant
timings where available. If collection is unavailable or would violate a
read-only request, use existing evidence and state what remains uncertain.

For a whole-suite request, account for every collected file. Track reviewed
and remaining scope, unresolved candidates, applied changes and completed
checks. If blocked or interrupted, identify where to resume. For read-only
work, keep this information in the response. Recheck changed inputs before
reusing earlier decisions. No permanent per-test record is required.

## Review the proposed removals together

For each candidate or unambiguous group, identify the exact cases, why they
can go and what would still catch the regression if coverage overlaps. Use
patterns to find candidates, then inspect the assertions and exercised code.

| Candidate | Reason to trim | Reason to keep or rewrite |
| --- | --- | --- |
| Constant, type or getter | Repeats a literal or compile-time guarantee | Runtime validation, external formats or authorization policy |
| Mock or call sequence | Echoes the setup or incidental implementation order | Protocol translation, cancellation, retry order or duplicate external actions |
| DOM or smoke check | Repeats framework behavior | Accessibility, application wiring, packaging or dependency regressions |
| Timer or speed check | Arbitrary wait with no timing requirement | Deterministic expiry, debounce, races or an accepted performance limit |
| Table or snapshot | Other cases catch every relevant fault | Distinct permissions, parser boundaries, persistence, migrations or calculations |

Challenge the combined proposal before editing. If A relies on B and B
relies on A, retain a case that still detects the fault. Check whether a
replacement runs where it matters. A Linux job may run every test while a
Windows job selects a few by name. Moving a case can silently remove its
Windows protection even when local collection succeeds.

For solo work, revisit questionable removals and describe the review as solo.
If using authorized independent review, ask for findings on the same source
state. One editor reconciles the batch. Resolve disagreements from evidence
about the protected behavior. Keep uncertain cases. For an audit, return
the findings, reasons, scope and gaps. For a cleanup request, continue
through the edits and verification.

## Apply exact, reversible batches

For authorized cleanup, preserve enough state to reverse each batch without
overwriting unrelated work. Use small contextual edits or syntax-aware tools.
Match the file, enclosing suite and runner identity or source location.
Titles can collide and a parameterized declaration can generate both essential
and redundant cases. Preview automated matches and counts. On ambiguity,
parse failure, unexpected counts or source drift, leave the affected file
unchanged until reconciled.

Check for hooks, side-effect imports and setup left behind after removing
the last case. If retained tests relied on setup in a removed case, move
that setup to the appropriate fixture. Update affected fixture discovery,
imports, scripts, test-only dependencies, coverage inputs, CI selectors and
shard weights, unused-code configuration and docs.
Preserve intentional exclusions. Flag apparently unused production code
separately. A dead-code report can miss package entry points, dynamic loading,
generated uses or external consumers.

## Validate the selected scope

Run affected tests and applicable type, lint and unused-code checks as needed
between batches. Finish validation across the selected scope. Explain changes
in collected identities, counts and skipped cases. Compare failures against
the baseline and report unresolved candidates and unverified portions.

For speed claims, compare the same commands under comparable conditions.
Distinguish file timings, suite wall time and the jobs that determine CI
completion. For noisy timings, retries or changed measurement methods, use
[Measurement integrity](../../hillclimb/references/measurement-integrity.md).
One clean run cannot establish a lower failure rate.

## Source and caution

[t3code PR #22557](https://github.com/pingdotgg/t3code/pull/22557) informed the
batch review and editing approach. Its
[auth restoration](https://github.com/pingdotgg/t3code/commit/374959ebe9ec57ab4543ff1923ec68ef3065db39)
reinstated deterministic expiry, scope and credential-isolation tests.
The PR also repaired browser dependency discovery after pruning.
