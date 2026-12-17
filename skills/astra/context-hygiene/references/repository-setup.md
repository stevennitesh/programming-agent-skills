# Set up or migrate repository guidance

Use only for requested setup or migration. Pick a representative task for a
fresh agent. Identify the starting point and whether the request covers the
whole repository or one package. Make the working directory, prerequisites,
command and signs of success easy to find. Point to local constraints and
accepted decisions before the agent needs them.

## Set up the reading path

For a new repository, prefer one compact root `AGENTS.md`. Reuse existing
guides and add only what the agent would otherwise miss. Verify commands and
their effects against actual configuration. Document non-obvious limits
from the user or project separately from what the tools enforce. Keep
technical safeguards in place.

When setup touches existing guidance, [reconcile it](audit-and-changes.md).
Update relevant sections in place unless the migration requires a move.
Preserve local exceptions and surrounding edits. An equivalent setup needs
no change.

- For instruction scope, domain decisions, pack availability or expressly
  requested global guidance, see [Agent instruction files](agent-instructions.md).
- To configure a tracker on request or document an existing one, see
  [Tracker setup](tracker-setup.md).
- For requested parallel setup or a concrete prerequisite gap, see
  [Parallel support](parallel-support.md).

Installing dependencies, adding tools, changing tracker state, editing
global files, dispatching workers, committing and publishing require
separate authority. Continue independent work while resolving material gaps.

## Check the first action

Start at the intended entry point and follow the guidance to the task.
Check that applicable rules are reachable before they matter. When practical
and authorized, run a safe first action and check the result. If nothing is
runnable, trace the reading path.

Report changes and preserved exceptions. Distinguish commands found in source
from checks that ran. Identify the missing prerequisite for any material
check you could not run.
