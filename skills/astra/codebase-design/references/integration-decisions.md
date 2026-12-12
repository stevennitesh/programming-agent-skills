# Integration decisions

Use the sections that could change the decision. Identify which guarantees
the evidence supports and which still need verification. Stay within the
original request.

## Shared state and caches

Find the authoritative state and every writer that can affect the guarantee.
Define completion from the caller's perspective. Check what the actual
transaction, synchronization or remote protocol can enforce. Choose a
representation based on real access patterns, scale and consistency needs.

If a remote write succeeds but its acknowledgement is lost, how can the
caller discover the outcome before retrying? Distinguish an uncertain result
from pending, failed or completed work. Use identifiers, deduplication or
compensating actions only where the workflow requires them. A coordinator
alone cannot make independent writes atomic.

For caches and derived views, decide how stale a value may be. Identify
which decisions, especially permission checks and concurrent updates,
must consult the authoritative source.

## Access crosses a trust boundary

Identify the caller, protected operation or data and where permission is
enforced. Trace an allowed and a forbidden case through the actual entry
path. A valid request can still be unauthorized. A check in an optional
caller leaves other paths unprotected.

## External interfaces and dependencies

Separate domain policy from vendor or transport details when they change
for different reasons. Expose the errors, resource lifetimes and controls
callers need. Keep vendor formats and configuration with the code that
translates them.

An adapter can earn its place by isolating vendor behavior even when there
is only one implementation. Avoid widening a public interface solely to
accommodate a test double.

An in-memory substitute can exercise application policy. If the decision
depends on database isolation or durable recovery, check that property with
the actual storage system when authorized. Otherwise report the evidence gap.

## Replacement, migration and stored data

Identify the new owner, how callers and data will move, and which code,
configuration, tests and guidance can retire afterward. Check for consumers
that a symbol search can miss, such as configured entry points, background
workers, saved records and independently deployed clients.

When everything can move together, prefer one supported contract. If a real
consumer requires overlap, specify which old and new readers and writers
must work together. Give temporary compatibility a removal condition.

For data conversion, decide when it happens and how to handle concurrent
writes. Identify where rollback stops being safe, such as when an older
version cannot read new records or undo an external effect.
