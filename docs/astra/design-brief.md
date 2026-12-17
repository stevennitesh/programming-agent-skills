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
| Repository guidance setup, migration and maintenance, durable memory and agent-session retrospectives | [Context hygiene](../../skills/astra/context-hygiene/SKILL.md) |
| Selected instruction artifacts, skills, prompts, and handoffs | [Writing for agents](../../skills/astra/writing-for-agents/SKILL.md) |
| User alignment, specifications, domain meaning, and durable decision capture | [Shape work](../../skills/astra/shape-work/SKILL.md), including affected document reconciliation |
| Code reuse, ownership, simplification, integration, and retirement decisions and empirical feasibility | [Codebase design](../../skills/astra/codebase-design/SKILL.md) for the design decision and [prototype](../../skills/astra/prototype/SKILL.md) for a needed new observation |
| Reusable tooling for agents to exercise and verify real product interfaces | [Verification harness](../../skills/astra/verification-harness/SKILL.md), only when explicitly requested |
| Tracker assessment/reconciliation, delivery decomposition, and authorized publication | [Ticketing](../../skills/astra/ticketing/SKILL.md), only when explicitly requested |
| Controlled delegation, limited support, and quiet waiting during implementation | [Controlled delegation](../../skills/astra/controlled-delegation/SKILL.md), only when requested |
| Native Ultra delegation and review before opening an authorized PR | [Ultra model routing](../../skills/astra/ultra-model-routing/SKILL.md), only when requested |
| Child models and effort for orchestration skills and their T3 Extras | [Shared model routing](../../skills/astra/controlled-delegation/references/model-policy.md) |
| Custody, readiness, and integration across active checkouts | [Parallel implement](../../skills/astra/parallel-implement/SKILL.md), only when requested |
| Assess a selected change, supplied findings or proposed repairs | [Change review](../../skills/astra/change-review/SKILL.md) covers direct, independent and multiple-reviewer assessment |
| PR creation, status, requested CI and hosted-review follow-through, authorized merge, and coordination of requested after-merge work | [PR delivery](../../skills/astra/pr-delivery/SKILL.md), for requested PR actions and status checks |
| Reassessing earlier work read-only by default and continuing it on explicit request | [Takeover](../../skills/astra/takeover/SKILL.md), only when explicitly requested |
| Auditing or simplifying a test suite, including its organization and execution cost | [Test cleanup](../../skills/astra/test-cleanup/SKILL.md), only when explicitly requested |
| Visual codebase mapping and baseline improvement discovery, hard bugs, or measured optimization | [Audit codebase](../../skills/astra/audit-codebase/SKILL.md), [diagnosing bugs](../../skills/astra/diagnosing-bugs/SKILL.md), and [hillclimb](../../skills/astra/hillclimb/SKILL.md) |
| Evidence gathering and guided procedures | [Research](../../skills/astra/research/SKILL.md) and [wizard](../../skills/astra/wizard/SKILL.md) |
| Active Git conflicts | [Resolving merge conflicts](../../skills/astra/resolving-merge-conflicts/SKILL.md) |
| Branch and worktree disposition, requested retained-work integration, and cleanup | [Git cleanup](../../skills/astra/git-cleanup/SKILL.md), only when explicitly requested |
| Evidence-backed project presentation for external readers | [Portfolio presentation](../../skills/astra/portfolio-presentation/SKILL.md), only when explicitly requested |

### Choosing between related workflows

Start from the result the user will inspect. Use the [user guide](user-guide.md)
to find a workflow and [selection examples](selection-examples.md) to check a
discovery change. A combined request can cross several boundaries. Pass along
the accepted decisions, evidence and remaining authority. Skip phases that
would only reproduce settled work.

- **Planning.** A product decision can change what counts as a successful
  import. A design decision can change which code owns the retry policy.
  Ticketing can turn either into drafts or authorized tracker updates. The
  execution lead plans the work. A useful conversation can supply all the
  decisions needed to proceed without another interview or document.
- **Evidence.** Research can analyze existing data. A prototype obtains a
  new observation for a decision. Diagnosis establishes cause. Hillclimb
  improves a measured result against a baseline. Share [measurement
  integrity](../../skills/astra/hillclimb/references/measurement-integrity.md)
  when comparisons matter. Preserve the original claim and what would
  disprove it when moving between workflows.
- **Coverage.** A codebase map supports exploration. A whole-repository
  audit accounts for every mapped subsystem, including uninspected areas,
  who deferred material gaps and when to revisit them. A review needs a
  defined change. External presentation can clarify demonstrated results
  within the evidence available.
- **Verification.** Ordinary feature work includes its checks. A request to
  simplify tests needs evidence that the retained suite catches the relevant
  failures. A reusable harness needs a demonstrated product interaction and
  a failure the caller can detect. Keep human-only input and output private
  even when a later product check is agent-visible.
- **Guidance.** Context hygiene repairs an existing reading path. Initial
  setup, migration and memory changes each require an explicit request.
  Writing for agents produces a selected artifact. A handoff explains how to
  resume work. Taking over requires a separate decision about who may write.

### What to preserve when consolidating

Check what each caller needs before sharing a rule. A migration tool may
need to read a record that new writes must reject. A malformed checksum
can invalidate the record for both operations. Keep the integrity rule
shared and the operation-specific policy with each caller. Use an actual
previously supported input in the regression check. A test that starts
after conversion cannot show that the migration still works. See
[impact analysis](../../skills/astra/change-review/references/impact-analysis.md).

Separate the evidence for discovery, repair and delivery. In a resumed
codebase audit, a source change can invalidate one finding while leaving
others intact. Compare the relevant change, retain the original observation
and record what the new check establishes. A refreshed atlas can still
have gaps. A verified local fix can still await delivery. Keep each outcome
visible when simplifying the report or its workflow.

### Review, delivery and custody

A claim, its remedy and permission to act are separate decisions. Use one
[finding standard](../../skills/astra/change-review/references/finding-standards.md)
for fresh and supplied findings. A review can find no defect while a required
check is missing. Only the responsible owner can accept residual risk.

Adaptations from [Tstack at revision 7de017b](https://github.com/t3dotgg/tstack/tree/7de017b3fc9d50c03cf3ecb98fb71e0ca65a78bd)
stay with the workflows that make the decisions. Change review covers
independent assessment, optional provider diversity and bounded repair rounds.
PR delivery covers stale PRs, monitoring, merge readiness and authorized
merges. Reuse review evidence only for the work it covers. Check automation
that could merge a PR the user wants left open.

Takeover checks what remains before acting. When asked to continue, it
preserves local work, pending operations and contributor credit.
Parallel implementation coordinates active checkouts. Git cleanup handles
requested disposition of branches, worktrees and retained changes. Each
needs to know which work is still in use and who has write access.

## Model allocation and autonomy

Keep the user's selected lead. Controlled delegation gives one primary worker
custody while the lead waits, then checks the entire result against the
starting state. Ultra routing uses native delegation and independent review
before opening a requested PR. These workflows, parallel implementation and
their T3 Extras use [shared model routing](../../skills/astra/controlled-delegation/references/model-policy.md).
Both clients share the primary reviewer. Only T3 skills can add a cross-provider
second opinion for a specific consequential risk. Changing a model assignment
alone grants no new permissions or team budget.

When a user correction affects work in flight, reconcile the decision with the
execution owner using [active delivery revisions](../../skills/astra/shape-work/references/active-delivery-revisions.md).
For integrations, [OpenAI's conversation prefix guide](https://developers.openai.com/api/docs/guides/keep-prefix-unchanged)
explains how appending updates can preserve cache reuse. The host controls
runtime behavior.

## Installation and migration

Keep Astra usable on its own. A named Extra can call Astra. Names must be
unique across both sources because they share an installation directory.
[Installation and recovery](../../INSTALLATION.md) covers separate ownership,
updates and migration of old manifests.

Migrate callers, references and validation alongside changed skills. Preserve
accepted project guidance during setup and check a representative first task
from the intended host where possible. Installation, global preferences and
external repository edits each need appropriate authority.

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
historical snapshots. The [ADR index](../adr/README.md) identifies which
decisions still apply. The [legacy source guide](../agents/legacy-pack-context.md)
locates earlier reviews and the procedures they describe.
