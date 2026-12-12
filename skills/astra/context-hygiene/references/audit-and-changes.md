# Repository guidance reconciliation

Use for existing guidance during maintenance or a requested setup migration.
Follow the scope and authority of the original request.

## Find where the guidance went wrong

Start with the decision an agent needs to make and the instructions available
at that point. For a focused repair, follow only the affected sources and
readers. For a repository-wide audit, look beyond the index for unlinked
instructions, competing copies and local exceptions.

When an agent reports an obsolete rule, compare the maintained source with
the version available to that agent. Check installed copies, linked resources
and instructions loaded earlier in the session where relevant. A working link
can lead to an older version. If the loaded text is unknown, say so.

For example, if an agent keeps using a retired flag, check the current command
definition and the instructions it received. If the source is already correct,
check whether the agent saw an old copy or missed the current rule.
Source inspection can establish which flags exist. Claim a command worked
only after observing it run in the relevant environment.

## Repair the right source

Check the rule against accepted decisions, configuration and actual use.
Implementation drift can reveal a conflict without settling intended behavior.
Preserve deliberate local choices, scope and exceptions. Before adding a
missing section or removing an unlinked file, identify who needs the guidance
and how they find it.

- For instruction scope or authorized global setup, see
  [Agent instruction files](../../repo-bootstrap/references/agent-instructions.md).
- For conflicting or replaced specs, plans, domain records or ADRs, use
  [Document reconciliation](../../shape-work/references/document-reconciliation.md).
  If a policy decision remains open, follow the project's domain route or
  [shape-work](../../shape-work/SKILL.md) when requested.

Keep each rule with one maintained owner. Put a pointer where the reader can
recognize the condition before acting. For example, “Before changing evaluation
data, read the holdout rules in the evaluation guide.” A retired procedure may
leave the task to ordinary execution.

## Verify what future agents will find

For authorized changes, refresh files that may have changed concurrently.
Preserve unrelated work and useful history. Make the replacement reachable
and update readers before retiring old guidance. Preserve the protection of
checks that depended on an old convention. Source edits alone do not authorize
deployment, global edits, tracker changes or changes to product behavior.

After a move or consolidation, rescan the requested area for competing copies
and broken references. When the reading path changes, trace a routine task
and one that needs the special rule. The first should avoid unrelated reading.
The second should reach the applicable version and local exceptions before
the decision. Report any remaining gaps in access, authority or verification.
