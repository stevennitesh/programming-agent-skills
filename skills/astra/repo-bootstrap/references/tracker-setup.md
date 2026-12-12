# Tracker setup

Use for requested configuration or guidance on an existing tracker. A Git
remote does not establish the tracker provider. Its absence does not imply
local tickets. Direct coding can proceed without a tracker.

## Adapt the project guide

Preserve the project's provider and conventions. If a guide would help,
adapt the applicable example.

- For [GitHub](../templates/issue-tracker-github.md) or
  [GitLab](../templates/issue-tracker-gitlab.md), name the exact project.
  Confirm whether pull or merge requests count as work requests, how to
  represent relationships and claims, and whether to close completed issues.
  Replace the example settings with project policy and check support in
  the service and available tools.
- For [Local Markdown](../templates/issue-tracker-local.md), replace
  `<tracker-root>` with a durable repository-relative directory. Check
  both a proposed parent and a child path. In Git, use
  `git check-ignore -q --no-index -- <path>` for each. Exit code 0 means
  Git ignores the path, 1 means it passes this check and any other result
  needs investigation. Resolve conflicts before adopting the layout.
  Change ignore rules only with authority. No sample tickets or commits
  are needed.

Replace the `<mapping>` line with the project's category and state values
or a link to their maintained definitions. Omit the line if unused. If a
new mapping is needed, adapt [Triage labels](../templates/triage-labels.md)
to existing labels or fields.

## Verify the adopted guide

Remove setup commentary, align the examples with the selected configuration
and follow links from the guide's final location. Check that future agents
can find it from the repository instructions.

The consuming workflow owns readiness, claims, transitions and completion
evidence. Make remote changes only when separately authorized and read back
the result. Report what the guide specifies, what the service and tools
actually support and what remains unverified.
