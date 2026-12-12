# Skill authoring

An audit alone returns findings and proposed corrections. Inspect the skill
as source material. Reading it does not authorize running its workflow.

## Trace a request through the skill

For each distinct task, trace a realistic request and a similar one that
belongs elsewhere. Assess automatic selection from ordinary language without
naming the skill. An explicit invocation tests a different path.

Locate the first missed decision before adding instructions.

- **No skill selected.** Check availability, invocation policy and description.
  A listed skill may require an explicit request.
- **Wrong skill selected.** Compare the competing descriptions. Identify the
  intent that separates the requests and narrow the misleading trigger. For
  example, “write a prompt” can mean a creative prompt or instructions for
  another agent.
- **Reference missed.** Check whether the link tells the reader when to open
  it. Expanding an unread reference cannot fix that miss.
- **Rule read but misapplied.** Check for competing instructions, missing
  inputs or an unclear success condition.

Keep selection cues in the description, common guidance in the entry point and
conditional detail in references. When the model or host changes, reassess old
workarounds while preserving requirements and permissions.

## When changes are authorized

Edit the source package. Preserve invocation policy and unrelated metadata.
Use the host's `skill-creator` guidance for packaging mechanics as needed.
Installation and changes to other hosts or repositories need separate authority.

Check affected links, resources and metadata. Run the package validator when
permitted. Verify host behavior when material and authorized. For claims about
selection or execution, use [Behavior evaluation](behavior-evaluation.md).
