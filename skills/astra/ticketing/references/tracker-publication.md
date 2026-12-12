# Tracker publication and repair

Use before authorized tracker changes. The caller determines which items and
actions are in scope. Apply the project's rules for states, relationships,
claims and closure.

## Prepare the changes

Resolve the project, target identities, existing work and active owners.
Look for equivalent work beyond title matches. Preserve unrelated content
and claims. Coordinate changes to live assignments with the execution owner.
If accepted requirements change during delivery, use
[Active delivery revisions](../../shape-work/references/active-delivery-revisions.md)
before changing affected items.

Check the destination and audience before sharing bodies, comments, links
or attachments. Keep secrets and private details out of shared text. Preserve
the necessary decision or use an approved source the recipient can access.
Add attribution only when policy requires it.

Check the [Work-item brief](work-item-brief.md) before changing readiness.
If the tracker lacks an accurate state for blocked work, leave that transition
unresolved and report the gap. If configuration or access prevents a write,
return the usable draft or proposed correction. Ask only about additional
effects that need approval.

## Apply and verify

Refresh affected state when intervening activity matters or use conditional
writes. Reconcile unexpected changes before proceeding. Reuse matching items
and create missing work only when authorized. Record which draft corresponds
to each confirmed tracker identity.

Use the configured relationships, including native links where required.
Repair dependencies before closing an item that could unblock others.
Keep new or materially changed assignments out of ready states until you
verify their contents and required links.

Read back changed content, labels, relationships and ownership from the
tracker. Verify what can actually start from the observed dependencies.
Check that the next actor can reach required sources.

For local Markdown, use the canonical checkout. Worker copies are snapshots.
Publishing local tickets grants no Git commit authority.

## Recover from uncertain results

If a write fails, partly succeeds or times out, pause dependent writes.
Inspect actual state before retrying. For example, if issue creation times
out, look for the created issue and confirm its identity before adding
links or attempting another create.

Resume from confirmed results. Preserve ambiguous claims and leave affected
parents open until ownership and completion are established. Report verified
effects, including any verified rollback, and what remains unresolved.
