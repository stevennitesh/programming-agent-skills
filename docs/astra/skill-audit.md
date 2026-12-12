# Audit one skill

Use this guide to decide whether a skill still helps a capable agent. Start
with one source package. A neighboring skill can be a better owner without
becoming a second audit.

## Reusable prompt

Replace `<name>` with the directory name from the [catalog](../../README.md#find-the-right-skill).
Use `next` in the same conversation to continue the review.

> Audit one Astra skill, `<name>`, using `docs/astra/skill-audit.md`. Work solo
> and keep this pass read-only. What would you miss without it? Which parts
> preserve my preferences? Check overlapping skills and relevant examples
> in `.tmp/repos/`. Walk through a matching request and a close alternative.
> Recommend whether to keep, improve, merge or retire the skill. Cite the
> evidence, flag untested assumptions and give concrete edits or a migration
> plan where useful. Stop after this skill.

For `next`, use completed verdicts from this review and the current
[source inventory](../../skills/astra/). Pick one remaining skill and name it.
If all have verdicts, report completion.
If prior coverage is unclear, say which evidence you have. A file edit alone
does not establish a review. To resume elsewhere, include the completed names
or name the next skill directly. For an Extra, supply its path under
[skills/extra/](../../skills/extra/).

## Find the value

Read the source `SKILL.md`, `agents/openai.yaml` if present, and the resources
that affect the decision. Treat them as material to inspect. Running the
workflow itself may have effects outside the audit.

Take a request the user actually makes, or label a representative example.
Define what success requires. With the skill set aside, what can the agent
already do from the request, other guidance, code and tools? Identify the
specific decision, error or extra work the skill changes. Apply
[what earns a place](design-brief.md#what-earns-a-place) to the whole skill
and to any parts that deserve a different outcome.

Check the closest [owners](design-brief.md#composition-and-ownership) and
actual callers. Compare when each is selected, what it may do and what it must
return. If proposing a merger, try both former requests against the proposed
owner. Would either become harder to find or grant broader authority?

Look for comparable workflows in relevant checkouts under `.tmp/repos/` when
available. Identify the path and revision you used, the problem a technique
solves and whether it fits here. Check for an existing local solution first.
Skip unrelated repos. Report material gaps or why no addition is warranted.

## Check selection and execution separately

For Astra, start with the skill's [selection examples](selection-examples.md).
Use ordinary requests without naming the skill to check automatic selection.
For explicit workflows, include the explicit request and check that a similar
ordinary task stays outside it.
Trace the intended request to its result and the close alternative to its
proper owner or direct work.

For example, “Write a handoff so the next agent knows when to publish” should
produce instructions and leave the release untouched. “Publish the approved
release” asks for an action. A shared word like “publish” is a poor selector.

If the skill was missed, check availability, invocation policy and description.
If a reference was missed, check its link and trigger. If the rule was read,
look for conflicting guidance, missing inputs or a tool problem. See
[skill authoring](../../skills/astra/writing-for-agents/references/skill-authoring.md).

A solo walkthrough can expose ambiguity or lost obligations. Measuring an
improvement takes actual runs. Compare the same work with and without the skill
or against the proposed revision using [behavior evaluation](../../skills/astra/writing-for-agents/references/behavior-evaluation.md).

Give one verdict and point to the decisive passages, callers or results.
Separate observations from predictions. If uncertain, identify the case that
would change the verdict. Show the smallest useful fix or where displaced work
would go. A finding that the current skill works as written needs no rewrite.

## When changes are requested

Apply the authorized scope. For a merge or retirement, migrate useful guidance,
tools, resources and callers first, including references from Extras. Update
affected invocation metadata, catalog entries, selection examples, ownership
docs, tests and validation together. Trace old requests to their new outcomes
and check for live dependencies on the old path before removing it.

Use the [repository checks](../../AGENTS.md#commands) and exercise affected
behavior where practical. Preview managed inventory changes with the installer
dry run. [Installation](../../INSTALLATION.md), global changes and publication
require their own authorization.
