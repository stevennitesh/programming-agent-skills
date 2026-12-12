# Using Programming Agent Skills

The [project front page](../../README.md) introduces the implementation and
demonstrated behavior. This guide covers workflow selection and host integration.
Installation and transaction recovery live in [INSTALLATION.md](../../INSTALLATION.md).

## Select a workflow

For a clear, bounded change, ask Codex to implement and verify it directly.
Use a skill when its task scope matches the work. **Request explicitly** in the
[catalog](../../README.md#find-the-right-skill) means Codex waits for an explicit
request for that workflow; natural-language requests suffice. **Automatic when
relevant** means the agent may select the skill when
the request matches its scope. Either type can be invoked by name.

Examples:

- Develop an idea into agreed behavior with [shape-work](../../skills/astra/shape-work/SKILL.md).
- Compare options with [research](../../skills/astra/research/SKILL.md).
- Investigate a difficult failure with [diagnosing-bugs](../../skills/astra/diagnosing-bugs/SKILL.md).
- Review a proposed change or check a reviewer's claims with [change-review](../../skills/astra/change-review/SKILL.md).
- Create a PR or follow it through CI and review to the requested endpoint with [pr-delivery](../../skills/astra/pr-delivery/SKILL.md).
- Ask for [takeover](../../skills/astra/takeover/SKILL.md) to finish another person's or agent's work.
- Audit or simplify an existing test suite with [test-cleanup](../../skills/astra/test-cleanup/SKILL.md).
- Maintain repository guidance with [context-hygiene](../../skills/astra/context-hygiene/SKILL.md).
- Coordinate and integrate work across active checkouts with [parallel-implement](../../skills/astra/parallel-implement/SKILL.md).

For one matching request and one realistic near-miss per skill, see the
[selection examples](selection-examples.md). A review request does not authorize
fixes, and a specification does not authorize implementation. Use the user's
existing authorization to determine what work can proceed.

## Choose testing and verification work

| You need | Skill | Result |
| --- | --- | --- |
| Audit or simplify a selected test suite | [$test-cleanup](../../skills/astra/test-cleanup/SKILL.md) | An audit explains what could change and which tests would still catch regressions. Cleanup applies and verifies supported changes. |
| Build or improve reusable tools for agents to verify product interfaces | [$verification-harness](../../skills/astra/verification-harness/SKILL.md) | A documented route demonstrated on the intended product, how failures reach the caller, coverage limits and cleanup responsibilities |
| Get help with a private sign-in, credential entry or other human-only step | [$wizard](../../skills/astra/wizard/SKILL.md) | A checked procedure for later use, a private launch where supported, or a verified prerequisite to resume work |

All three require an explicit request. Running tests or adding feature coverage
stays with the implementation; its local completion check does not invoke a full
cleanup. Choose by the deliverable, not whether a script or assertion is involved.
A bounded feasibility experiment belongs to prototype. These are separate
responsibilities, not a required testing pipeline. Harness observations remain
agent-visible; wizard private-session input/output remains with the human.

## Choose an investigation method

| You need to decide | Skill | Evidence and endpoint |
| --- | --- | --- |
| What existing documents, code or data establish | [$research](../../skills/astra/research/SKILL.md) | A supported answer or comparison with evidence and limits |
| Whether a proposed approach or interaction works | [$prototype](../../skills/astra/prototype/SKILL.md) | An experiment or demo showing what worked, what remains uncertain and how that affects the decision |
| Why a difficult failure, flaky test or slowdown occurs | [$diagnosing-bugs](../../skills/astra/diagnosing-bugs/SKILL.md) | Evidence for the cause or an explanation of what remains uncertain. Diagnosis alone leaves the product unchanged. A requested fix includes verification. |
| Improve speed, cost, accuracy, reliability or quality | [$hillclimb](../../skills/astra/hillclimb/SKILL.md) | A verified comparison with the original baseline, what was kept and whether the target was met |
| Where worthwhile codebase improvements exist | [$audit-codebase](../../skills/astra/audit-codebase/SKILL.md) | A focused answer in chat, or an atlas for mapping, guided exploration, and whole-codebase audit coverage |

Choose by the question. Recalculating throughput from existing logs can stay
in research. Running a new benchmark to decide whether a client meets a
target fits prototype, even if it takes several attempts. A hotspot alone
cannot establish a speedup, and a mitigation alone cannot establish a cause.
A recommendation or audit finding grants no new implementation authority.
Continue already-authorized combined work within its scope.

## Choose agent-guidance work

| You need | Skill | Result |
| --- | --- | --- |
| Set up or migrate agent guidance for a repository or package | [$repo-bootstrap](../../skills/astra/repo-bootstrap/SKILL.md) | A verified path to a first task, with checks run and any missing repository or host prerequisites |
| Reconcile existing guidance, review memory, or analyze agent sessions | [$context-hygiene](../../skills/astra/context-hygiene/SKILL.md) | Scoped context repairs or supported findings |
| Write or audit a selected instruction, skill, or handoff | [$writing-for-agents](../../skills/astra/writing-for-agents/SKILL.md) | A usable artifact or focused assessment |

The filename does not decide the workflow. Rewriting one selected `AGENTS.md`
section is authoring; reconciling conflicting repository guidance is maintenance.
Neither requires another setup phase. Templates are optional seeds, not a reason
to overwrite local policy. An audit alone stays read-only; a request that also
authorizes fixes continues within that scope. Memory writes still require an
explicit request, and a handoff packet does not transfer custody or message a chat.

## Choose planning or ticketing work

Choose by the unresolved decision rather than following a sequence:

| You need | Skill | Result |
| --- | --- | --- |
| Assess or clean up issues, draft tickets or publish tracker changes | [$ticketing](../../skills/astra/ticketing/SKILL.md) | Findings, drafts with dependencies or verified tracker changes |
| Explore an idea, settle behavior or clarify domain meaning | [$shape-work](../../skills/astra/shape-work/SKILL.md) | Options and tradeoffs, agreed behavior or a requested spec or decision record |
| Choose code ownership, reuse, interfaces, or migration | [$codebase-design](../../skills/astra/codebase-design/SKILL.md) | An implementable technical decision within accepted behavior |

A clear idea can go directly to tickets. A settled small change can go
directly to implementation. Neither needs a formal spec or another interview.

Assessment leaves the tracker unchanged. Cleanup can correct existing items.
Ask for drafts to review a breakdown before publication. A published ticket
can still be blocked until the recipient has the inputs and permissions to
act. Implementation requires its own authorization.

## Choose review and delivery work

| You need | Skill | Boundary |
| --- | --- | --- |
| Assess a selected change, review comments or proposed fixes | [$change-review](../../skills/astra/change-review/SKILL.md) | Review alone leaves the change untouched. Authorized fixes include verification. |
| Publish, refresh, check, monitor or merge a PR | [$pr-delivery](../../skills/astra/pr-delivery/SKILL.md) | A status request gets one report. Monitoring follows the requested conditions. Repairs and merging need authorization. |
| Inspect or resolve an active Git conflict | [$resolving-merge-conflicts](../../skills/astra/resolving-merge-conflicts/SKILL.md) | Inspection is read-only. Say whether to leave edits unstaged, stage the resolution or finish the operation. |
| Take responsibility for unfinished work | [$takeover](../../skills/astra/takeover/SKILL.md) | Identify the source and say how far to go. The agent checks who can edit and preserves contributor credit. |
| Assess or clean up existing branches and worktrees | [$git-cleanup](../../skills/astra/git-cleanup/SKILL.md) | An assessment is read-only. Request cleanup or selective integration to act on the findings. |

Review uses one [finding standard](../../skills/astra/change-review/references/finding-standards.md)
for fresh observations and supplied feedback. A reviewer can identify a real
defect and propose an unnecessary rewrite. The assessment explains both the
evidence for the defect and what correction would suffice. It also identifies
missing required checks and risks that need an owner's decision. A clean review
grants no merge authority.

Name the source and the outcome you want.

```text
$takeover Finish the other agent's PR #42 using my latest corrections.
Preserve contributor credit and leave it ready for me to merge.
```

The agent checks which edits exist only in the original checkout and whether
the previous writer has released it. If an earlier job is still running,
the agent follows that run without submitting a duplicate. Preparing a handoff
or replacing a worker in the current assignment stays with its own workflow.

For an existing PR, ask `Bring this PR up to date with its current base and
update the branch`. PR-delivery first checks whether the goal still belongs in
the current codebase. A request only to assess the PR stays read-only.

Say how far to go. `Open the PR` stops after publication is verified.
`Watch CI and tell me the result` waits and reports. `Fix the review findings
and leave it ready for me to merge` also requires checking existing auto-merge
and queue state before an update could trigger a merge.

For a longer request such as `Merge when CI and Codex review pass, then
sync main and install the update`, the agent confirms the merge and verifies
the checkout and installation separately. See [where to stop](../../skills/astra/pr-delivery/SKILL.md#know-where-to-stop).

## Present demonstrated project work

Ask [$portfolio-presentation](../../skills/astra/portfolio-presentation/SKILL.md)
to audit or improve how you present a project to first-time visitors or hiring
managers. An audit identifies what readers could misunderstand or fail to access
and suggests corrections without editing. You can request edits to the README
alone or include reports, charts and demos. The opening should explain the
problem, contribution and result and lead readers directly to evidence they can
inspect. Publication, experiments and analysis changes require separate
authorization. A single wording edit stays direct.

## Example: settle retry behavior before implementation

An import job fails after saving some records. Before changing its retry logic,
decide which records can be retried and what users should see:

```text
$shape-work Help me design retries for failed imports in this repo.
Some records may already have been saved. Clarify what can be retried safely,
what users should see, and how we will know the feature works.
```

If the behavior is already settled, ask directly for a spec or decision
record. A discussion alone leaves files untouched. You can request
implementation alongside shaping or separately. Tickets are optional.

## Repository guidance and skills

Repository guidance records verified commands, accepted behavior and local
constraints. Skills supply procedures for a selected task. Keep project-specific
facts at their repository owners; allow the agent to choose methods within those
requirements. A general engineering-contract file is not required or supplied
by repo bootstrap.

The [repository entry](../../AGENTS.md), [context](../../CONTEXT.md), and
[design brief](design-brief.md) route contributors to current owners. To review
whether one of this repository's skills still helps, use the
[skill audit prompt](skill-audit.md#reusable-prompt). Retained research and
validation records describe earlier work and do not override current instructions.

## Models and hosts

The managed integration targets Codex. Other hosts need their own skill
installation and tool integration. Model-specific [authoring evidence](design-brief.md#evidence-history-and-next-evaluation)
can suggest what to try. Check selection and results on the model and host
you use before assuming a workflow transfers.

[MLE Workflow](../../skills/extra/mle-workflow/SKILL.md) is available separately
under `skills/extra/`. Managed installation and updates cover Astra only.

## Optional model allocation

Choose one execution arrangement for the same work:

| You want | Invoke | Execution and review |
| --- | --- | --- |
| One worker owning a coherent change | [$controlled-delegation](../../skills/astra/controlled-delegation/SKILL.md) | The primary worker chooses the implementation with at most one active helper. The lead waits for decisions, blockers or agreed checkpoints and reviews the full result after release. |
| Native Ultra delegation with child model routing | [$ultra-model-routing](../../skills/astra/ultra-model-routing/SKILL.md) | Before opening an authorized PR, get one independent Sol review by default. Add a focused Astra review when a consequential risk or unresolved design question warrants it. Local work and existing PRs do not trigger this sequence on their own. |

Both preserve the selected lead and follow
[Shared model routing](../../skills/astra/controlled-delegation/references/model-policy.md),
which defines the Ultra routes for architecture, codebase design, and review.
A bounded assignment still needs substantive judgment when its rules are unsettled.
An implementation helper cannot independently review the same work.

For controlled delegation, specify any budget or comparison up front so
the lead can check limits and capture starting measurements. The lead
reviews the entire assignment against the starting revision and local edits.
You can correct requirements during execution. The lead updates affected
work and checks while preserving progress that still applies.

Add parallel-implement when requested to coordinate work across active checkouts.
It manages checkout access, integration and recovery within the agreed staffing
and budget. Using shared model routing alone imposes no team limits. Shaping,
ticketing and PR delivery remain conditional. Source edits do not install skills
or runtime configuration, and savings need comparable whole-task evidence.
