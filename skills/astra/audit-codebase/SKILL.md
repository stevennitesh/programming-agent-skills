---
name: audit-codebase
description: Find evidence-backed improvements in an existing codebase. Answer a focused audit question, map systems and dependencies, or conduct a resumable whole-repository audit with an interactive HTML atlas. Exclude review of a specific change and unrequested implementation.
---

# Audit codebase

## Choose chat or an atlas

Honor the requested scope and output. Answer bounded questions in chat when
a focused check suffices. Keep text-only or no-write assessments in chat,
including whole-repository audits. For a fixed diff or PR, use
[change-review](../change-review/SKILL.md).

Use an atlas for maps, guided exploration, whole-repository audits or work
that needs a durable record. Atlas writes cover the managed report and this
invocation's temporary files. Product changes, revised requirements, tracker
publication, commits, merges, releases and deployment require their own authority.

- For a new atlas, [map ownership and dependencies](references/atlas.md#map).
- To resume, [inspect the relevant work](references/maintenance.md#inspect-the-relevant-work).
  Check ownership drift and changed evidence before reusing conclusions.
- For a selected proposal, [analyze the candidate](references/atlas.md#analyze-one-selected-candidate).
  Analysis alone authorizes no implementation.

## Investigate the selected scope

Use a supplied or delegated scope directly. For atlas publication, prepare
the [audit packet](references/audit-packet.md) before investigating a subsystem.
Recent changes can help prioritize investigation within scope. For authorized
delegation, separate hypotheses or owners and retain attributable evidence.

Trace accepted behavior through actual callers. Check counterexamples and
distinguish observations, measurements and predicted benefits.

When a failure could recur, follow the underlying requirement across ownership
boundaries. Identify other implementations, callers and workflows that could
fail for the same reason, even when the first defect looks local. Investigate
each materially distinct case in scope. Revisit earlier subsystem conclusions
if their evidence leaves this failure untested. Explain which cases are
affected, which are protected and why, and which remain unverified. Flag
relevant cases outside the requested scope without expanding it.

For a systematic audit, including a single subsystem, consider reliability,
domain, design, simplification, coding practice and performance. Use
[quality questions](references/quality-questions.md) where useful. Record
only what you inspected.

## Which improvements are supported?

Separate broken expectations, demonstrated avoidable costs, complexity that
protects requirements and missing evidence. Group related findings by cause
or remedy. Explain the consequence of leaving each problem in place.

Pursue the smallest deciding check available within scope. For each material
gap, explain what remains unknown, why work stopped, who deferred it and
what would reopen it. Distinguish a measurement you could run locally from
missing access, original evidence or an owner decision.

## Publish and verify atlas updates

Use [guarded batches](references/workflow.md#publish-independent-results-once)
for independent results and [append findings](references/workflow.md#append-a-narrow-follow-up)
for narrow additions. Record [gap decisions](references/workflow.md#record-evidence-gap-decisions)
separately from [fixes and delivery](references/maintenance.md#record-fixes-and-delivery).
For display labels alone, [edit presentation](references/maintenance.md#edit-presentation-without-another-audit).
[Check and preview](references/maintenance.md#check-and-preview-the-report) the
published report. Its controls navigate or copy selections without executing them.

## Finish the requested scope

Before publishing each subsystem audit and before concluding a systematic
audit, check what could still overturn your conclusions. Compare the evidence
with the material requirements, distinct execution paths, failure conditions
and recurring patterns in scope, including paths unrelated to known findings.
Revisit assumptions that rest on a sample or on tests that would pass even
if the assumption were false. Answer remaining questions wherever authorized
local checks can decide them. Identify any remaining gaps.

Report investigation coverage separately from finding status. Passing tests
or resolving every known finding does not establish full coverage.

- For guided exploration, hand back once the user can choose the next scope.
- For a whole-repository audit, account for every mapped subsystem and review
  exclusions. Continue without another selection. Distinguish current inspection,
  unaudited areas, unexamined dimensions, changed evidence and unresolved gaps.
- For authorized fixes, complete and verify the selected work. Identify any
  outstanding implementation or delivery separately from evidence gaps.

Lead with the strongest supported recommendation and why it comes first,
or explain why no change is justified. Give decisive evidence and limits.
For atlas work, include the report path and relevant selectable IDs.
