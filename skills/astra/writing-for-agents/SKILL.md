---
name: writing-for-agents
description: Write or audit agent instructions, prompts, skills, assignment briefs, or handoffs. Exclude routine dispatch, repository-wide upkeep, and product shaping.
---

# Writing for agents

Start with the decision the reader needs to get right. What would a capable
agent miss with only the request and the sources it can reach?

For an audit, show the passage, the likely mistake, and a focused correction.
If edits are also authorized, apply them. Writing an instruction grants no
permission to execute it.

[Repo bootstrap](../repo-bootstrap/SKILL.md) owns initial guidance and setup
migration. [Context hygiene](../context-hygiene/SKILL.md) owns broader upkeep.
Leave routine dispatch to the workflow assigning the worker.

## Make the outcome clear

State the accepted goal, constraints, allowed actions, and what would prove
completion. Supply facts the reader cannot retrieve, including decisions made
only in conversation. Separate requirements from defaults, proposals, examples,
and history. Flag consequential gaps without inventing policy.

For assignments, name the scope, who may change what, and what to return.
Explain which goal wins if priorities conflict. Leave methods open unless a
requirement, dependency, or fragile operation dictates them. For example,
“Preserve each caller’s retry schedule and show both in tests. Reuse the helper
if it fits. Ask before changing the public API.”

Ask for results, supporting evidence, and material uncertainty. Omit requests
for narrated reasoning. Require a fixed format only when a consumer needs it.

## Put guidance where it changes the decision

Keep shared rules and changing procedures at their source. Give each link a
trigger the reader can recognize before opening it. Replace “See recovery if
needed” with “If publication times out, use the recovery guide to check whether
this revision is live before retrying.”

Put exceptions beside the rule they qualify. Use existing checks for mechanical
rules. Cut repeated defaults and advice that changes no decision. One incident
alone does not justify a universal rule.

- For skill design, missed triggers or references, packaging, and host or
  model changes, use [Skill authoring](references/skill-authoring.md).
- For prompts that must survive interruptions or changes in direction, use
  [Long-running instructions](references/long-running-instructions.md).
- To help someone resume unfinished work, use
  [Continuation handoffs](references/continuation-handoffs.md).
- To assess whether guidance earns its place or changes behavior, use
  [Behavior evaluation](references/behavior-evaluation.md).

## Check the result

Read with only the receiver’s context. Can they tell what to do next, what
needs permission, how to recover, and when to stop? Check for lost obligations,
unintended actions, and needless approval requests.

Check links and machine-readable structure. Exercise commands when useful and
authorized. Update affected guidance if meaning, authority, or discovery changes.
Use [Document reconciliation](../shape-work/references/document-reconciliation.md)
for conflicting or displaced decisions. Preserve history. Return the artifact
or findings with any verification limits. Editorial checks alone cannot show
that agents perform better.
