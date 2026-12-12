# GitHub review threads

Use for GitHub feedback retrieval, comments, replies and thread resolution.
Reading feedback can support a read-only review. Respond or resolve only
when authorized.

## Establish what was said

Match the repository, PR and current head. Retrieve the requested discussion,
review summaries and inline threads, including relevant replies, locations,
reviewed revisions and resolution state. Follow pagination across the
requested scope. A flat comment list cannot establish thread coverage.
Identify any unread pages or unavailable details.

Keep thread and comment IDs with the feedback. Check the technical claim
against the current change. A resolved or outdated thread can still describe
a real defect. A valid fix can still have an open thread.

## Reply or resolve

Before acting, check the current head and latest discussion. If either
changed, reassess what still applies. After interruption or an uncertain
response, look for the intended reply and new comments before trying again.

For an authorized reply, explain the decision and cite the relevant code,
check or reproduction. Check all public text and attachments for sensitive data.
Preserve requested verbatim text. Include attribution only when requested
by the user or repository, using a verified public model name or the known
harness when the model is unknown. Check rendered formatting when it matters.

Read back the posted reply by ID or URL before resolving a thread that
depends on it. For a code fix, confirm the published PR contains the verified
correction before resolving. A local repair alone leaves that step open.

Read back affected threads after changes and recheck the PR head before
concluding. Report unresolved or uncertain issues, any mismatch between the
technical assessment and GitHub's recorded state, and coverage limits.
