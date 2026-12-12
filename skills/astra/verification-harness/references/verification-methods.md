# Verification methods

## Browser previews and exports

Before relying on browser checks, open the actual preview URL through a
permitted browser. If access fails, record the blocker. A listening server
alone leaves browser access unverified.

Use stable controls. After switching views, confirm both the selection and
the content that loads for it. For an export, distinguish triggering the
download, receiving the file and opening it in the intended consumer. Check
through the last step the request requires. Exercise viewer-specific inputs
and restrictions on the final artifact when they matter.

For example, seed rows in two categories. Select one category and confirm
the dashboard updates. Open the new export and check that it contains the
selected rows and excludes the others. A single-category fixture could let a
broken filter pass. For comparisons across components or views, see
[Evidence methods](../../prototype/references/evidence-methods.md).

## Asynchronous work and wrappers

For consequential work, keep the operation ID or another safe way to look
up the result. Follow the same operation from acceptance to the required
effect. If delivery fails, check whether the action already took effect
before repeating it.

Check what the caller actually receives. For example, run a deliberately
failing child command through a CLI wrapper. Confirm the wrapper reports
failure to its caller and retains enough detail to identify the failed
step. If a tool reports success on early exit, check for evidence that the
intended assertion finished. Distinguish skipped checks from passed checks.
For missing callbacks or hidden worker errors, see
[Intermittent and asynchronous failures](../../diagnosing-bugs/references/investigation-methods.md#intermittent-and-asynchronous-failures).

## Shared fixtures and Windows temporary storage

Check where writes resolve before destructive setup or cleanup. Set state
paths before imports that cache them. Use separate writable locations for
concurrent runs. If a shared instance cannot be isolated, avoid competing
drivers. Track processes you start and never stop processes by name alone.

Keep scratch outside test, formatter and build discovery unless inclusion
is intentional. On Windows, if default temporary storage is unusable, set
process-local `TEMP` and `TMP` to fresh, writable, ignored scratch before
launching affected tools. Pytest's `--basetemp` covers only part of the
temporary storage a process or its children may use. If creating hardlinks
still fails, check filesystem support and permissions separately.
