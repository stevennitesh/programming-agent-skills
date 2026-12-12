# PR monitoring

Monitor the identified PR until the requested condition, handoff or blocker.
A one-time status question needs only a current read. When the request is
observation alone, report actionable failures without changing the PR.

## Own the wait

Handle actionable state already present before waiting. Use one monitoring
owner per PR. Reuse an existing supported watch. Delegated reviewers do not
inherit monitoring. Prefer host events when available. Otherwise use a
bounded wait or space status reads by expected progress and rate limits.
Avoid overlapping waits and keep unchanged states quiet. Routine delivery
needs no custom watcher or recurring automation.

## Recheck after a signal

A notification or successful watcher exit prompts a fresh read. Confirm
whether the PR remains open, closed without merging or merged. Check the
head, relevant base changes and outstanding conditions. Carry forward earlier
findings that still apply. A branch falling behind warrants a base update
only when policy or behavior requires it.

When checks disagree, compare the expected jobs with the actual runs,
revisions and latest applicable attempts. Distinguish unavailable evidence
from a failed job, and unknown mergeability from a confirmed conflict.
Investigate infrastructure failures before changing code.

For rate limits or transient access failures, respect reported retry times.
Use another supported interface if it provides the needed identity and
coverage. It may share the same quota.

## Resume or hand off

When interruption could lose progress, retain the PR, last observed head,
open findings, pending checks, next authorized action and owned watch
resources in the existing handoff or task record. Refresh live state on return.

At completion, handoff or a blocker, release only watches this run owns
and verify release where supported. Report material limits and what remains.
