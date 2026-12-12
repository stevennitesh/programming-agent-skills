---
name: repo-bootstrap
description: Set up or migrate agent guidance for a repository or package. Exclude routine context maintenance, isolated instruction rewrites and environment installation.
---

# Repo bootstrap

Pick a representative task for a fresh agent. Identify where the agent
starts and whether setup covers the whole repository or one package.
Make the working directory, prerequisites, command and signs of success
easy to find from there. Point to local constraints and accepted decisions
before the agent needs them.

An inspection alone returns findings. For upkeep of existing guidance, use
[context-hygiene](../context-hygiene/SKILL.md). For a selected instruction
rewrite, use [writing-for-agents](../writing-for-agents/SKILL.md).

## Set up the reading path

For a new repository, prefer one compact root `AGENTS.md`. Reuse existing
guides and add only what the agent would otherwise miss. Verify commands and
their effects against actual configuration. Document non-obvious limits
from the user or project separately from what the tools enforce. Keep
technical safeguards in place.

When setup touches existing guidance, use
[Repository guidance reconciliation](../context-hygiene/references/audit-and-changes.md).
Update relevant sections in place unless the migration requires a move.
Preserve local exceptions and surrounding edits. An equivalent setup needs
no change.

- For instruction scope, domain decisions, pack availability or expressly
  requested global guidance, see [Agent instruction files](references/agent-instructions.md).
- To configure a tracker on request or document an existing one, see
  [Tracker setup](references/tracker-setup.md).
- For requested parallel setup or a concrete prerequisite gap, see
  [Parallel support](references/parallel-support.md).

Apply authorized changes. Ask only about consequential unresolved choices
or permissions and continue independent work. Installing dependencies,
adding tools, changing tracker state, editing global files, dispatching
workers, committing and publishing require separate authority.

## Check the first action

Start at the intended entry point and follow the guidance to the task. Check
that the applicable rules are reachable before they matter. When practical
and authorized, run a safe first action and check the result. If nothing is
runnable, tracing the reading path is enough.

Report changes and preserved exceptions. Distinguish commands found in source
from checks that ran. Identify the missing prerequisite for any material
check you could not run.
