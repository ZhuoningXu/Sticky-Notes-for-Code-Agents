# Verification and evidence

This page separates local checks from recorded host behavior. It is an evidence index, not a changelog. Environment versions and dates belong to each result's reproducibility record.

## Run local checks

Prepare dependencies using the [development guide](../development/README.md), then run from the checkout root:

```sh
bash scripts/check.sh --core
bash scripts/check.sh --all
```

Run either the core suite or the full suite as appropriate. The full suite includes the core checks. These commands use fixtures, make no model calls and do not install agent integrations.

| Component | Coverage |
| --- | --- |
| Native self-checks | Persistence, editing, history, bindings, acknowledgements, title aliases, message following and byte boundaries. |
| Codex tests | Scope, exact session identity, immutable snapshots, fixture compaction restore, setup, trust definitions and local diagnostics. |
| Native/Python comparison | Same Codex payload formatting and byte counts. |
| Demo smoke | Actual hook subprocess with synthetic updates, deletion, isolation, pauses, oversize and scope. |
| MCP | Reader validation, history exclusion and real local SDK stdio calls. |
| Claude Node tests | Explicit connection, Insert/deduplication, automatic context, identity/gates, size limits and downstream failures. |
| UI probe | Local diagnostic filtering and draft capability gates using a fake host. |
| Evaluation tests | Scoring, safe result export and live-test isolation. |

Additional local Claude runtime checks, when the compatible CLI is installed:

```sh
claude plugin validate development/integrations/claude-code
claude plugin test development/integrations/claude-code
```

The real dispatcher fixture is still a local test. Neither validation nor packaging proves a Desktop plugin is installed or that a model used its notes.

## Recorded results

| Evidence | Observed outcome | What it supports |
| --- | --- | --- |
| [Engineering evaluation](../results/engineering/README.md) | 95/95 expected outcomes across 19 synthetic scenarios × 5 repeats. | Delivery and skip/block behavior. Ideal manual refresh and automatic delivery each match 35/35 fresh nonempty payloads. |
| [Codex live smoke](../results/live-smoke/README.md) | Four fixture checks passed. | Initial delivery, a saved update, pause in a fresh chat and model-driven MCP list/read. |
| [Native-note coding](../results/native-coding/README.md) | UI-authored notes and real code changes; seven tests passed per condition. | The native note → hook → coding path; the record explains the UI coverage limits. |
| [Coding pilot](../results/delivery-pilot/README.md) | Three explicit-note and three automatic runs; all passed seven tests. | A small coding comparison with programmatically assembled explicit notes, not human copy timing. |
| [Claude manual coding](../results/claude-demo/README.md) | Actual Insert, coding, seven independent tests, saved edits, pause, restore and Copy/Paste. | Manual Desktop integration and observed action counts. |
| [Claude automatic delivery](../results/claude-automatic/README.md) | Two responses without Insert, including a changed marker on the next message. | Actual Desktop automatic delivery and saved-note updates. |

Read the linked records for exact prompts, client/model configuration, counts and limitations. Do not combine distinct experiments into one success rate. The automatic Claude record's plain baseline was taken before connection; it is not an observed global-OFF trial. The [demo guide](../demo/README.md) describes the procedure to run and record yourself.

## Interpretation and limits

- A clean source-copy check on the development Mac is not a fresh-machine installation. Another Mac and every host release remain unverified.
- `context_prepared`, accepted context, accepted draft text and model compliance are different observations.
- Claude Desktop Code is the verified Claude surface. Terminal/VS Code composers remain unverified.
- Native Codex Insert and pre-submit sidebar tracking are unavailable. The UI probe is separate from the product's Insert button.
- Real note-bearing compaction recovery, a broad repository-task study and a user timing study have not been performed. Local compaction fixtures do not establish real-host recovery.
- Existing results do not establish a general memory, accuracy or response-speed improvement. Record output failures, including any missed demo marker, separately from delivery status.

For installation use [Codex setup](SETUP.md) or [Claude setup](GETTING_STARTED.md). For new observations use the [live record template](LIVE_DEMO_CHECKLIST.md). Raw notes, logs and host configuration stay in ignored local directories.
