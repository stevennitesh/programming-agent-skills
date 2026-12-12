---
name: context-hygiene
description: Reconcile existing repository guidance, review or update agent memory, or investigate past agent runs for reusable improvements. Exclude initial setup, isolated rewrites and routine summaries.
---

# Context hygiene

What could lead the next agent to the wrong decision?

- [Repository guidance](references/audit-and-changes.md) — Reconcile conflicting
  instructions, missing context or stale commands. Check which version the
  agent can reach and what it actually received.
- [Session retrospectives](references/session-retrospective.md) — Trace agent
  actions through recovery and the final outcome. Identify where a fix belongs.
- [Managed memory](references/managed-memory.md) — Separate durable preferences
  and lessons from temporary state. Update memory only on explicit user request
  through the runtime's supported mechanism.

Use [repo-bootstrap](../repo-bootstrap/SKILL.md) for initial setup or requested
setup migrations and [writing-for-agents](../writing-for-agents/SKILL.md) for
a selected instruction or handoff.

Past conversations and memories provide evidence. Preserve current decisions,
privacy and scope. An audit alone returns findings, proposed owners and limits.
Apply requested repairs and verify what future agents can retrieve. Distinguish
pending changes from verified effects.
