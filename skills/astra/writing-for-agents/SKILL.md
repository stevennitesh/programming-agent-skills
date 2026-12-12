---
name: writing-for-agents
description: Write or audit instructions for another agent, including skills, reusable agent prompts, assignment briefs and handoffs. Exclude routine dispatch, repository-wide upkeep and product shaping.
---

# Writing for agents

What would a capable agent miss with only the request and the sources it can
reach?

Write for that gap. Preserve the outcome, constraints, permissions
and evidence of completion. Include decisions and exceptions the reader cannot
retrieve. Distinguish requirements from suggestions and examples.

For assignments, say who may change what and what to return. Leave methods
open unless a requirement, dependency or fragile operation dictates them.

Keep shared rules at their source. Give each link a recognizable trigger.
Put conditions before the actions they govern. Cut advice that changes no
decision.

## When relevant

- For discovery, invocation, packaging or changes in host or model, use
  [Skill authoring](references/skill-authoring.md).
- Before a substantial rewrite, retention decision or performance claim, use
  [Behavior evaluation](references/behavior-evaluation.md).
- When another reader must resume work, use
  [Continuation handoffs](references/continuation-handoffs.md).
- When interruptions or changes in direction could affect completion, use
  [Long-running instructions](references/long-running-instructions.md).

[Repo bootstrap](../repo-bootstrap/SKILL.md) owns repository setup and its migration.
[Context hygiene](../context-hygiene/SKILL.md) owns broader upkeep. Leave
routine dispatch to the assigning workflow.

## Check the result

Is the next action clear? What needs permission? When should the reader stop?
Check affected links and use [Document reconciliation](../shape-work/references/document-reconciliation.md)
for conflicting or displaced decisions.

For an audit, identify the passage, likely mistake and proposed correction.
Apply requested edits within scope. Writing instructions grants no permission
to execute them.
