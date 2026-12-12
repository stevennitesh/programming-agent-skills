# Issue tracker: GitLab

Use GitLab Issues in `<namespace>/<project>` for tracker-backed work.

## Example project settings

| Setting | Value |
| --- | --- |
| Accept merge requests as work requests | No |
| Close implemented issues | No |
| Parent and child relationships | Reciprocal links in issue descriptions |
| Dependencies | Links under `Blocked by:` in the description |

## Issue records

- Record content in issue descriptions and notes.
- Categories and states use `<mapping>`.
- Preserve the configured links in both directions when updating parent
  and child issues. Check remaining dependencies before marking work ready.
- For claims, the assignee identifies an account. The executing workflow
  establishes which run and actor own the claim.

## Changes

Confirm the project, target type, current state and relationships.
Use a supported tool for authorized changes only. Close an issue only when
authorized, project policy allows it and the workflow has verified completion.

Refetch affected issues and links to verify changes. If the result is
uncertain, inspect current state before retrying to avoid duplicate issues
or notes. Report any partial result and remaining gap.
