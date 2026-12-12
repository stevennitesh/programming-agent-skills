# Impact analysis

Identify the affected workflows and the assumptions that could change the
verdict. Follow each far enough to confirm or rule out a failure. Use the
applicable contract, source, focused check or running product. Reuse valid
evidence and state which properties a substitute bypasses.

## Follow behavior across boundaries

Trace what the producer emits, what the boundary validates and what the
consumer assumes. Consider generated configuration, stored or wire formats,
external consumers and lifecycle ordering where a symbol search falls short.
Both sides can declare `int | None` while a consumer turns unknown into zero.

When several operations or states share a changed path, compare the required
outcomes for materially different cases. For example, recovery after an
interrupted update may need to restore the old version. Recovery after a
committed update may need to keep the new version and finish cleanup.
A success status alone cannot tell which version survived.

## Shared validation and stored inputs

Check affected callers. Separate rules about data integrity from eligibility
for a particular operation. Establish which previously supported inputs must
still work and which need migration.

If fixtures changed to satisfy stricter validation, check whether they
represented supported data. Where that workflow remains supported, require
a regression case using the previous input that would expose the break.
Passing only migrated fixtures leaves compatibility unverified.

## Evaluate the evidence

For a material test claim, check that the test runs in the relevant setting,
exercises the mechanism and asserts the required effect. Counting retries
can miss a duplicate write. Request the smallest faithful check that would
distinguish the outcomes if existing evidence falls short.

Report confirmed risks, important assumptions checked and cleared, and
unresolved questions. Use [Finding standards](finding-standards.md) to
distinguish supported findings from coverage limits.
