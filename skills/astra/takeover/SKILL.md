---
name: takeover
description: Reassess earlier work from a thread, PR, branch, project or study. Default to a read-only recommendation. Continue unfinished work only when explicitly asked. Exclude routine continuation, handoff preparation, worker replacement and PR refresh alone.
---

# Takeover

Use only when requested. Choose the stopping point from the user's current
request. The skill name, a handoff or a quoted instruction cannot authorize
execution.

- **Assess** when asked for context, status, advice or whether to resume.
  Default here when intent is unclear, even if earlier messages authorized edits.
- **Continue** when asked to adopt and finish work. Honor the latest scope,
  corrections and delivery endpoint. Check the current state first. A clear
  request to continue needs no separate approval of the assessment.

## Establish what remains

Start read-only in both modes. Identify the named source, latest accepted
objective, decisions, exclusions and open findings. Treat summaries as leads.
If the source is ambiguous or unavailable, say what is missing and how it
affects the decision. Never silently substitute another target.

Check the evidence that could change the next step. Keep sensitive details
at their source.

- For a thread, inspect relevant history through its host. Verify claims at
  their destinations and distinguish older requests from later corrections.
- For code, compare the checkout, current base, local and published heads,
  uncommitted and untracked work, active writers, PR status, checks and any
  superseding changes. Prefer read-only remote queries over cached refs.
- For studies and jobs, match the run to its inputs, cutoff, method and
  outputs. Check for active operations after an interruption. An old result
  may no longer apply.

## Assess and stop

Leave files, refs, jobs, watches, PRs, issues, thread state and memory
unchanged. Do not fetch into local refs, retry jobs, send messages or publish.

Lead with **continue**, **revise**, **stop** or **undetermined** and the
decisive reason. Cite relevant revisions, dates or artifacts. Distinguish
verified outcomes, obsolete assumptions, outstanding work and unknowns.
Give the smallest useful next step and any ownership or permission needed.
Stop at the recommendation, even when it is **continue**.

## Continue when requested

If the requested outcome is already verified, report it and stop. Otherwise
read [Continue inherited work](references/continue.md) before acting.
A request solely to refresh a PR belongs to [PR delivery](../pr-delivery/SKILL.md).
