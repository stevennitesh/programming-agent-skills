# Astra skill selection examples

Use these pairs to check whether an agent can distinguish neighboring requests.
The [catalog](../../README.md#find-the-right-skill) lists invocation modes.
Each skill's description guides discovery and its `SKILL.md` owns execution.
Keep one row per Astra skill. Change a pair when its boundary changes.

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

## Follow-ups that change the outcome

These short cases exercise choices a single request can leave ambiguous.

### Evidence and planning

- `Refresh the comparison using figures available on June 30.` Research
  checks when each input became available, preserves the agreed method and
  separates later revisions. A missing figure stays missing.
- `Record our retry decision in an ADR.` Shape-work captures the rationale.
  `Plan the implementation.` The execution lead can use the settled decision.
- `Actually, imported records must keep their current retry behavior.`
  Reconcile affected work and checks with the active worker. A worker's
  suggestion to change behavior still needs a decision from the owner.
- `Show what changed in the backlog.` Assess only. `Clean up duplicates.`
  Correct supported cases while preserving active claims. `Split the export
  into tickets.` Draft them. `Publish those drafts.` Verify dependencies and
  report which issues can start.

### Guidance and verification

- `Audit this skill for missed triggers.` Return findings and suggested
  wording. `Make those changes.` Edit and check the source. Installation
  requires its own request.
- `Summarize this chat for tomorrow.` Prepare a handoff. `Why did these
  agents keep reporting success too early?` Use a [session retrospective](../../skills/astra/context-hygiene/references/session-retrospective.md).
  `Review our saved memories.` Assess them without writing updates.
- `Make CI faster.` Preserve coverage. `Audit both suites for redundant
  tests.` Identify what would catch each failure. `Purge redundant tests
  across both suites.` Check the [combined removals](../../skills/astra/test-cleanup/references/bulk-pruning.md)
  and verify what remains.
- `Prepare a key-entry script for later.` Test with dummy input.
  `Help me switch keys and finish the integration.` Keep entry private,
  verify readiness through a safe application check and resume the task.

### Interrupted work, review and delivery

- `Continue where we left off.` Resume the current task. `Finish another
  agent's export.` Check its run and write ownership before retrying.
- `Fix the conflict but leave it unstaged.` Git may still show unmerged
  paths. `Resolve this revert without committing.` Preserve the prepared
  index and [remaining operation](../../skills/astra/resolving-merge-conflicts/references/operations.md#no-commit-and-empty-replays).
- `Is this old PR still useful?` Assess it without changing refs.
  `Update its branch.` Check the current intent and base before
  [refreshing](../../skills/astra/pr-delivery/references/refresh-existing-pr.md).
- `Summarize unresolved threads.` Retrieve the discussion without replying.
  `Is the reviewer right?` Check the [claim and remedy](../../skills/astra/change-review/references/review-feedback.md)
  separately. `Fix valid findings and re-review for up to two rounds.`
  Track each repair and report what remains when the budget ends.
- `Does it pass the required review gate?` Missing evidence leaves the gate
  incomplete even with no findings. Only an owner can accept residual risk.
- `Review with the three provider models I named.` Check availability and
  the calling workflow's permissions for [independent review](../../skills/astra/change-review/references/independent-review.md).
  Assess each claim on its evidence. A majority vote cannot settle a disputed
  finding. An ordinary review can proceed directly.
- `Check CI.` Report once. `Watch until it finishes.` Follow the run.
  `Push but leave it open.` Check auto-merge and queue state first.
  `Merge, sync and install.` Verify each [requested destination](../../skills/astra/pr-delivery/references/delivery-endpoints.md).
