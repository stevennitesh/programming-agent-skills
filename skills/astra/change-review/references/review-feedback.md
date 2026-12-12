# Review feedback

Apply [Finding standards](finding-standards.md) to each claim against the
current version. For GitHub feedback retrieval or authorized replies and
resolutions, use PR delivery's
[GitHub review threads](../../pr-delivery/references/github-review-threads.md).

## Assess the claim and proposed fix separately

Keep supplied IDs. Check the requirement, trigger and consequence against
the current code and, when available, the version the reviewer saw. Explain
each conclusion.

- **admitted** — the evidence supports an actionable finding.
- **disproved** — evidence rules out the claim.
- **unclear** — a material fact or owner decision is missing.
- **superseded** — a change to the code or governing decision makes the
  comment inapplicable.

A valid finding can have an unnecessarily complex or incorrect remedy.
When repairs are authorized, choose the smallest sufficient correction
that preserves accepted behavior. Reviewers stay read-only while the
execution owner makes changes. Replies, resolutions, publication, merge
and risk acceptance each require existing authority.

## Verify repairs across versions

Track validity separately from repair status. Preserve the original ID,
affected version, decision and decisive evidence across rounds. A later
report can omit a finding without resolving it. If earlier evidence is
unavailable, label any fresh review and limit claims about prior fixes.

Verify each correction against the original failure. Review the changed
code for new problems, revisit open items and refresh any coverage the
repair invalidates. Use [Impact analysis](impact-analysis.md) for changes
to ownership, validation, persistence or compatibility. Reuse unaffected
evidence, including after editorial changes that preserve requirements.

## Bounded review and repair loops

Respect the user's budget. If none is set, choose a round or cost limit
suited to the risk. Report usage only when available. Finish when required
review is complete, each finding has a supported decision and required
in-scope repairs are verified.

If the budget runs out, a dispute repeats without new evidence or a required
reviewer is unavailable, report outstanding items and limits. None of these
conditions grants approval. Continue other authorized work where possible
and use Finding standards for any required gate verdict.
