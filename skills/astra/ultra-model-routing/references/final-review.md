# Final review

Use before opening an authorized PR under Ultra routing or when the user
requests this method. Honor the user's review arrangement.

## Establish primary coverage

Run relevant deterministic checks first. Give a fresh, read-only reviewer
the candidate and base. Use the primary review route in
[Shared model routing](../../controlled-delegation/references/model-policy.md)
for the initial review and delegated rechecks.
Follow [Change review](../../change-review/SKILL.md) for independence, findings
and repair verification. For any further rounds apply the [review budget
and recheck rules](../../change-review/references/review-feedback.md#bounded-review-and-repair-loops)
across reviewers and versions.

## Scope a second review to the risk

Follow the shared policy for a selective T3 second opinion. In standalone
Codex, use the primary review route for any authorized additional assessment.
When a consequential risk is known up front, independent reviewers can work
in parallel on the same candidate within staffing limits. If the risk emerges
later, use a fresh assessment within the remaining rounds. Use the architecture
route for adjudication or design advice.

Choose a reviewer independent of design, implementation and integration.
Give them a specific question and evidence to check. For example, can a
checkout replaced after the final status check still reach removal?

## Finish on the delivery candidate

Immediately before opening the PR through [pr-delivery](../../pr-delivery/SKILL.md),
confirm that the review covers the intended head and base. If either changed,
refresh affected checks and review coverage. Use a fresh reviewer if a material
change exceeds the original review scope.

Report the final candidate, coverage, decisive checks and limits. If a required
reviewer is unavailable or required coverage is incomplete, identify the gap
and leave the PR unopened. The lead retains final acceptance.
