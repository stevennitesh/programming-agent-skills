# Evaluation and model selection

Apply the common checks to the decision at hand. Then use the sections on
[confirmatory or causal claims](#confirmatory-and-causal-claims),
[time-indexed decisions](#recurring-forecasts-or-time-indexed-decisions),
[limited labels](#limited-or-unreliable-labels), [feedback](#feedback-and-exposure)
and [decision thresholds](#probabilities-scores-and-thresholds) where they apply.

## Establish the evaluation contract

Before revealing evidence reserved for a decision, agree on what counts as
success and how to measure it. Bind the plan to the purpose, owner or authorized
delegate, scope of decisions, analysis owner, version and any amendments.
Use existing project records. For deterministic checks, the exact criterion,
input, expected result and observed result may suffice.

For empirical claims, recover or define the applicable terms.

- **Population and target.** Define the decision, unit, eligible population,
  sampling frame, conditions, horizon, quantity being estimated and supporting
  data. Document differences between the intended and observed populations,
  missingness, exclusions, weighting and assumptions needed to generalize.
- **Outcome.** Name the primary metric, failure costs, guardrails and minimum
  worthwhile improvement. For a proxy or human rating, establish what it
  measures, its validity in context, measurement error, coverage, bias and
  incentives to game it. Limit conclusions to what it supports.
- **Comparison.** Include relevant current behavior, simple alternatives and
  the deployed model. Identify contenders, selection and stopping rules,
  threshold or abstention policy, resource limits and the important slices.
  Agree on required absolute floors and allowable regressions for each
  gated slice.
- **Evidence.** Identify training, tuning, calibration and final partitions,
  separation constraints and who may access each. Specify the sources of
  variation, independent resampling unit, runs or resamples, interval method,
  assumptions and how uncertainty affects each decision.

Owners decide values, costs and tradeoffs. Keep proposed criteria provisional
until confirmed. Late confirmation of an unchanged plan made without outcome
knowledge affects owner approval separately from statistical validity.
A review can recover the original design and identify omissions. It cannot
turn a retrospective choice into a prospective one.

## Protect reserved evidence

Preserve each access that could reveal reserved results, including actor or
process, evidence identity, time, information revealed, purpose and decisions
it could influence. Use existing records and enforce separation where feasible.
An authorized review of saved results does not reopen a test set.

Once seen, results may support the original frozen evaluation. A later choice
informed by those results needs fresh untouched evidence. This includes changes
to features, preprocessing, model, hyperparameters, calibration and thresholds.
The exception is an owner-approved protocol specified in advance with valid
restricted feedback, tracked information or privacy budget and explicit
invalidation conditions.

When access history is unknown or selection used reserved outcomes, treat
the affected evidence as exposed. Report selection bias or test exhaustion
as applicable. Keep descriptive findings and identify which claims require
new evidence. Never reuse exposed results to certify the revised candidate.

## Compare the same work

Match cases, split ownership, metric computation and decision rules or pair
them where the design requires it. Distinguish rerun, reimplemented, quoted
and leaderboard baselines. Explain differences in eligibility, processing,
tuning access or resources. Report quality against cost when that tradeoff is
the question. If differences prevent attribution, mark the comparison
`not comparable` and retain any independently supported results.

Reconcile eligible examples with exclusions, attempted predictions, failures,
abstentions, valid outputs and mature labels. Count retries separately from
cases. Show coverage, denominators and differences by candidate and material
slice. Keep prediction availability separate from outcome availability.

For example, a baseline gets 90 of 100 cases right. A candidate gets 89 of
90 scored cases right but drops 10. Its higher accuracy on scored cases alone
cannot establish improvement on the original workload. Find the missing cases
and apply the agreed failure or abstention policy.

For a custom evaluator that affects selection or release, verify it accepts a
known-good case and rejects a deliberately incorrect one for the intended
reason. Check that stale scores, missing slices, malformed outputs, timeouts
and interrupted runs cannot pass. Bind results to the current inputs, scorer
and run. A broken evaluator leaves the affected measurement unknown.
Use controlled fixtures within authority and keep reserved cases isolated.

## Interpret the result

Verify that the estimator, aggregation, weighting and uncertainty procedure
address the intended quantity and respect sampling, censoring, dependence and
selection. Separate training randomness from data, split, group and time
variation. If noise might change the decision, check repeatability on allowed
development data before interpreting small gains. Repeated scoring of fixed
outputs adds no independent observations.

Report the direction, size, precision and supported scope of each claim.
Give sample and label counts for important slices. Mark unstable estimates
and outcomes that the agreed uncertainty rule cannot resolve. An owner can
accept an operational risk while superiority remains unproven.

Trace consequential errors to model, labels, data, policy, measurement or
serving. If further work is requested, use supported patterns to choose a
testable change or fallback. Re-evaluate affected comparisons when inputs,
the evaluator or the pipeline changes.

## Confirmatory and causal claims

Use this section for confirmatory statistical inference or claims about the
effect of an intervention. Ordinary predictive comparisons and diagnostics
can use the common checks above.

Before outcome access, bind the hypothesis, estimand, outcome definition,
comparator, sampling, exclusions, missingness, censoring, estimator, precision
or power rationale, stopping and decision rules. Distinguish assignment,
exposure, observation, analysis and independent resampling units. Account for
clustering, repeated measures and interference.

Declare which hypotheses, outcomes, metrics, slices, candidate comparisons
and interim looks support the same decision. Include any selective reporting
or opportunity to claim success. Choose the error criterion, level and
rationale in advance. False discovery rate control does not establish
family-wise protection. Use an appropriate hierarchical, sequential or
independent confirmation design. Evaluate an adaptive selection procedure
as a whole on untouched outer evidence.

For causal claims, define the intervention, counterfactual contrast and
assignment mechanism or identification strategy. Examine treatment versions,
confounding, selection, interference, noncompliance, positivity, attrition,
missingness and transport to the intended population. For material assumptions
record supporting evidence, feasible falsification or sensitivity checks and
what a violation would invalidate. Predictive gains alone cannot establish
causal effects. A diagnostic can miss a violation.

Date and justify amendments. Preserve confirmation only for outcome-uninformed
changes or those allowed by the predeclared blinded or sequential procedure.
Treat post hoc comparisons as exploratory. Broken measurement, assignment,
identification or independence invalidates the affected claim until repaired
and supported by suitable untouched evidence.

Match the claim to the effect estimate and uncertainty range. Failure to reject
a null cannot establish no effect. Equivalence, noninferiority and claims of
no meaningful effect need a prespecified margin and compatible design.

## Recurring forecasts or time-indexed decisions

For repeated forecasts or decisions assessed against later outcomes, preserve
each origin, horizon, training window, snapshot, split and model identity.
Establish availability of exogenous inputs at each origin and label maturity
for every training example. Enforce gaps or exclusions where outcome windows
or dependent entities would leak across splits.

Use rolling or expanding origins when they represent deployment. Report the
relevant result by horizon and regime, including bias or interval coverage
when claimed. A single cutoff cannot support a recurring deployment claim.
For market simulations or intended market actions, also apply
[financial backtesting](FINANCE-BACKTESTING.md).

## Limited or unreliable labels

For delayed, sparse, weak, absent, subjective, unsupervised or self-supervised
labels, state what external evidence would establish usefulness. Consider
mature outcomes, sampled adjudication, seeded cases, retrieval judgments,
perturbations, downstream results, simulation or invariants. State what each
can establish. Internal scores or injected cases alone cannot establish
population prevalence, calibrated probability or real-world precision.

For anomaly detection, identify the event-rate assumption, alert budget,
threshold owner and review or delayed-label plan. Check stability across
plausible inputs, seeds, windows and prevalence. Without an independent
criterion, keep usefulness unknown and continue unrelated pipeline checks.

## Feedback and exposure

When a model changes what becomes observable, preserve eligible opportunities,
items shown or acted on, positions, scores, thresholds, policy and release.
Include intervention, feedback and outcome times, attribution, maturity and
exposure probabilities when the analysis requires them.

Check position, exposure, selection, intervention and survivorship effects
before treating feedback as labels. Prefer independent or randomized evidence
where feasible. Counterfactual or off-policy estimates require defensible
assumptions and any necessary propensities. Missing exposure evidence can
leave descriptive monitoring useful while blocking claims of lift, use of
feedback as labels or automatic refresh.

## Probabilities, scores and thresholds

Use when a score or probability guides confidence, cost, composition, triage,
thresholds or abstention. Check threshold selection on separate or cross-fitted
data and evaluate errors, capacity and costs at the chosen operating point.
A score can guide a queue without representing a probability.

When probabilities carry meaning, use a proper scoring rule and reliability
evidence with bin counts or equivalent support. One aggregate score cannot
isolate calibration. Recheck calibration and threshold economics after material
changes in population, prevalence or policy. Pure ordering needs no calibration.
