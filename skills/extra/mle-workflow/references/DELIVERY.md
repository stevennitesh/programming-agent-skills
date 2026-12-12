# Packaging and delivery

Use the checks for the requested stage. A review examines the existing
candidate and proof. A request to prepare a candidate ends before rollout
unless the user has also authorized that transition.

## Define what the consumer needs

Identify the release owner, target environment, delivery mode, downstream
consumer and decision. Trace the actual entry point through the output or
effect, including any human step. If the target or consumer is unknown,
describe the readiness gap and verify what can be established offline.

Agree on the relevant inputs, outputs, units, ordering, freshness, latency,
throughput and resource limits. Include privacy, connectivity and failure
isolation where material. Identify which upstream changes could silently
alter meaning. Define a version or contract signal, a check on actual values
or outcomes, and when to alert, degrade or stop.

For stateful actions, define terminal states, attempt identity, retry limits
and backoff, atomicity, deduplication, reconciliation and recovery. Identify
how to verify the outcome when a request times out. For field objectives,
monitoring and actions against live systems, use [operations](OPERATE.md).

## Identify the release and fallback

Bind the immutable candidate to the purpose and evaluation versions, source
and training run, data and split, learned preprocessing, feature and interface
contracts, model, thresholds, configuration, runtime, dependencies, resource
needs, provenance, approval state and known limitations. Record which version
was tested, staged and activated. Recheck affected evidence after any change.

Verify origin, integrity, loader and runtime compatibility before loading.
Never execute untrusted or potentially tampered model artifacts. Apply
[acquired component controls](RISK-BRANCHES.md#acquired-components-and-executable-artifacts)
when material trust boundaries are involved.

Retain the previous known-good combination of model, preprocessing, runtime,
configuration, contracts and compatible state. Establish that a fallback or
rollback restores the required behavior. Identify outputs that require
separate repair or compensation.

## Prove readiness

Before treating a candidate or refresh as validated for production, exercise
the exact package in the named production-like environment. Use representative
inputs through the real entry point and a named downstream consumer for each
claimed behavior. Suppress external effects or reconcile authorized ones.

Verify loading, transformation parity, defaults, thresholds, request and
response semantics, version identity, errors, material fallback paths and
the observable result. Include relevant quality, slice, compatibility,
capacity, policy and resource checks. Unit tests, mocks and health checks can
isolate failures but cannot establish the consumer's result.

Use [evaluation](EVALUATION.md) for empirical gates and grader integrity.
Verify required checks actually stop invalid promotion. A warning alone
cannot enforce a gate. Preserve approvals required by the owner or policy.

## Limit exposure during an authorized rollout

- **Shadow or dry run.** Suppress production writes and user-visible effects.
  Measure integration, parity, skew or load. Actual traffic still requires
  live safeguards. Shadow results alone cannot establish user benefit.
- **Canary.** Bound exposure, select representative traffic and a concurrent
  control, and monitor by release with explicit pause, abort and ramp
  conditions. A canary alone cannot establish causal lift.
- **Controlled experiment.** Verify assignment, exposure, integrity, outcomes,
  guardrails, stopping rules and analysis ownership. Use the
  [causal criteria](EVALUATION.md#confirmatory-and-causal-claims) for impact claims.
- **Batch or stream.** Exercise skipped writes or a bounded partition.
  Limit claims of reversibility to demonstrated replay, idempotency,
  compensation or reconciliation for affected outputs.

After an authorized transition, verify the active version and downstream
effects using [operational read-back](OPERATE.md#resolve-authority-before-effects).
Report the stage actually reached and any remaining conditions for proceeding.
