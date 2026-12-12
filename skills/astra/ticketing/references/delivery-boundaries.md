# Delivery boundaries

Use when tickets depend on each other, a migration affects multiple callers
or an experiment could change the plan.

## Make dependency handoffs usable

For each dependency, name the result the next ticket needs and how its
recipient can tell it is available. Record the link using project conventions
and keep the reason in the ticket.

Keep preferred order and shared files separate from dependencies. Show which
items could proceed independently. Leave scheduling and worker counts to
the execution coordinator.

## Preserve meaning across tickets

Put the integration check in the first ticket that can exercise the complete
path. Its acceptance criteria should test the actual output or saved data
through the code that consumes it. Reserve final integration checks for
behavior that requires all the changes together.

Preserve distinctions that affect acceptance across tickets, such as missing
values, rejection behavior, identity, provenance, units, timestamps, versions
and which rule wins when conditions overlap. Keep the required evidence and
safe input constraints. A fixture can test a conversion. Verifying a deployment
requires observing the target.

For example, a CSV export must preserve the difference between a missing price
and zero. If the existing reader already exposes both, the export ticket can
test both through the real reader and inspect the CSV. If the reader converts
missing prices to zero, the export depends on preserving that distinction
upstream. Include the check in the export ticket even if the reader has tests.

## Choose migration boundaries from real constraints

When callers can move together, prefer one coherent migration. If old and new
clients, workers or stored data must coexist, sequence compatibility, migration
and removal around that constraint. Name each stage's guarantee, check and
dependency. Include required rollback and conversion work.

If only the combined change works, keep it together or identify where the
parts will be integrated and verified. Limit temporary breakage to authorized,
isolated, reversible work. Protect shared callers and deployment contracts.

## Use learning to change the plan

Name the uncertainty, the observation that would distinguish outcomes and
the decisions that depend on it. Keep downstream scope conditional. If the
experiment runs out of time, report what remains unknown. Revisit affected
tickets and dependencies before marking them ready. A successful prototype
still needs a separate decision about production use.
