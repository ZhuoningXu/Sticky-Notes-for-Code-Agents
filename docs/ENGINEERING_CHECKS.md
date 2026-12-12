# Tests and recorded results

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

The dispatcher test uses a fixture notebook. Claude Code 2.1.345 passed both commands. If 2.1.273 reports that `session.root` is not an event, use a compatible Claude Code runtime for the dispatcher test.

## Recorded results

| Evidence | Observed outcome | What it supports |
| --- | --- | --- |
| [Engineering evaluation](../results/engineering/README.md) | 95/95 expected outcomes across 19 synthetic scenarios × 5 repeats. | Delivery and skip/block behavior. Ideal manual refresh and automatic delivery each match 35/35 fresh nonempty payloads. |
| [Codex live smoke](../results/live-smoke/README.md) | Four fixture checks passed. | Initial delivery, a saved update, pause in a fresh chat and model-driven MCP list/read. |
| [Native-note coding](../results/native-coding/README.md) | UI-authored notes and real code changes; seven tests passed per condition. | The installed hook supplied the notes saved in the macOS app. |
| [Coding pilot](../results/delivery-pilot/README.md) | Three explicit-note and three automatic runs; all passed seven tests. | The runner placed the same notes in the prompt or supplied them through the hook. |
| [Claude manual coding](../results/claude-demo/README.md) | Actual Insert, coding, seven independent tests, saved edits, pause, restore and Copy/Paste. | Manual Desktop integration and observed action counts. |
| [Claude automatic delivery](../results/claude-automatic/README.md) | Two responses without Insert, including a changed marker on the next message. | Actual Desktop automatic delivery and saved-note updates. |

The Claude writing example starts with a message sent before connecting. The [demo guide](../demo/README.md) keeps the chat connected and starts with the global switch off. In both workflows, compare the final line of the reply with the current fourth note.

## Reading the status

- Codex reports `context_prepared` when the hook prepares the block. The coding comparison also checks the host's `hook/completed` event.
- Claude reports `context_accepted` when the submission retains the block. Manual Insert puts text in the draft for review.
- Check the final reply against the saved instructions. In the Codex article demo the reply used all three headings but omitted `STICKY-DEMO-OK`.

For installation use [Codex setup](SETUP.md) or [Claude setup](GETTING_STARTED.md). For new observations use the [live record template](LIVE_DEMO_CHECKLIST.md). Raw notes, logs and host configuration stay in ignored local directories.
