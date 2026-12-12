---
name: ultra-model-routing
description: Route child models under native Ultra delegation while preserving the selected lead. Review before opening an authorized PR. Exclude controlled delegation and runtime configuration changes.
---

# Ultra model routing

Preserve the user's lead model, effort and native delegation mode. Let native
orchestration coordinate authorized work under the repository's rules for
concurrency and write access. For one primary worker and a waiting lead, use
[controlled-delegation](../controlled-delegation/SKILL.md).

## Route assignments

Use [Shared model routing](../controlled-delegation/references/model-policy.md)
for each child assignment and
[Native spawning](../controlled-delegation/references/native-spawning.md)
for host controls, worker context and selection evidence.

Seek independent Astra design advice before implementation when a decision
remains open and a poor choice could cause substantial rework.

## Review and deliver

Use [change-review](../change-review/SKILL.md) for assessment and repair
verification. Before opening an authorized PR, complete
[Final review](references/final-review.md) with one independent Sol reviewer
by default. Apply this sequence elsewhere when requested. Honor the user's
review arrangement.

The lead owns final acceptance. Report the result, evidence and material limits.
Use [pr-delivery](../pr-delivery/SKILL.md) for authorized PR work. Routing
grants no permission to publish, merge or deploy.
