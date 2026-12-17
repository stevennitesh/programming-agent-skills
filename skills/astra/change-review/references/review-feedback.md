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

A single review stays a single review unless follow-through is authorized.
Honor explicit budgets and stricter limits. Otherwise allow up to three
rounds, including the initial assessment. Extend to at most five total only
when a specific high-consequence risk justifies more evidence, such as data
loss or materially incorrect financial results. Explain why before extending.
Parallel opinions on the same candidate form one round. A new reviewer or
a repair does not reset the count.

- Before another round, compare the change to its original scope. Isolate
  unrelated work. If a repair would expand the agreed behavior materially,
  resolve that decision with the owner before expanding it.
- Recheck only open findings, changed behavior and affected dependencies.
  Send the old and new versions, findings, repairs, objections and evidence.
  Require a disposition for each open ID. Revisit broader coverage only when
  the change invalidates it. Stop when required coverage is complete and only
  optional polish remains.
- For a repeated material disagreement, isolate the deciding fact. When
  authorized and within budget, use the calling workflow's adjudication
  route for a focused decision. Count that assessment within the limit.
  Do not repeat an unchanged argument or delegate an owner's risk decision.

Report rounds used, significant scope growth, decisions, verified repairs
and outstanding gaps. Report costs only when observed. An exhausted budget,
unavailable reviewer or unresolved dispute cannot establish approval.
Use Finding standards for a required verdict and continue independent
authorized work.
