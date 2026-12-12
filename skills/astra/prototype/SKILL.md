---
name: prototype
description: Run a focused experiment or interactive demonstration to resolve uncertainty about feasibility, behavior, integration or performance. Exclude routine verification, root-cause diagnosis and sustained optimization.
---

# Prototype

Run the smallest experiment that can settle a decision. Reuse existing
evidence if it already answers the question. Use
[diagnosing-bugs](../diagnosing-bugs/SKILL.md) to explain an existing
failure and [hillclimb](../hillclimb/SKILL.md) for sustained optimization.

## Decide what would change the answer

Name the uncertainty, the decision it affects and the observation that
would distinguish the outcomes. Set the relevant conditions and success
criteria before the decisive run. Include a failure or recovery case when
that could change the choice. Leave product preferences to the user.

A single check may suffice. When comparing approaches, try materially
different options under equivalent conditions. Include current behavior as
a baseline when useful. Simplify the setup while preserving the property
under test. For state changes, integrations, visual interactions or variable
measurements, use the relevant section of [Evidence methods](references/evidence-methods.md).

## Run and check the experiment

Use the repository's scratch area or an authorized temporary location.
Use an isolated checkout or development target when the real layout,
runtime or stored state matters. Check where writes actually go. Local
files can still point to a shared database or service.

Exercise the behavior and confirm the check can detect what matters.
If a false positive is plausible, try a safe case that should fail or
verify the outcome independently. For example, a job may finish naturally
after a cancellation request. Check how the job ended.

Separate automatic behavior from retries, fallbacks and manual intervention.
If a manual stop lets a session resume, that demonstrates recovery. Automatic
cancellation still needs its own evidence.

Repair ordinary setup or measurement failures within scope and retry.
If the check never reached the behavior, report that gap and leave the
outcome open. If the question or success criteria change, say so and
collect fresh evidence for the revised claim. Stop when the answer is
clear, more work is unlikely to change the decision or progress is blocked.

## Use the result

Explain what happened, under which conditions and how the result affects
the decision. Limit claims about simulated components to the properties
the simulation preserved. If inconclusive, name the smallest observation
that would settle the question and what prevents obtaining it.

Include material findings in the current task's response. Deliver requested
demos or replay instructions and identify any missing deliverables. Preserve
requested artifacts and needed reproduction details. Stop processes and
services you started unless they need to stay available for the user.
Identify anything left running. Remove only your disposable material.

A prototype-only request ends with the result. Resume already authorized
implementation when unblocked. Before reusing experimental code in production,
evaluate its ownership, quality and integration. The experiment grants no
additional authority for external effects.
