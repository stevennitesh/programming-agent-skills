# Validation evidence

For repository checks use [AGENTS.md](../../AGENTS.md). To compare agent
behavior use [behavior evaluation](../../skills/astra/writing-for-agents/references/behavior-evaluation.md).
Record the request, starting conditions, comparison, expected result, observed
behavior, failures and remaining uncertainty.

- [Orchestration decisions](evals/orchestration/README.md) covers worker
  recovery, review limits, worktree setup and read-only reassessment.
- [Per-skill evaluations](skills/) preserve the tested workflow and its evidence.
- [Transcripts](transcripts/) and [evaluation notes](evals/) include older
  comparisons whose exact pack identity may be unresolved.
- The [legacy source guide](../agents/legacy-pack-context.md#retired-source)
  locates the original packages, campaigns, schemas and integration records.

Interpret each result within its recorded scope. A historical comparison
cannot establish how a current model performs on a changed skill.
