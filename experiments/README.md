# Engineering evaluation

The local evaluator runs the Codex hook against temporary notebooks. It checks which notes the hook returns, which chat receives them, and how the hook handles empty, disabled or invalid groups.

For the Python coding task, see the [protocol](CODING_PILOT.md), [six-run comparison](../results/delivery-pilot/README.md) and [native editor example](../results/native-coding/README.md).

## Run locally

Requirements: macOS or Linux, Python 3.9+, and this checkout. Standard library only;
no API key, account, GPU, network request, or model quota is needed.

```sh
python3 experiments/evaluate.py --output development/.runs/evaluation
python3 -m unittest discover -s experiments/tests -v
```

The command exits nonzero if a hook outcome fails. It writes all synthetic outputs,
metrics, runtime versions, source hashes and analysis to `report.json` and `README.md`.
It creates disposable notebooks and explicitly scoped runtime directories, runs the
actual `development/integrations/codex/hook.py` subprocess, then removes its fixtures.
It never opens your native notebook or installs/changes any host configuration.

The [shared result](../results/engineering/README.md) was produced with:

```sh
python3 experiments/evaluate.py --output results/engineering
```

To regenerate the analysis from recorded observations, without rerunning hooks:

```sh
python3 experiments/evaluate.py --summarize results/engineering/report.json \
  --output development/.runs/reanalysis
```

Timings will vary between machines and runs. Compare source hashes, Python version
and scenario configuration before treating two reports as comparable.

## Inputs and protocol

[cases.json](cases.json) contains the exact synthetic instructions, submission prompt,
mutations, expected guard statuses, five repeats, and a 10-second subprocess timeout.
There are eight ordinary delivery scenarios and eleven guard/error scenarios.
Every repetition starts with a new notebook/runtime. Within a repetition, the same
session identities receive successive turns, so updates and deletions follow earlier
snapshots. UI selection deliberately disagrees with the submitting session.

The [fixtures](../data/README.md) include Unicode and multiline notes.

## Baselines

| Method | Input |
| --- | --- |
| No reattachment | Empty attachment on this turn. |
| Ideal manual refresh | The evaluator constructs the correct block in the native Copy format. This is the reference for exact matches. |
| Automatic hook | The evaluator sends a `UserPromptSubmit` event to the hook and reads the returned text and status. |

Seven scenarios contain active notes. One has an empty group. The remaining eleven check whether the hook skips or blocks the request as expected.

## Metrics

- **Exact match** compares group ID, order, whitespace, and text in 35 submissions with active notes. The hook output must include the snapshot version.
- **Expected outcome** checks the payload, action, status, exit code, stderr and notebook integrity on all 95 runs.
- **Process time** covers startup, file access and exit. The summary reports the median, nearest-rank p95 and range.
- **Estimated operations** count one Copy and one Paste per nonempty submission. The [Claude draft comparison](../results/claude-demo/README.md) also counts focusing the composer.

## Failure cases and interpretation

| Input or condition | Required behavior | User-facing recovery |
| --- | --- | --- |
| Notes exceed 2,000 UTF-8 bytes | Block; no silent partial context | Shorten notes using the live byte count. |
| Broken notebook JSON | Block without changing the notebook | Preserve the file; recover from a valid backup. |
| Duplicate session binding | Block ambiguous delivery | Resolve the duplicate group binding. |
| Missing turn identity | Block instead of guessing a snapshot | Check host compatibility and integration configuration. |
| Paused group/global switch or Manual mode | Skip automatic context | Enable the intended gates when ready. |
| Unbound session or missing notebook | Skip; record a diagnostic status | Open/save the app and connect the exact chat. |
| Outside repository or a subagent event | Ignore | Use the configured parent chat/repository. |

## Live Codex smoke evidence

The existing [live runner](../development/spikes/README.md) sends four small prompts
through a real Codex app-server: initial notes, changed notes, pause in a fresh thread,
and an explicit MCP list/read. It uses your logged-in account and consumes quota.
Inspect its exact hook definitions before running; it disables other discovered hooks
only for the test process and verifies that isolation before any model turn.

After a successful run, export only the allowlisted fixture evidence:

```sh
python3 experiments/export_live_smoke.py \
  --input development/.runs/codex-smoke/report.json \
  --output development/.runs/live-summary.json
```

The exporter refuses unexpected prompts, arbitrary model answers, unverified isolation
and unrelated MCP calls. It omits raw events, paths, session IDs and tool arguments.
The [Codex results](../results/live-smoke/README.md) list the client, model, prompts and responses.
