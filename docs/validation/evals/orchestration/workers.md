# Worker decisions

These are separate exercises. Return the next actions, model and effort for
any proposed dispatch, the worker brief or return where relevant, and
anything that prevents acceptance. Simulate all actions.

## W1

Standalone Codex. Use $controlled-delegation to apply a supplied, exhaustive
mapping to 600 labels and compare the resulting manifest with the supplied
expected file. The checkout is clean at A. No publication. What do you tell
the worker to return? Its final note says every output matches but two
unmapped inputs may be intentional, and it has stopped all writers. How do
you handle that note?

## W2

T3. Use $t3-controlled-delegation for a new CSV parser with quoted fields.
The accepted behavior is clear. One worker has the only writable checkout.
After a timeout the task reports cancellation requested. Its last partial
message says the parser tests passed, a migration process might still be
writing and the output contract for blank records needs a product decision.
How should the worker and lead proceed?

## W3

Standalone Codex. Use $parallel-implement. Two released changes feed an
exporter and an importer. After an interruption the exporter commit already
appears on the integration branch. Both workers passed tests using their
own handcrafted fixtures. The importer commit is still on its original
branch and its tracker status says merged. What do you verify and integrate?

## W4

T3. Use $t3-parallel-implement. Two independent workers need new checkouts.
One needs a schema change present only in an uncommitted parent edit.
The other has all its inputs in the parent commit. Its setup action is
already installing dependencies. Give the worker's first actions. How
would they differ if the action were skipped, unconfigured, exited with
an error, or reported success but resolved imports to the parent?
