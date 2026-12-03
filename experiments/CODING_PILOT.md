# Real coding delivery pilot

This small experiment compares two ways to deliver the same three requirements:

1. **Explicit user message:** the evaluation client places the complete note block
   before the task. This represents the input produced by correct copy/paste.
2. **Automatic hook:** the task contains no note text. The real hook reads a bound
   notebook group and supplies its snapshot through Codex's hook interface.

The baseline is assembled programmatically. It is not a measured human copying
session. Native UI coverage is recorded separately in the
[native coding rehearsal](../results/native-coding/README.md).

## Protocol

- One small Python task: extend `parse_duration(text)` to hours, uppercase units
  and whitespace while preserving the original behavior.
- Three runs per condition; six fresh workspaces and six fresh model sessions.
- Order: explicit, automatic, automatic, explicit, explicit, automatic.
- Same configured model, frozen to the first resolved model, with low effort.
- Identical starter hashes, task prompt and requirement text across conditions.
- No deliberately omitted manual instructions and no no-note control.
- Only the four reviewed fixture hooks enabled in this temporary app-server.
  Persistent host configuration and the running native notebook are unchanged.
- Workspace-write sandbox, networking off for model shell tools, no approval
  requests accepted. The model is asked to use only file/shell tools in its task
  directory and to leave tests unchanged.

The independent collector checks test-file hashes, runs seven existing/acceptance
tests, inspects the public signature, records imports and changed files, and checks
the hook status and exact snapshot against the submitted prompt. The published
outputs can also be inspected directly. These checks cover the small fixture's
requirements; they do not prove correctness on arbitrary inputs.

## Run with a logged-in Codex installation

These commands use the account's model quota. Set `STICKY_NOTES_CODEX` if the
executable is not in one of the documented locations. Use a new run directory;
completed or partial results are never silently overwritten.

```sh
python3 experiments/compare_delivery.py \
  --directory development/.runs/my-delivery-pilot
```

Review the printed command, the saved `hooks-reviewed.json`, and
`development/integrations/codex/hook.py`. Then run:

```sh
python3 experiments/compare_delivery.py \
  --directory development/.runs/my-delivery-pilot --run

python3 experiments/export_coding.py \
  --source development/.runs/my-delivery-pilot/raw-report.json \
  --output development/.runs/my-delivery-summary --kind fixture-pilot
```

The exporter requires six completed turns and removes host paths, session IDs,
raw model responses and raw tool events. Inspect failures in the local report;
do not discard a failed turn and count a retry as the original observation.

## Optional native-note rehearsal client

After installing the app and hooks, this starts six neutral READY turns, registers
test groups, and prints a private loopback URL for a local evaluation form:

```sh
python3 experiments/live_coding.py \
  --directory development/.runs/my-native-rehearsal
```

This is a developer evaluation client, not a shipped agent integration. Enter the
three printed requirements into each intended automatic group using the native
app. Keep manual groups empty. For an ordinary manual rehearsal, click Copy in
the app and paste into the form. Some automation browsers have a separate
clipboard; a Copy success message alone does not prove that the paste worked.
The form validates the text before sending a real task. Stop the server with
Ctrl-C after collecting results. Raw notebook backups must stay local.

## Interpretation

A pass shows that both input routes can support this coding task and that the
automatic route supplies the saved requirements without including them in the
user message. It does not establish that the notes caused the coding success:
there is no no-note control, and some requirements overlap the task/tests or
ordinary coding behavior. It also does not show improved long-context memory.

Report raw model-turn durations as descriptive observations only. Model sampling,
server load and tool execution vary, and three repetitions of one task are not
three independent tasks. No human participants, completion-time study, or real
context-compaction experiment is included. Subscription cost is not measured.
