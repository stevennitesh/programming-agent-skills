# Final review

Use before opening an authorized PR under Ultra routing or when the user
requests this method. Honor the user's review arrangement.

## Start with one independent review

Run relevant deterministic checks first. Give a fresh, read-only reviewer
the candidate and base. Default to the Sol review route in
[Shared model routing](../../controlled-delegation/references/model-policy.md).
Follow [Change review](../../change-review/SKILL.md) for independence, findings
and repair verification. For follow-ups, compare repairs against the version
the reviewer last saw and revisit open findings.

## Scope a second review to the risk

After addressing initial findings, involve Astra only when a credible risk of
consequential failure or an unresolved design question merits a second review.
Choose a fresh reviewer independent of the design, implementation and integration
under review. Give them the updated candidate, a specific question and the
evidence to look for. For example, can a checkout replaced after the final
status check still reach removal?

## Finish on the delivery candidate

Immediately before opening the PR through [pr-delivery](../../pr-delivery/SKILL.md),
confirm that the review covers the intended head and base. If either changed,
refresh affected checks and review coverage. Use a fresh reviewer if a material
change exceeds the original review scope.

Report the final candidate, coverage, decisive checks and limits. If a required
reviewer is unavailable or required coverage is incomplete, identify the gap
and leave the PR unopened. The lead retains final acceptance.
