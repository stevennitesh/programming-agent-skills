---
name: portfolio-presentation
description: Audit or improve how a project's README, reports, charts or demos present the author's contribution and results to external readers. Exclude isolated wording edits, new research or analysis and generic site building.
---

# Portfolio presentation

Use only when explicitly requested. Match the work to the audience and the
requested materials. A focused README pass covers the entry page and the
evidence its claims depend on.

For an **audit**, leave the artifacts unchanged. For each finding, identify
the affected claim or location, show the evidence, explain what a reader
could misunderstand or miss and propose a correction.

For **requested edits**, follow the project's existing conventions. Publishing,
changing the analysis, running experiments, retuning a model and reopening a
held-out evaluation each require separate authority.

## Establish what the evidence supports

Check the implementation, accepted requirements and maintained results.
Distinguish the author's work from inherited code, tools and datasets. Explain
a consequential choice and its tradeoff where it helps a reviewer assess the
work. Separate demonstrated capabilities from plans. Claim deployment,
independent validation or business impact only with evidence. Put material
limits beside the claims they qualify.

Explain important metrics through the question they answer, who or what was
measured and what the result supports. For example, a count of loan approval
records cannot establish how many distinct borrowers received funds.

For analysis, explain how data sources, sampling and preparation affect the
finding. Label proxies and synthetic examples. Distinguish observed patterns
from performance on unseen cases and from causal effects. Preserve uncertainty
and negative or inconclusive results. When recommending action, explain who
could act and under what conditions.
A model score alone cannot establish the outcome of acting on a prediction.

## Give readers a way to inspect the work

Make the problem, the author's contribution and the strongest supported result
clear before setup or code reading. Link directly to the relevant figure,
demo or report section. Use plain language and precise domain terms. Explain
unfamiliar project names and abbreviations. If a sentence could describe an
unrelated project just as well, replace it with a concrete action, constraint
or result, or cut it.

When presenting a runnable example, give the entry point, expected output and
the claim it demonstrates. Keep private inputs and credentials out of public
materials. Distinguish inspecting saved results, running an example and
independently reproducing a finding.

For GitHub notebooks, check the saved output in
[GitHub's static viewer](https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files).
If the result depends on JavaScript interaction, use an available static figure,
export one within scope or link to a renderer the reader can access.

## Reconcile claims at the source

Compare claims, terminology and project status across the requested materials.
Trace decisive numbers and visuals to the data and calculations for the version
presented. When results disagree, check units, labels, denominators, cohorts,
time windows, baselines and evaluation stages before changing any wording.
Report unresolved discrepancies and route methodological defects to the
analysis owner. Never relabel a quantity to force agreement.

For generated figures or reports, locate the maintained inputs and renderer.
When editing, fix the source of the presentation and regenerate affected
outputs within scope. Check that the deliverable includes the corrected version.

Keep axes, scales and comparisons faithful to the data. Provide text alternatives
and cues beyond color for important distinctions.

## Verify the reader's experience

From the rendered opening alone, can a first-time visitor explain what the
author contributed, what the result establishes and where to inspect it?

Follow the main evidence link with the intended reader's access. For public
work, check without the author's credentials. If access requires an account or
special software, offer a shareable alternative or disclose the barrier. Check
the affected layouts at the sizes readers use and compare chart labels and
values with the surrounding text.

Return audit findings or the revised artifacts with a summary of changes.
Name what you checked, distinguish local previews from hosted results and
identify any limits on access, rendering or reproduction.
