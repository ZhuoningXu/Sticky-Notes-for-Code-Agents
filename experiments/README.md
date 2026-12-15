# Engineering evaluation

The local evaluator runs the Codex hook against temporary notebooks. It checks which notes the hook returns, which chat receives them, and how the hook handles empty, disabled or invalid groups.

For the Python coding task, see the [protocol](CODING_PILOT.md), [six-run comparison](../results/delivery-pilot/README.md) and [native editor example](../results/native-coding/README.md).

## Run locally

The local Codex tests use Python 3.9+ on macOS or Linux and run offline with the standard library.

```sh
python3 experiments/evaluate.py --output development/.runs/evaluation
python3 -m unittest discover -s experiments/tests -v
```

The evaluator runs the hook against temporary notebooks and saves the results in `report.json` and `README.md`. A failing case returns a nonzero exit code.

We generated the [published results](../results/engineering/README.md) with this command.

```sh
python3 experiments/evaluate.py --output results/engineering
```

To recalculate the summary from the saved rows, run

```sh
python3 experiments/evaluate.py --summarize results/engineering/report.json \
  --output development/.runs/reanalysis
```

The report records the Python version and machine alongside the timings.

## Replay and snapshot recovery

For Section 5.1 of the report, start in the repository root (`source/` in the submission ZIP).
The [replay script](../report/check_delivery.py) uses the [four writing notes](../demo/README.md#2-add-four-separate-notes)
and a temporary notebook. It runs locally on macOS 13+ with Swift 5.9+, Python 3.9+, and Node.js 20+.

```sh
bash development/macos/build.sh
python3 report/check_delivery.py
```

Compare the six lines with [replay.txt](../report/checks/replay.txt). The Codex hook and Claude Code's
context function each process four notes, an edit to the fourth note, and its deletion.
After removing the client headers, the script compares the text with the Swift editor's Copy output.
Chat B stays selected while chat A sends each request. Only A's notes should appear.

Run the two [Codex snapshot tests](../development/integrations/codex/tests/test_hook.py) with Python alone.

```sh
python3 -B -m unittest -v \
  -k test_compaction_restores \
  -k test_empty_new_turn \
  development.integrations.codex.tests.test_hook
```

[snapshot.txt](../report/checks/snapshot.txt) lists both passing tests. A simulated compaction restores
the original notes during the same turn. A new turn with an empty list clears that snapshot.

## Inputs and protocol

Each repetition starts with a new notebook. Some cases reuse a chat ID to check what happens after an edit or deletion. In one case the editor shows a different chat from the one sending the request.

[The configuration](cases.json) defines eight delivery scenarios, eleven guard and error cases, five repetitions, and a 10-second timeout per call. The [fixtures](../data/README.md) include Unicode and multiline notes.

## Scoring

For each simulated submission, the evaluator checks the hook's response against the expected outcome in the fixture.
Seven scenarios deliver saved notes, one reports an empty list, seven skip delivery or ignore the event, and four block the submission.

- **Text comparison** checks the version header, group ID, note order, whitespace, and wording against the expected Copy format.
- **Scenario result** requires every repetition to pass the content, action, status, exit, and notebook checks.
- **Process time** covers startup, file access, and exit. The summary reports the median, nearest-rank p95, and range across all invocations.

## Failure cases and interpretation

| Input or condition | Required behavior | User-facing recovery |
| --- | --- | --- |
| Notes exceed 2,000 UTF-8 bytes | Block the request | Shorten notes using the live byte count. |
| Broken notebook JSON | Block without changing the notebook | Preserve the file; recover from a valid backup. |
| Duplicate session binding | Block ambiguous delivery | Resolve the duplicate group binding. |
| Missing turn identity | Block the request | Check host compatibility and integration configuration. |
| Paused group/global switch or Manual mode | Skip automatic context | Enable the intended gates when ready. |
| Unbound session or missing notebook | Skip delivery and log the reason | Save a note in the app and connect the intended chat. |
| Outside repository or a subagent event | Ignore | Use the configured parent chat/repository. |

## Codex integration checks

The [runner](../development/spikes/README.md) sends four prompts using your Codex quota. It checks an initial note, an edit in the same chat, a pause in a new chat, and an MCP read. The test process uses its own hooks and notebook.

To export the replies, run

```sh
python3 experiments/export_live_smoke.py \
  --input development/.runs/codex-smoke/report.json \
  --output development/.runs/live-summary.json
```

The [Codex results](../results/live-smoke/README.md) include the client, model, prompts, replies, and MCP calls.
