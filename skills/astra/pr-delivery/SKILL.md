---
name: pr-delivery
description: Create, update or refresh a pull request, check its status, follow CI and review, prepare it for human merge or carry out an authorized merge. Exclude technical review alone and routine Git operations.
---

# PR delivery

## Know where to stop

Follow the user's request through every authorized result. Combine the rows
that apply. Keep that scope across turns unless the user changes it.

| Request | Completion check |
| --- | --- |
| Check status | Report the current remote state once. |
| Open or update a PR | Verify publication on the intended PR. |
| Watch CI or review | Observe and report the requested result. |
| Fix CI or review findings | Verify supported corrections, publish within scope and recheck affected results. |
| Prepare for human merge | Verify readiness and leave the PR open and unmerged. |
| Merge when ready | Confirm the authorized merge on the target branch. |
| Sync, install or clean up afterward | Verify each requested effect at its destination. |

Monitoring alone authorizes observation. Repairs, publication, replies,
thread resolution and merging each need authority from the request or
applicable workflow. Preserve unrelated work and respect who may edit.
History rewrites, cleanup and risk acceptance require their own authority.

## Establish the target

Confirm the repository and branches through the hosting service. Reuse the
intended PR if it exists and identify its exact head. Before publishing,
compare local changes with the intended base and any published head. Check branch
protections when choosing between a direct push and a PR. If policy requires
a PR, preserve the changes and use that route within existing authority.

- To reassess or update an old branch, use [Refresh an existing PR](references/refresh-existing-pr.md).
- If the PR must stay unmerged, check auto-merge and queue state **before**
  any action that could trigger a merge. Use [Delivery endpoints](references/delivery-endpoints.md)
  for safeguards and human handoff. Pause the dependent action if the
  unmerged outcome cannot be protected within scope.

## Publish the requested change

Verify the changed behavior through the relevant interface within existing
permissions. Stage, commit and push only authorized work.
Write the title and description for a reviewer
without the chat history. Explain the problem, resulting behavior, decisive
checks and limits. Update them if scope changes. Preserve contributor credit.
Check public text and attachments for private details. Verify quantitative
claims and any requested model attribution.

Read back the PR, base, head and requested changes. Follow host requirements
for attaching the PR to the chat. After any ambiguous remote action, check
what actually happened before retrying.

## Check CI and review

Establish which checks and reviews the user and repository require. Match
each result to its revision and applicable run. Distinguish pending, missing,
unavailable, failed and passed checks. Investigate empty lists, contradictory
summaries and superseded attempts before claiming success. Confirm requested
hosted reviews actually finished on the applicable revision. Passing CI
or silence cannot establish that.

Use [change-review](../change-review/SKILL.md) for technical assessment and
[Review feedback](../change-review/references/review-feedback.md) for supplied
findings. For GitHub comments, replies or resolution, use
[GitHub review threads](references/github-review-threads.md). Apply the same
coverage and remote verification standards on other hosts.

Use [PR monitoring](references/pr-monitoring.md) when follow-through requires
waiting. After a head or base change, reuse applicable evidence and confirm
which remote results still apply. For authorized updates, rerun affected
local checks, publish within scope and recheck affected CI and review.

## Merge and confirm

Immediately before merging or entering a queue, confirm merge authority
and refresh the base and exact head. Verify that the host permits that step
and all checks and reviews required at this stage are satisfied. Resolve
remaining findings or obtain the responsible owner's decision. Guard the
action with the expected head where supported. If it moves, reassess.
Follow the authorized method and branch protections.

Verify checks that run only after queue entry against the queued integration.
Queued or automatic merges remain pending until the host confirms completion.
If mergeability is unknown, refresh it before acting. For active conflicts, use
[resolving-merge-conflicts](../resolving-merge-conflicts/SKILL.md) within scope.

Read back the remote PR, merged revision and target branch. Confirm the
target contains the change using evidence appropriate to the merge method.
Allow for later commits. Continue with [requested work after merge](references/delivery-endpoints.md#complete-requested-work-after-merge).

Report the PR link, relevant revisions, checks, reviews and requested results.
Distinguish local fixes from published changes. If blocked, finish independent
authorized work and identify what remains and how to resume.
