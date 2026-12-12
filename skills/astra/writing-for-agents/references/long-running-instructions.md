# Long-running instructions

Include only what a restart or a later request could leave unclear. State
what proves completion, which actions are authorized and what can proceed
if one step is blocked.

For example, if staging and release notes are authorized, the prompt could say,
“Deploy the approved build to staging and verify the running version. After
an interruption, check which build is live before retrying. Finish the release
notes even if production approval is pending. Only deploy to production after
explicit approval.”

When direction changes, distinguish what the user replaced or canceled from
what still applies. If a restart could lose decisions, verified results,
remaining work or blockers, identify where the next agent can recover them.
Prefer an existing plan or task record.

Could the agent stop after an intermediate success or continue past a real
limit? Clarify the relevant condition.
