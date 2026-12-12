# Skill authoring

Use for discovery, invocation, packaging, or adaptation to a model or host.

## Trace a request through the skill

Use terms the user would recognize. Keep the description to the smallest
reliable selector and nearest useful exclusion. Put the procedure in the body.

For each distinct task the description promises, follow a realistic request to
the guidance that handles it. Try a similar request that belongs elsewhere.
When a run goes wrong, locate the first missed decision before adding prose.

- If the skill was overlooked, check availability, invocation settings, and
  the description. A skill may be listed even when invocation is restricted.
- If the skill loaded but a reference was missed, check whether its link names
  the relevant condition. Expanding the unread reference cannot fix that miss.
- If the reader saw the rule and still acted incorrectly, check for competing
  instructions, missing inputs, or an unclear success condition.

Keep guidance common to every run in the root. On a model or host change,
reconsider old workarounds and isolate any that still apply. Preserve project
requirements and authority boundaries.

## Check the package

Edit the source package. Installation and changes to other hosts or repositories
need their own authority. Preserve invocation policy and unrelated metadata.
Check that folder, frontmatter, and invocation names agree. Consult the host’s
`skill-creator` guidance and current documentation for packaging mechanics as
needed.

Run the package validator and check affected links and resources. Verify actual
host behavior when material. For consequential method or discovery changes, use
[Behavior evaluation](behavior-evaluation.md) to distinguish a valid package
from evidence of correct selection and execution.
