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
| [$audit-codebase](../../skills/astra/audit-codebase/SKILL.md) | `$audit-codebase Map this repo's systems in an HTML workbench, show audit progress and improvement candidates, and let me choose what to inspect next; do not implement changes.` | Show the map and coverage, then hand back once the user has enough to choose. Continue directly through a supplied or delegated audit scope. A bounded question can use a short source-backed answer in chat. | `Review this PR for regressions.` That is change-review because the subject is a fixed change candidate. |
| [$change-review](../../skills/astra/change-review/SKILL.md) | `Review this branch against main for correctness and maintainability problems introduced by the change.` | Identify the candidate, trace changed behavior through affected code, and assess whether tests cover consequential mechanisms. Return evidence-backed findings. | `Audit the whole repo for architecture debt.` That is audit-codebase because there is no selected change candidate. |
| [$pr-delivery](../../skills/astra/pr-delivery/SKILL.md) | `Create a PR for this change and merge when CI and Codex review are green.` | Reuse or create the intended PR, carry authorized corrections through CI and requested review, and merge only after current applicable evidence supports the exact head. Verify the remote result. | `Review this PR for regressions and report findings.` That is change-review; assessment alone authorizes no publication or merge. |
| [$takeover](../../skills/astra/takeover/SKILL.md) | `$takeover Finish the work in this other agent's PR, including the user's later corrections, and leave it ready for me to merge. Preserve the original contributors' credit.` | Reconcile accepted intent with the actual candidate, dirty work, and write custody; assess inherited claims, preserve attribution, and continue to the authorized endpoint through existing owners. | `Rebase this old PR onto its current base and tell me whether it is still useful.` Refresh alone belongs to pr-delivery. `Write a handoff so another agent can continue.` Packet preparation belongs to writing-for-agents. |
| [$codebase-design](../../skills/astra/codebase-design/SKILL.md) | `Decide whether this feature should extend our existing retry helper or replace the duplicated retry paths, and what can be retired.` | Inspect existing capabilities and consumers, choose the simplest suitable ownership, and return the caller transition and retirement obligations with necessary compatibility preserved. | `Implement the already-settled retry change.` Direct implementation needs no additional design phase. `Decide what users should see after a partially saved import.` Unsettled product behavior belongs to shape-work. |
| [$context-hygiene](../../skills/astra/context-hygiene/SKILL.md) | `Reconcile this repo's scattered guidance, conflicting owners, and missing test commands.` | Maintain the affected reading path from verified sources, preserve accepted meaning, and apply authorized cleanup without a separate setup phase. | `Set up agent guidance for this new repository.` That is repo-bootstrap because initial setup is requested. |
| [$controlled-delegation](../../skills/astra/controlled-delegation/SKILL.md) | `$controlled-delegation Implement the accepted retry consolidation plan with one primary worker and limited support.` | Give the worker the outcome, caller migration, and required proof. The worker chooses the implementation and handles ordinary failures. The lead resolves consequential decisions and reviews the stable candidate after custody is released. | `Implement this two-line null check.` This is direct coding. `Keep native Ultra delegation for this task.` This selects ultra-model-routing. |
| [$ultra-model-routing](../../skills/astra/ultra-model-routing/SKILL.md) | `$ultra-model-routing Keep my Sol 6.2 Ultra lead, implement this accepted change, and open the requested PR after review.` | Route each child assignment by model and effort. Use an independent Sol reviewer and recheck affected behavior after fixes. Give Astra a specific question if a consequential failure or unresolved design risk merits a second review. | `Change my default lead to Sol Ultra and install global agent configuration.` Runtime setup is outside this routing policy. |
| [$diagnosing-bugs](../../skills/astra/diagnosing-bugs/SKILL.md) | `This failure appears only under concurrent retries. Find the causal mechanism and fix it if the evidence supports a repair.` | Use targeted probes or controlled interventions when existing evidence cannot distinguish causes, adapt the investigation to results, and verify the authorized causal repair. If unresolved, identify the remaining alternatives, next discriminating observation, and limiting condition. | `The stack trace points to a misspelled variable; fix it.` An obvious local fix does not need the diagnosis workflow. |
| [$hillclimb](../../skills/astra/hillclimb/SKILL.md) | `$hillclimb Reduce p95 import latency without changing results; use comparable measurements and keep only proven improvements.` | Choose experiments, check unchanged results, and confirm gains on representative imports. Use fresh measurements if variability or tuning could change the result. | `Check whether batching 100 records is faster than 10 before choosing a design.` This asks for a bounded prototype. |
| [$parallel-implement](../../skills/astra/parallel-implement/SKILL.md) | `$parallel-implement These three checkouts are still in use. Coordinate them and integrate each branch when its owner finishes.` | Confirm checkout identities and writer custody, land released work one change at a time, refresh affected evidence, and verify the combined result and checkout disposition. New work may start in isolated checkouts from the verified target. | `Integrate and clean up these already-finished branches.` Use git-cleanup for retained branch integration and disposition. |
| [$prototype](../../skills/astra/prototype/SKILL.md) | `Run a bounded experiment to determine whether SQLite WAL mode preserves the concurrency behavior this design needs.` | Choose and adapt a faithful experiment, repair ordinary probe failures, and return decisive evidence or a precise gap with any requested artifacts. Multiple runs may support the same bounded decision. | `Keep tuning database settings until p95 is under 50 ms.` That is hillclimb because it requests iterative optimization. |
| [$repo-bootstrap](../../skills/astra/repo-bootstrap/SKILL.md) | `$repo-bootstrap Set up agent guidance for this new repository using its actual commands and local constraints.` | Establish a useful reading path and initial guidance, preserving existing decisions without requiring a standard document tree. | `The repo's guides disagree about test commands; reconcile them.` That is context-hygiene because existing context needs maintenance. |
| [$research](../../skills/astra/research/SKILL.md) | `Compare the documented retry guarantees of SQS and Pub/Sub and recommend which fits these constraints.` | Inspect decisive source material, investigate credible counterevidence without forcing disagreement, and deliver a supported comparison with material uncertainties and coverage limits. Choose methods and depth for the question. | `Benchmark both clients in this repo to observe actual throughput.` That requires a new observation, so use prototype for a bounded experiment. |
| [$resolving-merge-conflicts](../../skills/astra/resolving-merge-conflicts/SKILL.md) | `Resolve the conflicts in this active rebase and continue it, preserving both intended changes.` | Observe the active Git operation, reconcile intended combined behavior, prove the resolved candidate, and reach only the authorized endpoint. | `Merge feature-x into main from a clean worktree.` Starting an ordinary integration is not conflict resolution. |
| [$shape-work](../../skills/astra/shape-work/SKILL.md) | `$shape-work Brainstorm a better failed-import workflow with me, challenge the scope, and write the agreed spec.` | Use an adaptive interview to settle goals, scope, behavior, and acceptance; deliver the spec and reconcile affected current decisions while leaving implementation methods open. | `Choose whether retry state belongs in the service or repository layer.` That is codebase-design because the question is technical ownership. |
| [$ticketing](../../skills/astra/ticketing/SKILL.md) | `$ticketing Turn this accepted CSV export idea into bounded draft tickets with acceptance and dependencies.` | Select the requested assessment/cleanup or decomposition/publication effects; preserve current tracker meaning, active claims, useful existing work, and truthful readiness. A clear idea needs no prior triage or formal spec. | `Implement these tickets in separate worktrees and integrate them.` Coordination across active checkouts belongs to parallel-implement when requested. `Help decide what this export should do.` Unsettled meaning belongs to shape-work. |
| [$test-cleanup](../../skills/astra/test-cleanup/SKILL.md) | `$test-cleanup Clean up this suite: remove useless tests, consolidate overlapping coverage, organize the remaining cases, and reduce avoidable setup cost.` | Judge candidates against supported behavior, remove low-value checks, consolidate and organize useful cases and fixtures, preserve distinct failures and test independence, reconcile collection after moves, and report verification and any measured savings. | `Implement the CSV export feature and add its regression tests.` Ordinary feature test authoring and its brief local completion check do not initiate a full cleanup workflow. |
| [$verification-harness](../../skills/astra/verification-harness/SKILL.md) | `$verification-harness Improve our launch and driver tools so agents can exercise the app, CLI, and MCP interface repeatably and capture reliable results.` | Reuse or improve repository tooling, choose methods for the requested surfaces, demonstrate the capability against the intended product, and preserve meaningful assertions, evidence, and resource ownership. | `Run the existing CLI smoke test and report the result.` Routine verification needs no tooling workflow. |
| [$wizard](../../skills/astra/wizard/SKILL.md) | `$wizard Help me enter the private API key through my terminal so you can resume the integration work; keep the key out of this chat and your tool output.` | Complete the setup, give the human the private step, then use a safe application check to verify readiness and resume. | `Build a reusable driver for the same flow with an isolated test account.` Agent-operated product tooling belongs to verification-harness. |
| [$writing-for-agents](../../skills/astra/writing-for-agents/SKILL.md) | `Rewrite this AGENTS.md section so a fresh coding agent knows when to run the project-specific verifier.` | Preserve intent, receiver context, authority, and completion evidence while leaving valid methods open. | `Ask the worker to fix the typo in this file and report the change.` Routine dispatch uses the owning workflow directly and needs no separate instruction-authoring phase. |
| [$git-cleanup](../../skills/astra/git-cleanup/SKILL.md) | `$git-cleanup Organize this repo's branches. Retire branches whose work is already integrated and tell me which branches still need to stay.` | Identify what is safe to retire and what still has a purpose, preserve active checkouts and unique work, and verify the requested local and remote cleanup. | `Commit and push these approved changes.` Routine publication needs no branch-cleanup workflow. `Resolve this active rebase conflict.` That belongs to resolving-merge-conflicts. |
| [$portfolio-presentation](../../skills/astra/portfolio-presentation/SKILL.md) | `$portfolio-presentation Make this project's README, results report, and charts clear to hiring managers and visitors who have never seen the project.` | Open with the problem, contribution, result, and direct evidence. Give readers a path to the decisions and limits. Check access and reconcile claims across the requested rendered surfaces. | `Rewrite this one resume bullet more concisely.` An isolated wording edit stays direct. `Improve the model's held-out performance.` That is analysis or implementation work, not presentation. |

## Test-cleanup bulk requests

`$test-cleanup Purge low-value tests across the server and web suites, preserving
auth, persistence, and protocol regression coverage.` selects the
[bulk-pruning branch](../../skills/astra/test-cleanup/references/bulk-pruning.md).
Apply a common rubric, review proposed deletions, use exact reversible edits,
reconcile affected setup and configuration, and validate the retained suite.
Independent review can help when delegation is authorized. A request to identify
purge candidates without editing returns findings. `Make CI faster` alone does
not authorize deleting tests or selecting a repository-wide purge.

## PR refresh, delivery, and review branches

`Bring this old PR up to date with its current base and update its branch` selects
pr-delivery's [refresh branch](../../skills/astra/pr-delivery/references/refresh-existing-pr.md).
Assess intent and changes since divergence before replaying commits. A read-only
request to assess the same PR ends with a supported disposition and does not
authorize fetching, rebasing, pushing, or closing it. Neither request alone
selects takeover or branch cleanup.

`Finish this change, open the PR, fix CI and requested review findings, and merge
when the repository gates pass` requests delivery through an authorized merge.
`Do the same preparation, but leave the PR ready for me to merge` selects the
human-merge endpoint, including checking existing auto-merge and queue state.
`Merge it, sync my checkout, install the update, and clean up the branch` extends
delivery through verified local sync, installation, and the requested cleanup.
Use [delivery endpoints](../../skills/astra/pr-delivery/references/delivery-endpoints.md)
for those branches. `Open a PR` alone does not request monitoring or merge.

`Review this candidate with the three provider models I named` selects the
multiple-reviewer branch of [independent review](../../skills/astra/change-review/references/independent-review.md),
subject to actual availability and model policy. `Review and repair this change in
a bounded loop` uses [review feedback](../../skills/astra/change-review/references/review-feedback.md),
which loads the same finding standard as fresh review. Neither scores, consensus,
nor a spent review budget establishes acceptance, and review-only work remains
read-only. Routine review does not automatically recruit a council or select a
model-specific loop.

`Review this PR and tell me whether it passes the required gate` uses
[Finding standards](../../skills/astra/change-review/references/finding-standards.md).
No actionable findings does not imply complete required coverage; a pending
consequential risk decision is reported as needing owner decision, not a pass.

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

- `$shape-work Record our accepted retry-state design as an ADR.` captures the
  settled rationale and applicability without reopening architecture or requiring
  a feature interview.
- `$shape-work Reconcile what "complete" means in this spec, domain record, and ADR.`
  resolves the consequential meaning and reconciles its affected current owners.
- `Turn this agreed spec into an implementation plan.` belongs to the execution
  lead, using controlled-delegation when selected; it does not require another shaping
  interview.
- `Find and fix stale commands and scattered repository guidance.` belongs to
  context-hygiene. Broader context cleanup does not become shaping merely because
  some documents are ADRs.

## Ticketing input branches

`$ticketing Draft tickets for the CSV export idea we just agreed, including its
dependencies.` can proceed from a sufficiently clear conversation without a formal
specification. The draft must carry the agreed facts or point to an accessible
shared source. `Help me decide what this export feature should do` belongs to
shape-work while consequential behavior is unresolved; independent settled parts
can still be decomposed when ticketing is requested.

## Ticketing assessment and cleanup branches

`$ticketing Show which tickets need attention; do not change them` returns a
read-only overview with useful priorities and coverage limits. A request to clean
up the same queue can apply supported corrections within its authority. Existing
ready tickets remain eligible for assessment; their active claims and assignments
must be preserved unless a coordinated change is authorized. One item needing
deep investigation does not prevent independent cleanup of the rest. Assessment
or cleanup alone does not authorize ticket creation or decomposition.

## Wizard delivery and continuation branches

`$wizard Write a script I can run later to enter this key privately` ends with
the checked procedure and exact run command. For a simple sign-in that unblocks
authorized integration work, give the human the existing login action and use
a safe check of the application for the intended target. A brief acknowledgement
can signal when to run the check. If the host cannot verify private terminal
launch, give the human the exact command to run privately.
