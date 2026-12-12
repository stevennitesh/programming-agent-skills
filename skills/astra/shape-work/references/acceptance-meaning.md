# Acceptance meaning

Use the relevant sections when two apparently valid implementations could
produce materially different outcomes. Specify the observable distinction
and leave the method open unless the project requires one.

## A result passes between stages

Identify the producer, the ordinary consumer and where the result is checked.
State what must survive the handoff, including identity, availability, source
and any issues attached to a particular result.

For example, if an export must preserve unavailable prices, pass a missing
price and a genuine zero through the same export and read the result. The
reader must still distinguish them.

For partial failures, decide what is accepted, what is rejected and where
the user sees each error. A mixed example can reveal whether one invalid row
rejects only that row or the whole file.

## Stored state affects behavior

Identify the authoritative data, who writes it and how readers use it.
Preserve relevant units, derivation, provenance, identity and version rules.
Distinguish calendar dates from instants. If inputs conflict, define which
wins and the expected result. Say what changes advance a governing version
when readers depend on it.

Derive compatibility, migration, rollback and retirement needs from real
callers and saved data. A request for reproducible results alone does not
imply crash recovery, isolation or indefinite compatibility. Keep optional
hardening separate from requirements.

## Success depends on a measurement or stopping rule

For speed, cost, accuracy or capacity, identify the workload or population,
metric, threshold or baseline and operating conditions. Include relevant
numerical tolerances and data assumptions. Flag unknown targets instead of
inventing them.

Check whether the evaluation supports the intended claim. Distinguish data
used to explore or select an approach from independent evaluation data.
Disclose prior exposure or selection effects that limit the conclusion.

For retries or multiple stopping rules, distinguish success, exhaustion,
cancellation and unfinished work. If two rules can disagree, give a case
that shows which takes precedence.

## Match the evidence to the claim

Choose the least costly observation that establishes the agreed result.
A fixture can demonstrate a rule while leaving a live integration unverified.
A prototype supports only the conditions it exercised. For visual requirements,
describe what should appear where and under what conditions.

Preserve required evidence and safe input constraints. If the check is blocked,
name the gap and keep the original acceptance criteria.
