---
name: codebase-design
description: Choose how to reuse, extend, consolidate, replace or retire code when ownership, interfaces, dependencies or compatibility affect the design. Exclude product and domain decisions, settled implementation and repository-wide audits.
---

# Codebase design

Start with the requirement or cost driving the decision. Compare credible
options under the same requirements, including keeping the current design
or making the smallest useful extension. What gets simpler and for whom?

## Follow a real caller

Trace how an existing caller uses the code. Include errors, ordering, side
effects and state transitions that matter to the caller. Distinguish supported
behavior from accidental dependencies. Put each rule where it can be enforced.

Imagine removing the abstraction under consideration. What work disappears?
Which decisions, checks or coordination would move into callers?
A single caller can justify a boundary that protects an invariant or isolates
an external dependency.

Consolidate rules that must change together. Similar code can stay separate
when the policies differ. Test the distinction against a plausible failure
or the next likely change. Compare the work across callers, state,
configuration, dependencies, failure handling and verification. A smaller
diff can still leave more work for every caller.

## Check what each operation requires

Before tightening shared validation, trace each affected caller. Separate
data integrity rules from the requirements of each operation. For example,
a migration tool may need to read an older record that a new run must reject.
Both should reject a record with a malformed checksum.

When validation affects stored data, identify which inputs remain readable
and which require conversion. Name a regression check through the affected
callers using a previously supported input. Testing only converted data can
hide a compatibility break.

For shared state, caches, access controls, external interfaces, stored data,
replacement or migration, use the relevant section of
[Integration decisions](references/integration-decisions.md).

Reuse evidence that still applies. If a missing observation could change the
choice, use [prototype](../prototype/SKILL.md) within scope. Limit conclusions
to the conditions exercised. Involve the product or domain owner when a
choice would change agreed behavior, scope, risk tolerance or guarantees.

## Use or return the decision

For design alone, recommend a change, explain why the current design should
stay or identify the precise unresolved choice. Leave code untouched. During
authorized implementation, apply the decision and continue.

Explain the decisive tradeoff and material assumptions. Include affected
callers, migration, retirement and verification where relevant. Justify any
old path that must remain.

Use the existing deliverable. To record a settled decision on request, use
[Domain meaning and decision records](../shape-work/references/domain-modeling.md).
