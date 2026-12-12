---
name: wizard
description: Guide a private sign-in, credential entry or other human-only prerequisite. Prepare a procedure for later use or verify readiness and resume authorized work. Exclude ordinary setup and agent-operated verification tooling.
---

# Wizard

Use only when explicitly requested. Keep secrets and private session input
and output with the human. Match the stopping point to the request.

- **Prepare for later use.** Deliver the checked instructions or script,
  its exact run command and intended effects. Leave the live step to the human.
- **Launch a private session.** Verify that the human can see and control the
  session without agent observation, recording or polling. If you cannot
  establish that, give the exact action to run privately.
- **Unblock ongoing work.** Choose a safe check before handing off. Continue
  independent work while the human acts.

## Prepare the human step

Identify the target and what only the human can do. Handle authorized setup
and ordinary repairs yourself. Reuse a current result if it already establishes
the requested outcome. Prefer an existing login or credential tool. Check the
entry point and required permissions in the intended shell or app.

Before credential entry, check the effective account, profile and destination
using non-secret information. Resolve any unexpected endpoint override before
the tool sends a credential.

Add a script when requested or when it helps with validation, persistence or
recovery. For custom input capture, secret storage, consequential effects,
recovery or custom status output, use the relevant sections of
[Inputs, effects, and recovery](references/inputs-and-effects.md).
Exercise authored procedures with dummy data on isolated targets, including
material failure and cancellation paths. Repair defects in scope and report
what you could not check.

Give the human the exact action, its target and effect, and what happens next.
Include cancellation or retry guidance when it affects the outcome. Keep
secrets out of launch arguments and environment overrides. Launch only when
requested and stay within the authority granted for each effect.

## Verify the prerequisite and resume

Prefer an existing read-only check for the intended account, project and
environment. Trust an exit code only if it establishes the required outcome.
Limit success and failure output to relevant non-secret facts before it reaches
the agent. Never ask for secrets or inspect credential files, environment
dumps or private transcripts to verify success.

Storage, provider acceptance and application readiness establish different facts.
For readiness, use the application's configured credential path in a minimal
authorized check. If the task requires a new credential, rule out an existing
session, cached credential, alternate profile or environment override that
could explain success. A non-secret key identifier from the application may
settle this. If the source remains uncertain, report the change as unverified.

A brief “done” can signal when to run the check. If only the human can observe
the result, ask for the specific non-secret fact needed and attribute it to
them. Resume authorized work once the evidence satisfies the prerequisite.
Otherwise identify the remaining gap. If interrupted, preserve the target,
pending action and check in the existing task record when available.
