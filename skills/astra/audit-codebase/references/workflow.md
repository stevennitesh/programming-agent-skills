# Prepared work and verification

Use the [atlas helper](../scripts/atlas.py) for the selected operation.
Commands use UTF-8 on Windows. A focused answer in chat needs no packets.

## Prepare the selected stage

```text
python <atlas.py> prepare-audit --repo-root <repo> --report <report> --subsystem <id>
python <atlas.py> prepare-analysis --repo-root <repo> --report <report> --candidate <id>
python <atlas.py> prepare-outcomes --repo-root <repo> --report <report> --target candidate:<id> --type implemented --type verified --check <receipt-id>
```

Prepare before investigating the source. Keep the generated guards and fill
the judgment fields. Existing packets are never overwritten. For a single
packet, `--output` can name another JSON file beside the report.

- Repeat `--subsystem` or `--candidate` for separate packets from the same
  revision. The helper checks every selection and destination before writing
  drafts. Omit `--output` for multiple selections. Use `--affected-subsystem`
  to expand the scope of an audit or analysis.
- Repeat `--target` for one outcome packet covering several targets. Outcome
  and gap packets bind each target's source separately.
- Use `--path` for extra proof inputs such as fixtures or test configuration.
  These paths apply to every selected target and outcome type.

Repeat `--type` to compose several lifecycle events for the same targets in one
guarded outcome packet. Event order follows the supplied types. Fill each event's
judgment and any delivery reference. `--check` binds receipts only to `verified`
events and requires that type. Publishing one stage changes the same target's
guard, so separately prepared stages cannot share an independent batch.
Use one composed packet or publish and reprepare each later stage serially.

For a long proof-input list, use repeatable `--paths-file <paths.json>` wherever
`--path` is supported. Each UTF-8 file contains a JSON array of exact
repository-relative file paths, for example `["src/check.py", "tests/test_check.py"]`.
The list filename resolves relative to the repository root; its entries add to
explicit `--path` values with the same validation and source binding. Ordinary
directories do not expand recursively; select their exact files.

## Compare source inputs

When inputs change, inspect the delta before preparing a replacement. Reuse
judgments only after establishing that the supporting evidence still applies.

```text
python <atlas.py> source-identity --repo-root <repo> --compare <packet.json> --limit 20
```

It accepts a source packet, the `source-identity` response, or a prepared manifest
with top-level `source_identity`. `matches` and bounded mismatch categories and
paths report the result; additional `--path` or `--paths-file` values require those
paths to be present in the expected packet. These fingerprints include source
kinds and Git state; comparing them to plain file SHA-256 values is not equivalent.

## Publish independent results once

```text
python <atlas.py> publish-batch --repo-root <repo> --report <report> --id selected-owners --packet audit-subsystem=<alpha.json> --packet audit-subsystem=<beta.json>
```

Use the same packet shape for direct and authorized delegated work. Workers
supply judgments and evidence in their assigned packets; the coordinator owns
publication. The helper validates the whole batch and makes one guarded write,
then reads it back. `--validate-only` checks without publishing.

Prepared packets retain their investigated source snapshots. Report guards may
advance only when ownership, selected records and work, assigned outcome types,
and source identities still match. Full re-audits also guard the owner's retained
work because historical IDs can return. Source drift or a same-target conflict
rejects the whole batch. Raw manifests require the exact report revision.

After interruption, inspect the current report. Retry with the same batch ID
and packets so the embedded receipt can confirm earlier publication. Use a
new ID for a different decision batch. Never bypass the writer lock.

## Append a narrow follow-up

Use `prepare-audit --append` and publish it with `append-findings`. Supply a
meaningful trace summary and new finding/candidate IDs. Existing analyses, audit
source identities, and lens coverage remain intact. New records bind to their own
inspected source. The append operation accepts no replacement lens coverage,
coverage prose, or audit recommendation. Use a full audit only when reassessing
that broader scope; it intentionally replaces the current audit and retains its
previous records in history.
Keep an ID for the same claim. Give a materially different finding or proposal
a new ID so previous work outcomes do not apply to it.

## Capture or carry a check

```text
python <atlas.py> verify --repo-root <repo> --report <report> --id regression --target candidate:<id> --environment <host-runtime> --path <proof-input> -- <command> <arguments>
python <atlas.py> verify --repo-root <repo> --report <report> --id after-commit --target candidate:<id> --environment <host-runtime> --path <proof-input> --reuse regression -- <command> <arguments>
```

`verify` runs an already-authorized command in the repository, saves its combined
output beside the report, and records the command, exit code, environment digest,
log digest, source before/after, content inputs, ownership, and source drift. It
does not choose a test strategy or mark a finding fixed. A failed command or
source-mutating check is recorded as insufficient proof; the CLI returns nonzero.

Carry-forward creates a new receipt referencing the original. It requires a
passing, drift-free receipt, unchanged candidate membership, log, command,
environment, input paths, file contents/kinds/executable bits, and implicated
ownership. Index-only or commit-only changes can qualify while retaining
original source fingerprints. Gitlinks retain strict identity checks.
Include every meaningful proof input. Do not reuse a check if unrecorded
dependencies, remote state or the external toolchain changed.

If reuse fails, inspect the reported categories and changed paths. An environment
mismatch does not reveal which variable caused it. Recheck the affected inputs.

Use `prepare-outcomes --type verified --check <receipt-id>` to bind the receipt's
proof inputs and evidence references automatically. Repeat `--check` as needed.
Supply the conclusion that the check supports. A verified outcome referencing
receipts rejects failed checks, changed proof contracts or logs, and mismatched
source. Inspection also marks verification changed when a referenced log disappears
or changes. Implementation, commit and deployment remain separate outcomes.
Direct evidence can also establish an outcome without the command wrapper.
The CLI returns a compact receipt summary. Complete snapshots stay in the report
and are available through selected inspection with history or `inspect --full`.

## Record evidence gap decisions

```text
python <atlas.py> prepare-gaps --repo-root <repo> --report <report> --lens <subsystem>:performance
python <atlas.py> record-gaps --repo-root <repo> --report <report> --manifest <gaps.json>
python <atlas.py> status --repo-root <repo> --report <report> --gaps
```

Repeat `--lens` or use `--finding <gap-id>`. Fill each prepared row's
`summary` and `evidence` before publishing.

- For `closed`, give the deciding observation and clear `remaining_question`
  and `revisit_when`.
- For `narrowed` or `deferred`, fill both fields. State what the evidence
  settles, the smallest remaining check and any missing input or decision.
  Explain who chose to defer and why in the summary. If you deferred a local
  benchmark, say so. Do not attribute the choice to the user without evidence.

The latest applicable decision supplies the revisit condition. Until then,
an open finding uses its original `reentry` when supplied. A replacement
claim cannot inherit an old closure. Check for changed inputs. Decisions
preserve original coverage and do not verify fixes.

Use `status --gaps` for counts and questions, then `inspect --gaps` with
`--subsystem` or `--finding` for evidence. Follow `gaps_has_more` with
`--offset` to cover the full selection.
