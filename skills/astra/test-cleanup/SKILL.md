---
name: test-cleanup
description: Audit or clean up an existing test suite. Remove redundant checks, consolidate overlapping cases, organize tests and reduce execution cost while preserving regression coverage. Exclude routine test runs and feature test authoring.
---

# Test cleanup

Use only when explicitly requested. Reduce maintenance or execution cost
while keeping the suite's ability to catch regressions. Leave the tests
unchanged when the evidence supports keeping them.

## Set the scope

An audit returns findings and proposed changes. A cleanup request authorizes
supported test edits without approval for each one. Preserve the test framework,
product behavior and support commitments.

A purge covers the full collected suite in the selected repository or narrower
scope. For other cleanup without a stated scope, start with tests added or
changed in this task and their helpers and fixtures. If there are none,
establish scope before deleting anything.

For a suite-wide purge, broad candidate audit or large deletion batch, use
[Bulk test pruning](references/bulk-pruning.md). For focused work, start with
the affected cases and their closest alternatives.

## Decide what to keep

**What plausible regression in supported behavior would this test catch?**
Check accepted requirements and the implementation. Consult history, configuration
or external consumers when they could change the decision.

**Which retained check would catch the same failure under the relevant
conditions?** Claim redundancy only when that check survives all proposed
changes and exercises the boundary that could fail. Keep unresolved cases
while continuing other cleanup. Failure, flakiness, slowness or a skip
alone never justifies removal.

- Retire temporary checks with no continuing purpose. Treat earlier behavior
  as obsolete only when support for it has ended. Preserve distinct failures,
  input boundaries, recovery paths and platform interactions when consolidating
  a matrix.
- Trace where expected values came from. Reading back a stub's configured
  value or calling the current implementation to generate its own expectation
  can hide defects. An independent historical calculation, external reference
  or accepted example can protect compatibility even when the code looks
  similar. For example, an older hash algorithm can expose a change in file
  ordering that breaks existing manifests.
- Remove assertions guaranteed by setup. Rewrite weak checks when the
  behavior still needs protection. Judge mocks, snapshots, internal checks
  and negative assertions by the contract they enforce. An exact export name
  or the absence of a duplicate write can matter. Keep retained scenarios
  individually runnable and identifiable.

For an audit, return the proposed decisions, supporting evidence, remaining
coverage and any gaps. Leave the suite unchanged.

## Apply and verify authorized changes

Share costly setup only when it resets reliably between independent tests. Check
implicit discovery, hooks and other consumers before removing test helpers
or fixtures. Never weaken assertions, lower thresholds or add skips or
expected failures to obtain a pass. Correct stale expectations against
established requirements. Report out-of-scope product bugs separately and
continue unaffected work.

Run affected tests and required checks. After removals, moves or consolidation,
reconcile collected scenarios with intended changes. Check that replacement
tests actually run under relevant CI selectors, platform conditions and skip
rules. Broaden validation for shared fixtures, configuration or uncertain
impact. Use applicable baseline results to distinguish pre-existing failures.

If a consequential rewrite might miss a defect, try a known failing example
or an isolated temporary fault when practical. Prevent external effects and
data loss, restore the exact prior state and disclose any remaining uncertainty.

Report changes and reasons, retained protection, checks and limits. Group
similar removals and state how much of the requested scope was verified.
Claim runtime savings only from comparable measurements.
