---
name: change-review
description: Review a diff, branch, PR or local changes for regressions, unmet requirements and concrete maintainability problems. Assess supplied review findings and proposed repairs. Exclude whole-codebase audits and PR delivery.
---

# Change review

For review alone, return an assessment and leave the change untouched.
When repairs are authorized, respect who may edit the change and carry
the work through verification of the updated version. A verdict grants no
permission to publish, merge, deploy or accept risk.

## Establish what to review

Identify the selected change and comparison. For a branch or PR, establish
the actual base and head. For a working tree, include staged, unstaged and
relevant untracked files unless the user narrowed the scope. Distinguish
an empty change from a comparison you couldn't establish.

Capture the inputs or keep the reviewed version stable. Recheck before
concluding. If the target moves, identify which conclusions still apply
and refresh affected evidence before claiming coverage of the new version.

## Test each finding

Check both what the change does and whether it fulfills the request. Trace
affected callers, state changes and failure paths as needed. Identify a
supported requirement the change misses or a problem it introduces or
worsens. For broader improvement discovery, use
[audit-codebase](../audit-codebase/SKILL.md).

**What would make this finding wrong?** Check relevant guards, reachable
inputs, caller guarantees and contrary evidence. Omit disproved suspicions
from new findings. For supplied feedback, explain why a claim fails.
For duplication or design concerns, show the actual cost or risk of divergence.

## Challenge consequential claims

Choose a realistic input or failure that could disprove the claimed outcome.
Derive the expected result independently of the implementation. Check it
through the affected consumer or trace the path if execution is unavailable
or unsafe. For example, move a data release just beyond the decision time
and check whether the earlier prediction changes. A test using the same
calculation for its expected value can reproduce the same mistake.

Stay within existing access and review authority. Use safe fixtures for
stateful actions. Give the observed result or the exact verification gap.
When requesting a test, explain which reachable regression existing checks
miss. Separate demonstrated defects, missing proof and optional improvements.

## When relevant

- For supplied findings, review of a repair or a bounded review and repair
  loop, use [Review feedback](references/review-feedback.md).
- For requested blast radius, shared validation, changes to accepted stored
  inputs, compatibility or assumptions beyond direct callers, use
  [Impact analysis](references/impact-analysis.md).
- When the evidence, priority or required proof is unclear, or a formal gate
  applies, use [Finding standards](references/finding-standards.md).
- Review directly when sufficient. For independent review or multiple
  reviewers, use [Independent review](references/independent-review.md).

## Return the assessment

Order findings by priority. Give a precise clickable location, reachable
trigger, evidence, consequence and proportionate correction or proof request.
Identify the version and comparison. Give separate conclusions on the
requested outcomes, engineering correctness and evidence at the intended
destination. Name any unverified requirement, checks performed and limits.
A short assessment can cover all three in the caller's format.
If no findings qualify, say
"No actionable findings" and identify any incomplete required coverage.
Give a gate verdict only when requested or required.

For authorized [PR delivery](../pr-delivery/SKILL.md), pass along the reviewed
version, decisive checks, open findings and limits.
