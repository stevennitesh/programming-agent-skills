# Shared model routing

Preserve the selected lead, effort and native mode. These defaults choose
the model and effort for each authorized child assignment. The calling
workflow owns delegation, write access, waiting, review and delivery.

## Choose the route

| Assignment | Model | Effort |
| --- | --- | --- |
| Browser and desktop interaction, including computer use within substantive work | `gpt-6.1-terra` | `medium` |
| Visual extraction, writing from supplied facts and data analysis with a defined method | `gpt-6.1-terra` | `medium` |
| Routine execution, settled bulk work and implementation with settled behavior and design | `gpt-6.1-terra` | `medium` |
| Substantive coding, reasoning, debugging, investigation and uncertain analysis | `gpt-6.2-sol` | `high` |
| Architecture, design advice and candidate review | `gpt-6.2-sol` | `xhigh` |

For **ultra-model-routing**, use `gpt-6.3-astra` at `xhigh` for architecture
decisions or advice, codebase design and escalated [Ultra final review](../../ultra-model-routing/references/final-review.md).
Default candidate review stays on `gpt-6.2-sol` at `xhigh`.

## Distinguish execution from judgment

- Route all browser and desktop interaction as above. Separately classify investigation,
  design and review that use its results.
- Settled work has clear inputs, rules and observable acceptance criteria.
  Extracting specified fields from images, applying a known transformation
  or running a defined check can qualify at any volume. Explaining a new
  failure or deciding an unresolved behavior requires judgment even in a
  small task.
- For other mixed assignments, use the judgment the coherent task requires.
  Keep routine steps and verification with the implementer. Ordinary coding
  choices need no separate design adviser.
- Advisers evaluate ownership, interfaces, reuse or migration. Reviewers
  judge correctness. Collecting fixed evidence and testing one's own work
  cannot establish independent review. The lead retains decisions within
  scope and final acceptance.

## Changes and limits

Use [Native spawning](native-spawning.md) to pass model and effort together.
Apply explicit overrides only within their stated scope. When the work
changes category, preserve useful context and evidence, then reassign under
the workflow's write ownership and support limits if needed.

If a route is unavailable, identify the affected assignment and continue
independent authorized work. Never silently substitute a family, version,
alias or effort. Resolve missing inputs, access and tool failures at their
source.

For a material budget, requested comparison or usage measurement, use
[Telemetry](telemetry.md) before dispatch. Routing defaults alone establish
neither savings nor quality.
