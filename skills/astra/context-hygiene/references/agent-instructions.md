# Agent instruction files

## Repository scope

Check which instructions the intended host loads at the starting location
and which require following a link. Keep package rules with the package.
If an agent starts at the root, make the package guide discoverable before
the agent chooses a command. Preserve compatible instructions for other tools.

Keep brief local requirements inline. Split guidance only when its size,
audience or conditions for use warrant a separate file. A missing preferred
file alone is no reason to change the layout or block work.

## Domain decisions

When project meaning affects a decision, point to the maintained source
and say when to read it. For example, “Before changing the scoring formula,
read the metric definitions in `docs/evaluation.md`.” Verify the actual
path and distinguish accepted decisions from proposals and current behavior.

Avoid empty records or copies of decisions. Resolve missing meaning with
the owner or user when it would change the work.

## Pack availability

For pack adoption, check whether the intended host can discover the relevant
skills. Distinguish missing skills or unverified host access from repository
readiness. Reuse the host's installation. Follow the pack's installation
instructions only when host setup is separately authorized.

## Global scope

Only edit global guidance when explicitly requested. Preserve personal
preferences, unrelated content and the installer's managed bootstrap section.
Keep durable cross-repository preferences and host constraints here. Project
commands, facts and policies belong to the repository. Leave delegation and
context inheritance to the user, runtime and executing workflow.
