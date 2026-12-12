# Issue tracker: GitHub

Use GitHub Issues in `<owner>/<repository>` for tracker-backed work.

## Example project settings

| Setting | Value |
| --- | --- |
| Accept pull requests as work requests | No |
| Close implemented issues | Yes |
| Parent and child relationships | Native sub-issues |
| Dependencies | Native blocking relationships |

## Issue records

- Record content in issue bodies and comments.
- Categories and states use `<mapping>`.
- Preserve the configured relationships. Check remaining dependencies before
  treating a dependent as ready.
- For claims, the assignee identifies an account. The executing workflow
  establishes which run and actor own the claim.

## Changes

Confirm the repository, target type, current state and relationships.
Use a supported tool for authorized changes only. Close an issue only when
authorized, project policy allows it and the workflow has verified completion.

Refetch affected issues and relationships to verify changes. If the result
is uncertain, inspect current state before retrying to avoid duplicates.
Report any partial result and remaining gap.
