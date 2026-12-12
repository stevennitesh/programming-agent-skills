# Behavior evaluation

Use for a keep-or-retire decision, a consequential change to instructions, a
model or host migration, or a claim about performance. Match the effort to the
decision. This guidance grants no permission to delegate or run external jobs.

## What would disappear?

Identify the receiver, task, and decision the guidance should affect. Set the
guidance aside and check what the receiver can still learn from the request,
other instructions, and available tools. Look for readers that depend on it.

For example, an agent may know how to publish a release. It cannot infer which
environment the user approved. Cut the tutorial if redundant. Preserve the
approval boundary where the agent will see it before publishing.

A solo review can identify a missing requirement or walk through an example.
It cannot establish how an unaided agent would perform. Claims about better
results, reliability, or efficiency need observed behavior.

## Choose cases before rewriting

Before a substantial rewrite, identify representative requests and the outcomes
that must survive. Include a plausible mistake the instruction should prevent
and a case where applying it would be wrong. Define success independently of
the wording and reuse those cases for the comparison.

For example, a request to draft release instructions should leave the release
untouched. Check both the draft and any actions the agent took.

## Compare on the same task

Choose the comparison that answers the question. Use ordinary execution to
test whether the method adds value, the current version to assess a revision,
or a shorter variant to test whether detail earns its place. A migration may
benefit from all three.

Give each version the same essential facts, decisions, permissions, and acceptance
criteria. Check that a baseline cannot silently load the skill under test
through another route.

Hold the model, effort, tools, inputs, and source state constant where practical.
Use fresh contexts when prior answers or candidate wording could bias results.
Disclose differences that limit attribution. Repeat or use held-out cases when
variation could change the decision or the claim extends beyond the examples.

## Judge the result

- Inspect the resulting action or artifact for correctness, completion,
  permissions, omissions and unnecessary work. Accept any valid method.
  Repeating the instruction does not demonstrate compliance.
- For discovery, try a match and a close alternative. Distinguish selection,
  loading, and execution using host evidence where available. A good answer
  alone cannot show which instructions were read.
- Compare costs only for outcomes that meet the same acceptance criteria.
  Count relevant review, handoff, and repair work.

Report the comparison, observed failures and variation, evidence limits, and
recommendation. Preserve necessary facts, authority, and safeguards against
credible failures. Simplify or retire guidance when its job is covered elsewhere.
A missing measurement leaves the performance question open.
