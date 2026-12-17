# Using Programming Agent Skills

For a bounded change, describe the outcome and ask the agent to implement
and verify it. Use a skill when you need a specific workflow. The
[catalog](../../README.md#find-the-right-skill) marks each skill **Request
explicitly** or **Automatic when relevant**. You can request a workflow in
ordinary language or name it directly, as in `$shape-work`. An automatic skill can also
be selected from the task itself.

Say how far you want the work to go. "Review the change" asks for findings.
"Review the change and fix the confirmed problems" also asks for repairs
and verification. A request can cover several steps at once.

## Work through a decision

Suppose an import failed after saving some records. What you ask next depends
on what you already know.

| Request | What you get |
| --- | --- |
| “What do our logs establish about the failures?” | [Research](../../skills/astra/research/SKILL.md) compares existing evidence and identifies gaps. |
| “Why do retries sometimes duplicate rows? Fix it.” | [Diagnosing bugs](../../skills/astra/diagnosing-bugs/SKILL.md) investigates the cause and checks the repair under the failing conditions. |
| “Help me decide which records should retry and what users should see.” | [Shape work](../../skills/astra/shape-work/SKILL.md) explores tradeoffs. Ask for a spec or decision record if you want the agreement written down. |
| “Can our client handle batches of 100? Try it before we commit.” | [Prototype](../../skills/astra/prototype/SKILL.md) runs a bounded experiment to inform the decision. |
| “Should we extend the shared helper or keep these retry policies separate?” | [Codebase design](../../skills/astra/codebase-design/SKILL.md) compares callers, ownership and migration options. |
| “Turn our agreement into ticket drafts.” | [Ticketing](../../skills/astra/ticketing/SKILL.md) breaks down the work and identifies dependencies. Request publication when ready. |
| “Bring p95 latency below 200 ms without dropping records.” | [Hillclimb](../../skills/astra/hillclimb/SKILL.md) compares the result with the baseline and checks both latency and correctness. |

Skip questions you've already settled. If the behavior is clear, you can
ask directly for implementation and regression coverage.

For example, once you've agreed on the retry policy, a single request
can cover the change and its checks.

```text
Implement the retry behavior we agreed on. Use the import that failed
after saving the first 20 rows. Retry it twice and show that every row
appears exactly once. Preserve the existing export format. Keep this local.
```

If you only want advice, ask “What would this change break for older
imports?” The agent can check readers, writers and saved examples before
you decide whether to proceed.

## Check the product or repository

- Ask [audit-codebase](../../skills/astra/audit-codebase/SKILL.md) for an
  interactive map when you want to choose where to look. Ask for a whole
  repository audit to cover every mapped subsystem and identify gaps.
- Ask [test-cleanup](../../skills/astra/test-cleanup/SKILL.md) to audit a suite
  before deciding what to remove, or to consolidate it while preserving the
  failures it can detect. Running existing checks can proceed directly.
- Ask [verification-harness](../../skills/astra/verification-harness/SKILL.md)
  for reusable tooling that future agents can run against a real interface.
  For a private step, ask [wizard](../../skills/astra/wizard/SKILL.md) for a
  procedure to use later or help completing the step and resuming work.
- Ask [portfolio-presentation](../../skills/astra/portfolio-presentation/SKILL.md)
  to assess what first-time readers can verify. Name the README, report or
  demo you want improved. Publication needs a separate request.

## Revisit earlier work

Use [takeover](../../skills/astra/takeover/SKILL.md) for both requests.
The agent starts by checking earlier decisions against current evidence.

- `$takeover Is this branch still worth finishing after last week's release?`
  returns a read-only recommendation. Unclear requests also stop here.
- `$takeover Catch me up, then finish the import fix and leave it unstaged.`
  continues through verification once the agent confirms who can edit.

## Set the delivery endpoint

| Request | Where the agent stops |
| --- | --- |
| “Check whether the reviewer is right and whether we need that rewrite.” | [Change review](../../skills/astra/change-review/SKILL.md) assesses the defect and remedy separately, leaving the code untouched. |
| “Fix the conflict but leave it unstaged.” | [Resolving merge conflicts](../../skills/astra/resolving-merge-conflicts/SKILL.md) edits the requested files. Specify if you also want staging or continuation. |
| “Finish the other agent's PR using my corrections.” | [Takeover](../../skills/astra/takeover/SKILL.md) checks pending work and who can edit, preserves credit and follows your requested endpoint. |
| “Which merged branches and worktrees can go?” | [Git cleanup](../../skills/astra/git-cleanup/SKILL.md) assesses what is safe. Specify local or remote cleanup to act on the findings. |

[PR delivery](../../skills/astra/pr-delivery/SKILL.md) can open, refresh, check,
monitor or merge a PR. “Check CI” gets one report. “Watch CI” waits for a result.
For a longer task, name the conditions and the last action you want.

```text
Fix the confirmed review findings and get CI green. Leave the PR open and
ready for me to merge. Preserve the original author's credit.
```

This includes checking whether automation could merge the PR. If you want
the agent to merge, sync your checkout and install the update, request each
action so the agent can verify each destination.

## Review a consequential change

Expect separate conclusions on requirements, engineering and evidence. A
reviewer can challenge a claim with a counterexample or independent calculation.
If the real destination was unavailable, the assessment should say so.

For an authorized review and repair loop, the default ceiling is three rounds,
including the first. A specific high-consequence risk can justify up to five
total. Give any different budget up front. A single review request still
ends with the assessment.

## Maintain agent guidance

Use [context-hygiene](../../skills/astra/context-hygiene/SKILL.md) to
reconcile existing guidance, investigate past agent sessions or review
saved memories. Ask explicitly for setup, migration or memory changes.

- `$context-hygiene Set up guidance so a new agent can run the API tests from the repository root.`
  establishes the reading path and checks the first safe action.
- `Reconcile the conflicting test commands in our guides.` repairs the
  affected instructions and preserves local exceptions.

Use [writing-for-agents](../../skills/astra/writing-for-agents/SKILL.md) for a
specific prompt, skill or continuation handoff. A handoff gives the next
agent context without transferring write access. For this repository's
maintenance workflow, use the [one-skill audit prompt](skill-audit.md#reusable-prompt).

## Optional model allocation

Keep your selected lead and choose an arrangement if it matters to you.

- [Controlled delegation](../../skills/astra/controlled-delegation/SKILL.md)
  gives one worker the change, with at most one active helper. The lead waits
  for checkpoints or blockers and reviews the entire result after release.
  Give any budget or comparison target before dispatch. A worker can finish
  with concerns, need a decision or be blocked. The lead checks the evidence
  and write access separately.
- [Ultra model routing](../../skills/astra/ultra-model-routing/SKILL.md)
  uses native delegation. Opening a requested PR gets independent review by
  default. Local work and existing PRs alone skip that sequence.
- [Parallel implementation](../../skills/astra/parallel-implement/SKILL.md)
  coordinates active checkouts, integration and recovery.

All three workflows use [shared model routing](../../skills/astra/controlled-delegation/references/model-policy.md)
for delegated work. Astra 6.3 uses Medium for mechanical tasks, High for
coding and routine debugging, Extra High for difficult investigations,
and Max for consequential design decisions and material disputes.

Both clients use Astra 6.3 Extra High for primary independent reviews,
audits and delegated repair checks. T3 skills can add Gemini 4 Neon Extra
High through Antigravity for a focused second opinion on a consequential
risk. The same privacy and access rules apply to every provider, including
in private repositories. Honor explicit user and repository restrictions.
Both reviewers share the staffing and review limits.

## Models and hosts

In T3 Code with Codex, use the [T3 Extras](../../INSTALLATION.md#t3-code-and-standalone-codex)
for the three orchestration workflows above. Open the `$` picker and search for `t3-`
to find the installed entries. A direct implementation request, cleanup of
finished branches or checking an existing PR can still proceed separately.

[Installation and recovery](../../INSTALLATION.md) covers Codex. Other hosts
need their own integration. Check [selection examples](selection-examples.md)
and actual results on the host you use. The [design brief](design-brief.md#evidence-history-and-next-evaluation)
summarizes the evidence behind these choices.

For machine learning work, [install the optional Extra](../../INSTALLATION.md#install-one-extra)
and request [Machine Learning Engineering](../../skills/extra/mle-workflow/SKILL.md)
explicitly.

```text
Use $mle-workflow to review whether this model's backtest supports the
reported improvement. Leave the final test set untouched.
```
