# Astra skills pack design brief

This brief owns the design and composition of [Astra](../../skills/astra/).
Individual skills own execution. For a maintenance decision, start with the
[one-skill audit](skill-audit.md). For a task, use the [catalog](../../README.md#find-the-right-skill).

## Purpose and philosophy

Make the agent more useful on real work. A workflow should help it reach an
accepted outcome, respect a decision it could not infer, or avoid a credible
failure. Leave ordinary work direct. Adapt [outside techniques](../../ACKNOWLEDGMENTS.md)
selectively when they solve a problem here.

## What earns a place

Ask what would change if the skill disappeared while the request, tools,
permissions and project context stayed the same. Distinguish two sources of
value, even within one skill.

- **A capability gap.** A method, reference or tool helps with work the agent
  struggles to complete reliably. Revisit it when the model, host or tools
  change. A useful script can survive the retirement of its tutorial.
- **A workflow choice.** The user wants a particular result, authority boundary,
  handoff or standard of proof. Preserve that choice while it applies, even if
  the model sometimes honors it unaided. Keep project-specific facts with the
  project and shared rules with the owner that can maintain them.

| Decision | When it fits |
| --- | --- |
| Keep | The skill has a distinct job, agents can find the needed guidance, and no specific change would improve it. |
| Improve | The job matters, but a request is misrouted, a necessary detail is hard to find, or the method adds work or misses a real failure. Fix the cause. |
| Merge | Another owner can serve the same intent and preserve the required result, permissions and checks. Show where the former requests will go and what the combined skill can omit. |
| Retire | Direct work or an existing owner already covers the useful behavior. Account for dependent callers, resources and obligations before removal. |

Shared vocabulary or repeated steps alone are weak reasons to merge. A request
to review a PR and a request to publish it can reuse evidence while granting
different authority. Share the relevant reference if both entry points still
matter. Rare recovery steps can protect consequential work. Frequency, word
count and lack of measurements alone cannot decide retirement.

Write descriptions around the intent that selects the skill and its closest
confusing alternative. Every description competes for attention. Keep common
decisions in `SKILL.md` and link conditional details where the reader can
recognize the need. State the outcome, constraints and evidence of completion.
Prescribe a method only where an obligation, dependency or fragile operation
requires it. Prefer an existing mechanical check to repeating its rules.

Remove generic reminders and obsolete workarounds. Preserve applicable safeguards
for shared validation, persisted inputs, writer custody and review evidence.
When adapting to one model or host, isolate the specific failure and check
whether the workaround still helps before applying it more broadly.

## Composition and ownership

| Decision or responsibility | Current owner |
| --- | --- |
| Local commands, facts, conditional pointers | Repository `AGENTS.md`, `CONTEXT.md`, and `docs/agents/` |
| Initial repository guidance and requested setup migrations | [Repo bootstrap](../../skills/astra/repo-bootstrap/SKILL.md) |
| Ongoing repository context, durable memory, and requested agent-session retrospectives | [Context hygiene](../../skills/astra/context-hygiene/SKILL.md) |
| Selected instruction artifacts, skills, prompts, and handoffs | [Writing for agents](../../skills/astra/writing-for-agents/SKILL.md) |
| User alignment, specifications, domain meaning, and durable decision capture | [Shape work](../../skills/astra/shape-work/SKILL.md), including affected document reconciliation |
| Code reuse, ownership, simplification, integration, and retirement decisions; empirical feasibility | [Codebase design](../../skills/astra/codebase-design/SKILL.md) for the design decision and [prototype](../../skills/astra/prototype/SKILL.md) for a needed new observation |
| Reusable tooling for agents to exercise and verify real product interfaces | [Verification harness](../../skills/astra/verification-harness/SKILL.md), only when explicitly requested |
| Tracker assessment/reconciliation, delivery decomposition, and authorized publication | [Ticketing](../../skills/astra/ticketing/SKILL.md), only when explicitly requested |
| Controlled delegation, limited support, and quiet waiting during implementation | [Controlled delegation](../../skills/astra/controlled-delegation/SKILL.md), only when requested |
| Native Ultra delegation and its pre-PR review sequence | [Ultra model routing](../../skills/astra/ultra-model-routing/SKILL.md), only when requested |
| Shared child-model and effort routing for both execution workflows | [Shared model routing](../../skills/astra/controlled-delegation/references/model-policy.md) |
| Custody, readiness, and integration across active checkouts | [Parallel implement](../../skills/astra/parallel-implement/SKILL.md), only when requested |
| Candidate correctness and maintainability assessment | [Change review](../../skills/astra/change-review/SKILL.md); the lead chooses direct, independent, or scoped high-assurance review |
| PR creation, status, requested CI and hosted-review follow-through, authorized merge, and coordination of requested after-merge work | [PR delivery](../../skills/astra/pr-delivery/SKILL.md), selected for requested PR delivery rather than review-only assessment |
| Adopting unfinished work from another PR, branch, or conversation, including custody reconciliation and contributor credit | [Takeover](../../skills/astra/takeover/SKILL.md), only when explicitly requested |
| Test retirement, consolidation, organization, and execution efficiency | [Test cleanup](../../skills/astra/test-cleanup/SKILL.md), only when explicitly requested; routine verification and feature test authoring stay with their work |
| Visual codebase mapping and baseline improvement discovery, hard bugs, or measured optimization | [Audit codebase](../../skills/astra/audit-codebase/SKILL.md), [diagnosing bugs](../../skills/astra/diagnosing-bugs/SKILL.md), and [hillclimb](../../skills/astra/hillclimb/SKILL.md) |
| Evidence gathering and guided procedures | [Research](../../skills/astra/research/SKILL.md) and [wizard](../../skills/astra/wizard/SKILL.md) |
| Active Git conflicts | [Resolving merge conflicts](../../skills/astra/resolving-merge-conflicts/SKILL.md) |
| Branch and worktree disposition, requested retained-work integration, and cleanup | [Git cleanup](../../skills/astra/git-cleanup/SKILL.md), only when explicitly requested |
| Evidence-backed project presentation for external readers | [Portfolio presentation](../../skills/astra/portfolio-presentation/SKILL.md), only when explicitly requested |

### Choosing between related workflows

Choose by the decision or effect the user requests. Shape-work settles product
intent and domain meaning and records decisions. Codebase-design resolves reuse,
ownership, simplification and integration choices, including caller migration
and retirement. When selected, controlled-delegation carries those obligations
through assignment and final review without adding a separate cleanup phase.

Research interprets existing evidence. Prototype obtains a new observation
to resolve a specific uncertainty. Diagnosis establishes the cause of a failure.
Hillclimb iterates on measured improvements and confirms the result. Each owns
its specialized methods and can be used independently.

### Codebase audits and the atlas

Audit-codebase uses chat for a bounded question and the HTML atlas for mapping,
guided exploration, and systematic coverage over time. Guided exploration hands
back once the user can choose the next scope. Already-selected or delegated work
continues with coverage limits visible. The maintenance reference owns report
checking and preview. Coverage and source freshness support selection;
investigation, design choices, simplification, and measured optimization remain
matters of agent judgment.
Resumed atlases reconcile ownership and retain original evidence while recording
authorized fixes, verification, deferral, and requested delivery separately.
Changed source calls for inspecting the relevant delta; it does not reopen every
historical finding. Explicit combined analysis-and-fix requests continue through
their authorized effects, with methods and sufficient proof left to agent judgment.
The atlas augments user exploration and shows meaningful audit progress. Its
helper prepares mechanical packet fields, references finding evidence, derives
counts, and handles cosmetic edits without another audit. Relevant lenses are
concise coverage prompts; omitted dimensions stay uninspected. Investigation,
probes, comparisons, and any authorized delegation remain discretionary.
Prepared independent results share one guarded publication; narrow follow-ups
retain existing analysis. Passing-check receipts can carry across Git-only changes
when relevant inputs remain equivalent. Gap dispositions stay separate from fix
and delivery outcomes. Immutable snapshots and evidence are interned inside the
self-contained report; the pack supports one current format.
Publication protections stay enforced in code. Preview and validation effort
follow the changed surface, with unavailable host capability recorded once.

### Review, verification tools and private steps

Change-review judges a fixed change candidate. Verification-harness creates
or improves reusable repository tooling for agents to exercise and verify real
UI, command, and agent interfaces. It reduces repeated setup and fragile
interactions while preserving target identity, meaningful evidence, and resource
ownership. The agent chooses methods and demonstrates the requested capability.
Requested human inspection retains a usable preview with an explicit resource
handoff and teardown condition. Failure attribution follows evidence, including
unresolved causes. Routine test execution needs no tooling workflow.

Wizard handles authorized setup and leaves the private action, input and
session output with the human. Its entry point covers private launch and
continuation. Its inputs and effects reference covers confirmation and what
can safely be handed back. Check the actual prerequisite when feasible before
resuming authorized work. Wizard, verification-harness and test-cleanup each
require an explicit request because they produce different results.

### Tickets and project guidance

Ticketing owns tracker assessment/reconciliation and decomposition/publication as
independent explicit modes. Its [Work-item brief](../../skills/astra/ticketing/references/work-item-brief.md)
and [Tracker publication and repair](../../skills/astra/ticketing/references/tracker-publication.md)
also serve callers without selecting the workflow or granting extra authority.
Assessment or cleanup does not create new work. A clear idea needs no prior
triage, spec, or interview before requested decomposition. Shaping owns meaning,
codebase-design owns technical choices, and execution owns scheduling, custody,
and parent closeout. Readiness requires available predecessor results and resolved
gates. Repository tracker conventions and active-revision branches remain binding.

Repo-bootstrap owns initial guidance and requested setup migrations; context-hygiene
owns ongoing context maintenance. Both use one
[Repository guidance reconciliation](../../skills/astra/context-hygiene/references/audit-and-changes.md)
method, preserving local policy and consumers without requiring template parity.
Writing-for-agents owns the selected instruction artifact. Choose by the work,
not the filename; routine maintenance needs no extra setup or authoring phase.
Memory updates, retrospectives, handoffs, and behavior evaluation retain their
conditional contracts and authority boundaries. Shared references select no new
workflow, and an audit does not cancel separately authorized fixes.

### Delegation, worktrees and branch cleanup

When combined, controlled-delegation retains assignments and model routing
while parallel-implement owns concurrency, custody and integration.
Parallel implementation can start new worktrees or coordinate existing checkouts
while their changes are still in flight. New checkouts come from the verified
integration base with usable runtime and data access. The coordinator preserves
each existing checkout's custody and lifecycle, and verifies the combined result.

Git-cleanup owns branch and worktree disposition, including requested integration
of worthwhile retained work. It preserves active ownership, uses evidence suited
to rewritten history, and verifies authorized cleanup through the actual lifecycle
owner. Parallel-implement still owns its lanes, and resolving-merge-conflicts owns
active conflict resolution. Routine commits and pushes need no cleanup workflow.
Candidate review remains conditional on need; retained-work assessment and proof
of the combined result still precede source retirement. Lane-specific cleanup
guarantees remain with their execution owner.

### PR delivery, review and takeover

PR-delivery owns requested PR creation or updates through the requested endpoint
of a status report, publication, merge readiness or authorized merge. It reuses
change-review for technical feedback assessment and keeps CI, hosted-review
completion, unresolved findings, and candidate freshness distinct. Monitoring
does not authorize merging. PR-delivery also owns GitHub feedback retrieval,
posting, thread resolution, and verified remote state; change-review owns the
technical assessment used by those actions. The workflow uses existing tools
rather than adding a watcher or prescribing review delegation. Editorial review
and package checks do not establish reliable delivery behavior.

The review/delivery group retains four decision owners: candidate assessment,
remote PR state, active Git-operation resolution, and adoption of inherited work.
PR-delivery's root owns common verification, candidate freshness, merge gates,
and remote readback. Its endpoint reference adds human-merge preparation and
automation-state safeguards; monitoring adds waiting and resource lifecycle.
Git-specific side roles and recovery remain in conflict resolution's operation
reference. Takeover adds custody, independent assessment of inherited claims,
and contributor credit, with candidate review conditional on need. These routes
do not create a required review/integration/delivery sequence.

Change-review keeps finding admission, priority, and gate semantics in one
standalone standard, shared by fresh review and feedback assessment. Independent
and multiple-reviewer contracts share one reference; impact and repair procedures
remain conditional. Compatibility-sensitive review retains its distinguishing
regression requirement. Pending risk acceptance is an owner decision, and missing
required proof leaves the review incomplete. Output requirements describe the
needed evidence without imposing a report template.

Selected ideas from [Tstack at revision 7de017b](https://github.com/t3dotgg/tstack/tree/7de017b3fc9d50c03cf3ecb98fb71e0ca65a78bd)
are adopted at existing decision owners. PR-delivery owns conditional stale-PR
refresh, supported monitoring, delivery through an authorized merge, and readiness
for human merge. Refresh assesses whether a PR remains useful before replaying it;
readiness accounts for existing auto-merge and queue state. Change-review owns
optional provider diversity, evidence-based feedback, and bounded repair loops.
These Tstack review and delivery methods extend current workflows rather than
adding council, model-specific review, comment-formatting, or end-to-end umbrella
skills. The pack adds no PR watcher, fixed bot gates, numerical acceptance scores,
or blanket permission overrides.

Takeover is a separate explicit-only workflow because receiving responsibility
for another actor's unfinished work crosses intent, candidate, custody, and
contributor-credit boundaries. It reconstructs the actual state and continues to
the requested endpoint using existing execution and delivery owners. Writing a
handoff remains with writing-for-agents; replacement within a current delegated
assignment remains with that workflow's recovery. A takeover does not require a
replacement PR, authorize closing the source, or select model allocation or
parallel implementation. The adopted contracts have source and package validation;
that does not establish improved agent effectiveness.

### Portfolio presentation

Portfolio-presentation owns a coherent, evidence-backed reading experience across
the requested project artifacts. Analysis and evaluation contracts stay with the
project. The agent chooses narrative, visuals, tools, and organization for a
reader new to the project. The entry page explains the problem, contribution,
and result, then links to accessible evidence. The skill owns the use of plain
explanations, precise terminology, and concrete prose. Trace numeric disagreements
within existing authority and route analysis changes to their owner.
Isolated wording edits, new research, and general website construction remain
outside its scope. Git-cleanup and portfolio-presentation require explicit requests.

### Test cleanup

Test-cleanup owns explicitly requested removal of low-value tests, consolidation,
organization, and reduced execution cost. Its central decision is which plausible
regression a test catches in supported behavior. Agents choose what to keep,
rewrite, consolidate, reorganize, or remove, with evidence for retirement and
preserved distinct failure cases. A cleanup request permits local test edits;
read-only audits finish with findings. Reviewing tests added or modified during
ordinary work stays with that task. Suggest broader cleanup when useful and
wait for a request to invoke it. Validation and replacement regression
tests are part of cleanup when needed. The skill does not require a full audit
for ordinary coding, drop support, change production behavior, or require an audit
ledger, new framework, mutation campaign, or full-suite rerun after every edit.
Shared fixture impact and unresolved questions determine broader validation.
The method is instruction-only because semantic test value is the decision;
existing repository tools own collection and execution.
A conditional bulk-pruning reference adds a shared rubric, review of proposed
deletions, exact syntax-aware batches, affected configuration cleanup, and
comparable measurements for requested broad purges. Independent review is an
option when delegation is authorized; agreement does not replace evidence for
retiring a requirement. Category labels and deletion targets do not decide value.

### Instructions, handoffs and context maintenance

Writing-for-agents preserves intent, receiver context, authority and completion
criteria in selected instructions, assignments and handoffs. The active workflow
supplies execution state, scope and custody. A worker chooses methods within
the accepted assignment and repository requirements. Routine dispatch needs
no authoring step. Follow conditional references for continuity and evaluation
and the host's guidance for packaging mechanics.

Context-hygiene can be selected when scattered, stale, conflicting, or missing
context affects the active task or an agent-session retrospective is requested.
It chooses investigation and consolidation methods within that scope. A
conditional session reference steers toward supported causes, proportionate
corrections, and verified effects while leaving evidence selection, methods,
depth, and judgment to the agent. The initial explanation may be challenged;
no durable change or an unresolved cause can be a valid result. Correct harness
mechanisms at their owners when prose does not address the cause. Repository
guidance may own accepted requirements; managed memory supplies recall, with
temporary state kept in task records or history and durable lessons kept
conditional on their evidence and applicability.
Memory writes require an explicit request and the runtime's supported mechanism.
Read-only audits finish with findings; cleanup distinguishes verified changes
from pending memory updates. Selection does not initiate unrelated context sweeps.

### Shaping, decisions and planning

Shape-work develops and challenges ideas through an adaptive interview and delivers
a specification when requested. Domain and ADR capture can run directly for
settled decisions. Shaping reconciles the current documents affected by those
decisions; context-hygiene owns general context maintenance. Product priorities,
stages, and dependencies can belong in a spec, while implementation planning stays
with the execution lead. Controlled delegation organizes delivery when selected;
ordinary planning needs no additional skill phase.

A feature can be shaped and implemented without tickets. Tickets become useful
when delivery needs tracked units; they do not authorize concurrent writers.
Parallel implementation requires independent ownership and integration proof.
Specialists can also work sequentially without activating parallel delivery.
Skills remain usable individually; controlled delegation is not an umbrella requirement.

### Selection examples

The [catalog](../../README.md#find-the-right-skill) lists invocation rules and
the [selection examples](selection-examples.md) pair each managed skill with a
matching request and its closest realistic alternative. Use these to check
discovery. The source metadata governs invocation and the skill owns execution.

## Model allocation and autonomy

The user selects the starting lead. Choose
[controlled delegation](../../skills/astra/controlled-delegation/SKILL.md) for a compact
team and waiting lead, or [native Ultra delegation](../../skills/astra/ultra-model-routing/SKILL.md)
for native orchestration with one independent Sol review before PR opening by
default and a focused Astra review when a concrete consequential risk or
unresolved design question merits separate scrutiny.

Both load [Shared model routing](../../skills/astra/controlled-delegation/references/model-policy.md)
and [Native spawning](../../skills/astra/controlled-delegation/references/native-spawning.md).
These references own routing and host mechanics without selecting an execution
arrangement. Controlled assignments own their briefs, support slot, and checkpoints;
explicit parallel implementation owns its lanes, dispatch, integration, and recovery.
Parallel recovery reads shared routing directly, without importing controlled team
limits. Change-review owns technical assessment and finding disposition; risk
acceptance remains with its authorized owner. PR-delivery owns remote publication
and requested follow-through. Shaping, design, ticketing, and takeover
remain conditional responsibilities, not a required delegation pipeline.

The earlier Astra/Luna allocation and fixed cost assumption are superseded. Source
instructions do not enforce runtime budgets or publication gates, and package
validity does not establish lower cost or equivalent output quality.

For integrations that build Responses API requests, [OpenAI's conversation
prefix guide](https://developers.openai.com/api/docs/guides/keep-prefix-unchanged)
explains how appending updates can preserve cache reuse and earlier reasoning.
Keep those mechanics with the integration.

## Installation and migration

`skills/astra/` is the managed source. Separately installed packages in
`skills/extra/` may hand work to Astra. Keep Astra self-contained so users
can install it alone. The validator checks both sources and rejects shared
skill names because they would occupy the same installation directory.

Repo bootstrap owns initial guidance and requested setup migrations: accurate repository
guidance, preserved deliberate decisions, reconciled obsolete routes, and a
coherent reading path. The agent chooses the investigation, files, organization,
and a representative first action to verify when practical. Pack adoption also
checks relevant skill availability in the intended host. Conditional references
supply migration and optional setup conventions. Domain and tracker templates
are starting material when useful.
No generic engineering contract, document tree, or template parity is required.
Tracker setup requires requested or established tracking, and parallel
prerequisites do not start workers.
Adopted guidance belongs to the repository. Policy choices need user input only
when consequential meaning remains unresolved.

Follow [installation and recovery](../../INSTALLATION.md) for managed-copy ownership
and updates. Editing source does not install it. Global preferences and external
repositories require their own authorized updates. Migrate changed skills, callers,
references, and validation together. The custom pack, experiments, composition
epochs and Deploy Campaigns are retired. The [legacy source guide](../agents/legacy-pack-context.md)
links to the corresponding revisions. The installer still reads old ownership
manifests for migration.

## Evidence, history, and next evaluation

Use outside results to identify questions for the [next audit](skill-audit.md).
They cover different tasks, model versions and hosts. None establishes how
this pack performs.

- **Does the model still need help?** [Anthropic's skill evaluation article](https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills)
  distinguishes techniques a model can outgrow from user choices it must
  preserve. [SkillsBench](https://www.skillsbench.ai/blogs/skillsbench-1-1)
  found better results on average with curated skills, but worse results on
  13 of 87 tasks. In a [four-task study of unaided GPT-6 Astra and Sol](https://arxiv.org/html/2612.08318v1),
  both passed every attempt on three tasks and failed every PDF comparison.
  Include a difficult case where the skill could plausibly change the result.
- **Did the agent find the right guidance?** [OpenAI's Astra article](https://learn.chatgpt.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)
  explains how long, overlapping descriptions can obscure selection.
  In [Vercel's Next.js tests](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)
  the default skill often went unused. A small pointer in the relevant
  repository can help when the missing information is local.
- **Which rule changes the result?** [OpenAI's Astra and Sol 6.2 guide](https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra)
  emphasizes what the user will inspect. The [Astra 6.3 guide](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra)
  suggests removing broad instructions one at a time. Preserve local
  conventions, required formats and disclosure of material blockers.
- **What is the cost of the instruction?** In Anthropic's [Opus 5.5 example](https://claude.dev/blog/unhobbling-agent-harnesses/),
  a mandatory repeat lookup added cost without improving the result. In its
  [Fable 5.2 coding replays](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2),
  targeted guidance reduced premature stops at the cost of more output.
  Identify the failure and weigh the extra work against the benefit.
- **Where should details live?** [Sulat's account of Philipp Schmid's Neon workflow](https://news.sulat.com/2026/11/27/gemini-neon-agent-habits/)
  describes keeping general rules short and loading changing tool guidance
  on demand. This is practitioner experience. Check what the intended host
  actually exposes before relying on it.

Package tests establish specific structural and tool behavior. For claims
about reliability, quality or cost, use [behavior evaluation](../../skills/astra/writing-for-agents/references/behavior-evaluation.md)
and [OpenAI's evaluation examples](https://developers.openai.com/blog/eval-skills).
Compare like tasks under the same conditions. Include handoffs and repairs in
cost comparisons among results that satisfy the same requirements.

### Historical context

[Issue #94](https://github.com/stevennitesh/programming-agent-skills/issues/94)
proposed an implement-first pilot. The work began with authoring and bootstrap,
then evaluated implement. The limited comparisons did not establish enough
benefit to keep it. The proposal and earlier inventory are historical inputs.

For deeper evidence, consult the [initial assessment](../research/gpt-6-astra-skill-pack-assessment-2026-09-05.md)
and [contract assessment](../research/astra-engineering-contract-2026-09-05.md) as
historical snapshots. The [documentation status](documentation-status.md) identifies
other stale surfaces and retention decisions; the [ADR index](../adr/README.md)
distinguishes legacy decisions from current execution owners.
