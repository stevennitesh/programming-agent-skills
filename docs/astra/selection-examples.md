# Astra skill selection examples

These are canonical **selection boundary** examples for the current managed Astra
pack. They help maintainers and reviewers distinguish a skill's intended request
from its nearest realistic non-match.

They are not complete procedures or an additional router. Each
[skill entry point](../../skills/astra/) remains the execution authority, and the
frontmatter description remains the host-facing discovery contract. For
explicit-only skills, the canonical request includes the skill handle. For
automatically selectable skills, the request is shown in ordinary language.

| Skill | Canonical request | Expected behavior | Nearest non-match |
| --- | --- | --- | --- |
| [$audit-codebase](../../skills/astra/audit-codebase/SKILL.md) | `$audit-codebase Map this repo in an HTML atlas and let me choose what to inspect next.` Then `Audit the whole repository using that atlas.` | Hand back after the requested map. On the follow-up, cover every mapped subsystem without another selection. Identify uninspected areas, who deferred material gaps and when to revisit them. Answer focused questions in chat. | `Review this PR for regressions.` Use change-review for a fixed change. |
| [$change-review](../../skills/astra/change-review/SKILL.md) | `Review this branch against main. Does it implement the issue and preserve existing behavior?` | Identify the versions, check for omissions and regressions, and challenge each suspected problem against the surrounding code and tests. Return supported findings and coverage limits. | `Audit the whole repo for architecture debt.` Use audit-codebase for discovery beyond a selected change. |
| [$pr-delivery](../../skills/astra/pr-delivery/SKILL.md) | `Open a PR for this change and merge when CI and Codex review pass.` | Reuse or create the intended PR. Confirm applicable checks and review for the current version. If a queue is required, follow the queued checks through the confirmed merge. | `Review this PR for regressions and report findings.` Change-review assesses the change without publishing or merging. |
| [$takeover](../../skills/astra/takeover/SKILL.md) | `$takeover Finish the other agent's PR #42 using my latest corrections. Preserve contributor credit and leave it ready for me to merge.` | Confirm the source, local edits and write ownership. Check automation before an update could trigger a merge. Verify the fixes and credit, then confirm the PR is ready and still open or report the blocker. | `Rebase this old PR onto its current base.` Refresh alone belongs to pr-delivery. `Write a handoff so another agent can continue.` Use writing-for-agents. |
| [$codebase-design](../../skills/astra/codebase-design/SKILL.md) | `Should we extend our retry helper or consolidate the duplicated retry paths? What can we retire?` | Compare the callers' retry policies and what each would have to handle without the helper. Recommend what to share, what to keep separate and how to move affected callers before retirement. | `Implement the agreed retry change.` Proceed directly. `Decide what users should see after a partially saved import.` Unsettled product behavior belongs to shape-work. |
| [$context-hygiene](../../skills/astra/context-hygiene/SKILL.md) | `Reconcile this repo's scattered guidance, conflicting owners, and missing test commands.` | Maintain the affected reading path from verified sources, preserve accepted meaning, and apply authorized cleanup without a separate setup phase. | `Set up agent guidance for this new repository.` That is repo-bootstrap because initial setup is requested. |
| [$controlled-delegation](../../skills/astra/controlled-delegation/SKILL.md) | `$controlled-delegation Give one worker the retry consolidation, including caller migration. Compare usage with our last run.` | Establish comparable starting measurements, revision and existing edits before dispatch. Wait while the worker implements. After release, review all commits and local changes against the starting state. Explain any limits on the comparison. | `Implement this two-line null check.` Handle directly. `Keep native Ultra delegation for this task.` Use ultra-model-routing. |
| [$ultra-model-routing](../../skills/astra/ultra-model-routing/SKILL.md) | `$ultra-model-routing Continue to the next milestone locally.` Or `$ultra-model-routing Keep my Sol 6.2 Ultra lead, implement the change and open a PR.` | Preserve the lead and route child assignments. For the local milestone, verify the result and stop. Before opening the PR, get independent Sol review, involve Astra for a specific consequential risk or unresolved design question when warranted, and confirm coverage of the intended head and base. | `Check CI on the existing PR.` Use pr-delivery. `Change my default lead to Sol Ultra and install global agent configuration.` Runtime setup is outside this skill. |
| [$diagnosing-bugs](../../skills/astra/diagnosing-bugs/SKILL.md) | `This test passes alone but sometimes fails when we run tests in parallel. Find out why and fix it.` | Preserve the initial failure, distinguish a product race from test or environment problems and verify the repair under the failing conditions. If blocked, explain which causes remain and what evidence would distinguish them. | `Fix the misspelled variable in this stack trace.` Handle the obvious local fix directly. |
| [$hillclimb](../../skills/astra/hillclimb/SKILL.md) | `$hillclimb Get p95 import latency below 200 ms while preserving completion rates and imported records.` | Count timeouts and retries, verify the records and confirm the final version against the baseline on representative imports. Report the improvement and whether it met the target separately. | `Check whether batching 100 records is faster than 10 before choosing a design.` This asks for a bounded prototype. |
| [$parallel-implement](../../skills/astra/parallel-implement/SKILL.md) | `$parallel-implement These three checkouts are still in use. Coordinate them and integrate each branch when its owner finishes.` Then `Resume after the interruption. The first merge may have finished.` | Confirm checkout identities, writers and shared resources. Integrate released work one change at a time. On resume, check what reached the target before repeating work. Verify combined behavior and account for every checkout. | `Integrate and clean up these already-finished branches.` Use git-cleanup for retained branch integration and disposition. |
| [$prototype](../../skills/astra/prototype/SKILL.md) | `Can our report reader finish while a SQLite writer holds a transaction open? Try it with WAL enabled.` | Use an isolated database. Confirm the transaction stayed open during the read, check the returned data and explain what the result establishes. | `Run the existing database tests after the change.` Routine verification stays with implementation. `Keep tuning database settings until p95 is under 50 ms.` That requests hillclimb. |
| [$repo-bootstrap](../../skills/astra/repo-bootstrap/SKILL.md) | `$repo-bootstrap Set up guidance so a new agent starting at the repo root can run the API package's tests.` | Make the package rules, working directory, prerequisites and test command discoverable from the root. Check a safe first action when practical and authorized. | `The root and API guides disagree about the test command. Reconcile them.` That is context-hygiene because the existing guidance needs repair. |
| [$research](../../skills/astra/research/SKILL.md) | `Compare the documented retry guarantees of SQS and Pub/Sub with what our saved logs show. Which fits our constraints?` | Check the applicable versions and compare equivalent requests. Distinguish documented guarantees from behavior observed in the logs. Explain which limits could change the recommendation. | `Run a benchmark to compare how the clients handle retries under load.` Use prototype. `Why did our retries suddenly double?` Use diagnosing-bugs for the cause. |
| [$resolving-merge-conflicts](../../skills/astra/resolving-merge-conflicts/SKILL.md) | `Resolve the conflicts in this rebase and continue it. Keep the field rename and the new currency support.` | Confirm the rebase is active. Verify both changes through the caller, preserve unrelated work and check whether the rebase finished or remains blocked. | `Merge feature-x into main from a clean worktree.` Start the requested integration directly. `The merge finished but invoices sometimes show the wrong currency.` Use diagnosing-bugs. |
| [$shape-work](../../skills/astra/shape-work/SKILL.md) | `$shape-work Brainstorm a better failed-import workflow with me, challenge the scope, and write the agreed spec.` | Check whether a smaller change would suffice. Settle what happens to saved and rejected rows. Write the spec with observable acceptance criteria and flag any open decisions. | `Choose whether retry state belongs in the service or repository layer.` That is codebase-design because the question is technical ownership. |
| [$ticketing](../../skills/astra/ticketing/SKILL.md) | `$ticketing Draft tickets for the CSV export we agreed on. Include acceptance criteria and dependencies.` | Return drafts that preserve the agreed behavior, show what can start and explain any blockers. Leave the tracker unchanged. | `Help me decide what the export should do.` That belongs to shape-work. `Fix the export bug in issue 42.` That requests implementation. |
| [$test-cleanup](../../skills/astra/test-cleanup/SKILL.md) | `$test-cleanup Consolidate overlapping parser tests and simplify their fixtures. Keep Windows and Linux coverage.` | Keep distinct parser and platform failures. Verify that retained cases still run in the relevant jobs or identify gaps. Report the changes and checks. | `Implement CSV export and add regression tests.` Feature coverage stays with implementation. |
| [$verification-harness](../../skills/astra/verification-harness/SKILL.md) | `$verification-harness Give future agents a repeatable way to launch the dashboard, filter the rows and verify the CSV export.` | Demonstrate the documented route on the intended build. Check the filtered view and exported rows. Show that the caller receives a failure for an incorrect export. Verify cleanup and preserve required evidence. | `Run the existing dashboard export check and tell me if it passes.` Run the check directly. |
| [$wizard](../../skills/astra/wizard/SKILL.md) | `$wizard Help me enter the private API key through my terminal so you can resume the integration work; keep the key out of this chat and your tool output.` | Complete the setup, give the human the private step, then use a safe application check to verify readiness and resume. | `Build a reusable driver for the same flow with an isolated test account.` Agent-operated product tooling belongs to verification-harness. |
| [$writing-for-agents](../../skills/astra/writing-for-agents/SKILL.md) | `Rewrite this AGENTS.md section so a fresh coding agent knows when to run the project-specific verifier.` | Preserve intent, receiver context, authority, and completion evidence while leaving valid methods open. | `Ask the worker to fix the typo in this file and report the change.` Routine dispatch uses the owning workflow directly and needs no separate instruction-authoring phase. |
| [$git-cleanup](../../skills/astra/git-cleanup/SKILL.md) | `$git-cleanup Which merged branches and old worktrees can go? Read only.` Then `Clean up the ones you recommended, locally and on origin.` | Assess without changing refs. Keep branches needed by open PRs and check detached worktrees for unique commits and files. After approval, recheck the recommended candidates and verify local and remote refs, worktree registrations and paths. | `Coordinate these three active checkouts and integrate each branch as its owner finishes.` Use parallel-implement. `Commit and push these approved changes.` Handle directly. |
| [$portfolio-presentation](../../skills/astra/portfolio-presentation/SKILL.md) | `$portfolio-presentation Audit the README and charts for claims a hiring manager could misread or cannot verify.` Then `Improve the README and generated report for first-time visitors.` | Return findings and proposed corrections without edits. On the follow-up, clarify the contribution and result, fix generated content at its source and check that readers can inspect the evidence. Leave publication separate. | `Rewrite this one resume bullet more concisely.` Handle the wording directly. `Improve the model's held-out performance.` Route to analysis or engineering. |

## Research with existing evidence

- `Does this export contain one row per customer as documented?` Compare
  the documented key with the actual files. Counting duplicates stays in
  research. Leave the data unchanged.
- `Refresh last quarter's comparison using the figures available on June 30.`
  Preserve the accepted method and horizon. Check when each input was
  available. Flag missing historical inputs and show any later revisions
  separately.
- `Which version is pinned in this lockfile?` Read it directly.

## When a delegated requirement changes

`Actually, imported records must keep their current retry behavior.` During
controlled delegation, pause work affected by the correction. Reconcile the
worker's brief and checks with the accepted change. Preserve unrelated progress
and verify both imported and ordinary records on the final version.

`The worker wants to change retry behavior for imports.` A suggestion alone
leaves the accepted outcome in place. Resolve the question with the owner.

## Test-cleanup bulk requests

Both requests use [Bulk test pruning](../../skills/astra/test-cleanup/references/bulk-pruning.md).

- `$test-cleanup Audit the server and web suites for redundant tests. No edits.`
  Explain what could go, which retained cases would catch the same failures
  and what remains uncertain. Leave the files unchanged.
- `$test-cleanup Purge low-value tests from the server and web suites.`
  Review the combined removals, apply supported changes in reversible batches
  and verify retained coverage across both suites.

`Make CI faster` alone grants no permission to delete tests or start a purge.

## Takeover after an interruption

`$takeover Finish the analysis from this other agent's conversation. The
export was running when it stopped.` Match the run to the named analysis.
Follow a pending export or verify a completed one before deciding whether
to retry. If the previous writer still owns the checkout, keep it read-only
and continue independent work where possible.

`Continue where we left off` resumes the current task. Replacing a worker
in an active assignment stays with the workflow managing that assignment.

## Where conflict resolution stops

- `Explain why this cherry-pick stopped.` Inspect the operation and index
  without editing, staging or continuing.
- `Fix the conflict but leave it unstaged.` Edit only the requested files.
  Explain why Git may still list the paths as unmerged.
- `Resolve this revert without committing.` Preserve the prepared index and
  remaining sequence. Check the [no-commit guidance](../../skills/astra/resolving-merge-conflicts/references/operations.md#no-commit-and-empty-replays)
  before considering any further step.

## PR refresh, delivery, and review branches

`Bring this old PR up to date with its current base and update its branch` selects
pr-delivery's [refresh branch](../../skills/astra/pr-delivery/references/refresh-existing-pr.md).
Assess intent and changes since divergence before replaying commits. A read-only
request to assess the same PR ends with a supported disposition and does not
authorize fetching, rebasing, pushing, or closing it. Neither request alone
selects takeover or branch cleanup.

`How is CI doing?` gets one current report. `Watch CI and tell me when it
finishes` uses [PR monitoring](../../skills/astra/pr-delivery/references/pr-monitoring.md)
and leaves the code and PR unchanged. `Open a PR` alone stops after verified
publication.

`Push these fixes but leave the PR open` requires checking auto-merge and
queue state before pushing. `Fix CI and review findings, then leave the PR
ready for me to merge` also requires verifying readiness at handoff.
`Merge it, sync my checkout, install the update and clean up the branch`
extends through each verified destination. See [Delivery endpoints](../../skills/astra/pr-delivery/references/delivery-endpoints.md).

`Summarize the PR discussion and unresolved threads` uses
[GitHub review threads](../../skills/astra/pr-delivery/references/github-review-threads.md)
for retrieval only. Replies and resolutions require authorization.

`Is the reviewer right that recovery can undo a committed update? Do we need
their proposed rewrite?` uses [Review feedback](../../skills/astra/change-review/references/review-feedback.md).
Check the claim against the current code, assess the remedy separately and
leave the change untouched. For recovery paths shared by different transaction
states, use [Impact analysis](../../skills/astra/change-review/references/impact-analysis.md)
to check which version should survive each path.

`Fix the valid findings and review the updated change for up to two rounds.`
Keep finding IDs across rounds and verify each repair against the original
failure. Report unresolved items if the budget runs out.

`Review this candidate with the three provider models I named` uses
[Independent review](../../skills/astra/change-review/references/independent-review.md),
subject to availability and model policy. Ordinary review can proceed directly.
Scores, agreement and spent budgets cannot establish acceptance.

`Review this PR and tell me whether it passes the required gate` uses
[Finding standards](../../skills/astra/change-review/references/finding-standards.md).
Even with no actionable findings, missing required evidence leaves the gate
incomplete. If only risk acceptance remains, report `needs owner decision`.

## Writing instructions for agents

`Write a prompt for a coding agent to verify the dashboard's image export.`
selects writing-for-agents. Return the prompt and leave the export untouched.
`Write an image prompt for the dashboard's banner.` is a creative request.

`Audit this skill for missed triggers and suggest corrections.` calls for
findings and proposed wording. A follow-up of `Make those changes.` authorizes
the source edits and relevant checks. Installation needs separate authority.

## Context-maintenance branches

`Audit the Codex memories for this project and recommend which temporary states
should be retired; do not change anything.` selects context-hygiene's memory
branch and finishes with findings. A requested memory cleanup uses the runtime's
supported update path and distinguishes submission from active consolidation.

`Review these agent conversations and tool logs for recurring causes of wasted
work, mistaken completion, and missing context. Recommend supported improvements.`
selects the [session-retrospective branch](../../skills/astra/context-hygiene/references/session-retrospective.md).
The agent chooses relevant evidence and investigation methods, challenges the
initial explanation when warranted, and routes useful corrections to their owners.
A failed attempt can coexist with a successful task; no change or an unresolved
cause can be the right conclusion. An analysis request does not authorize its
proposed fixes or memory writes.

`Summarize this chat so I can resume tomorrow` remains a continuation handoff.
`Fix this application's intermittent import failure` remains diagnosis or
implementation; ordinary product logs alone do not select a session retrospective.

Discovering one stale command during a coding task can justify focused context
assessment within scope; it does not initiate an unrelated repository or memory
audit. A directly requested wording edit to a selected paragraph remains
writing-for-agents.

## Maintenance rule

Keep exactly one row per managed Astra skill. Update a row when a discovery
boundary materially changes; do not churn examples for wording-only edits. A
positive example demonstrates eligible intent, while the near-miss should exercise
the closest realistic boundary rather than an obviously unrelated task.

## Shaping and decision-record branches

- `$shape-work Talk through retry options for failed imports. No edits.`
  Compare the tradeoffs, recommend an approach where supported and leave
  files unchanged.
- `$shape-work Write the spec for the retry behavior we agreed on.`
  Reuse the decisions. Resolve only gaps where a wrong guess would change
  the outcome. Keep any unresolved choices visible in the draft.
- `$shape-work Change our import spec to require all-or-nothing saves. Work is underway.`
  Identify affected assignments and verification first. Coordinate the
  revision with the execution owner before changing the governing spec.
- `$shape-work Record our accepted retry-state design as an ADR.`
  Capture the settled rationale and applicability without reopening
  architecture or requiring a feature interview.
- `$shape-work Reconcile what "complete" means in this spec, domain record, and ADR.`
  Compare the outcomes under each definition. Resolve the difference using
  accepted decisions or the responsible owner and update the affected records.
- `Turn this agreed spec into an implementation plan.` The execution lead
  owns the plan, using controlled-delegation when selected.
- `Find and fix stale commands and scattered repository guidance.`
  Context-hygiene owns broader cleanup even when some documents are ADRs.

## Ticketing outcomes

- `$ticketing Show which issues need attention since our last review.`
  Report new evidence, remaining questions and coverage limits without edits.
- `$ticketing Clean up the backlog, including suspected duplicates.`
  Correct supported cases, preserve active claims and leave possible
  regressions open for investigation. Create no new tickets.
- `$ticketing Split our agreed export into tickets.` A clear conversation
  is sufficient. Carry the accepted decisions into usable drafts. A formal
  specification and prior triage are optional.
- `$ticketing Publish those drafts.` Reuse existing issues, verify the
  resulting relationships and report which tickets can start. A missing
  internal dependency does not justify asking the reporter for information.

For `Implement the tickets in separate worktrees and integrate them`,
parallel-implement owns coordination across active checkouts.

## Wizard delivery and continuation

- `$wizard Write a script I can run later to enter this key privately.`
  Check it with dummy input, give the exact command and leave the live step
  to the user.
- `$wizard Open a private terminal so I can sign in.` If the host cannot
  establish that the session is private, give the exact sign-in command for
  the user to run privately.
- `$wizard Help me switch to the new key, then finish the integration.`
  When the user says “done,” check the intended application. If a cached
  session could explain success, leave the key change unverified until
  safe evidence identifies the credential source.
- `Why does the application still return 403 after I signed in?` Investigate
  the cause. An access error alone does not establish a need for another login.
