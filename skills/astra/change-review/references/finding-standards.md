# Finding standards

Use the same standard for fresh findings and supplied feedback.

## What qualifies

Tie the finding to accepted intent, a repository rule, supported behavior
or a concrete maintenance cost. Show how the change introduces or worsens
a reachable problem or leaves an accepted requirement unmet. An unchanged
line can be responsible if the change activates that path. Explain the
connection. Leave unrelated pre-existing issues outside the review.

When an obligation is disputed, check the governing source, including
domain rules, external contracts and migration requirements. A test and
an agent-written plan can share the same mistaken assumption.

Give direct evidence of the trigger and consequence. Combine symptoms of
one cause. Recommend a correction or proof proportionate to the impact.
A design preference or speculative hardening belongs outside the findings.
Duplicated policy that forces callers to coordinate changes can justify
a maintenance finding.

## Priority and blocking

Assign priority by demonstrated impact and reach.

- **P0** covers urgent catastrophic production, security, privacy or data failures.
- **P1** covers major correctness, contract or operational failures.
- **P2** covers meaningful bounded failures or maintenance costs.
- **P3** covers lower-impact actionable problems.

Decide blocking separately against the applicable acceptance criteria.
A P2 can block a required outcome. A rare but reachable failure involving
data loss, compatibility, security or concurrency can still be serious.

## Missing proof and gate decisions

Report unavailable optional checks as limits. Missing evidence needed to
judge a requirement leaves coverage incomplete. If the change itself must
supply specific proof and omits it, report that omission when supported.
Keep any claim about defective behavior separate.

When a gate verdict is requested or required, use the applicable outcome.

- **blocked** — a verified finding requires correction to satisfy behavior
  or policy. Also identify any incomplete required coverage.
- **incomplete** — required version identity, source, coverage or evidence
  remains unresolved and no blocking defect is established.
- **needs owner decision** — required coverage is complete and no required
  correction remains, but a known material risk still needs its owner's
  acceptance.
- **pass** — required coverage is complete, no required correction or
  decision remains and the authorized owner has addressed any material
  residual risk.

Identify required corrections, nonblocking findings and any pending decision
and its owner. Risk acceptance cannot fill a gap in required proof. A verdict
applies only to the reviewed version and grants no delivery or risk authority.
