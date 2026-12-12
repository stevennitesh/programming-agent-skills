# Dataset orientation

Reconcile the documentation, available files and observations computed
from them. Counting unique customers in an existing export is descriptive.
Testing whether a new deduplication method improves accuracy requires
a separate experiment.

## Establish what the available data represents

Identify the documented dataset version and the local release, subset, or
transformation being inspected. Determine which expected files or components are
present and which are missing or inaccessible when that affects the question.
Keep documentation claims distinct from facts established in the local data.

Establish the relevant row or event grain, identifiers, relationships between
files, label definitions, units, population, and time coverage. Use the question
to select checks such as key uniqueness, join cardinality, duplicates, missingness,
or class counts. Distinguish rows from independent entities or events when
interpreting coverage or suitability.

Do not infer a label's meaning solely from its name, numeric encoding, or apparent
correlation. Trace consequential definitions to their source and report missing
or ambiguous meaning. For quantitative claims, apply
[Quantitative evidence](quantitative.md) where units, denominators, timestamps,
or other measurement semantics affect interpretation.

## Bound the conclusions to the inspection

Make decisive observations traceable to the relevant files or version and the
query, calculation, or inspection that supports them. Distinguish complete checks
from samples, including the selection limits that matter. A clean sample cannot
establish absence of a problem throughout the dataset.

Explain discrepancies among documentation, artifacts, and observations without
silently choosing the most convenient account. Distinguish a demonstrated mismatch
from an unverified mapping or missing evidence. Keep inferred uses or hypotheses
separate from established properties. Descriptive profiling alone does not
establish predictive value or evaluation validity.

Preserve source data. Cleanup, relabeling, model development and experiments
require their own scope.
