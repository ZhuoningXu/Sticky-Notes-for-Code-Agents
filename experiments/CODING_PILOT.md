# Real coding delivery pilot

This small experiment compares two ways to deliver the same three requirements:

1. **Explicit user message:** the evaluation client places the complete note block
   before the task. This represents the input produced by correct copy/paste.
2. **Automatic hook:** the task contains no note text. The real hook reads a bound
   notebook group and supplies its snapshot through Codex's hook interface.

For a run using notes entered in the macOS editor, see the [native coding example](../results/native-coding/README.md).

## Protocol

- One small Python task: extend `parse_duration(text)` to hours, uppercase units
  and whitespace while preserving the original behavior.
- Three runs per condition; six fresh workspaces and six fresh model sessions.
- Order: explicit, automatic, automatic, explicit, explicit, automatic.
- Same configured model, frozen to the first resolved model, with low effort.
- Identical starter files, task prompt and requirement text across conditions.
- Only the four reviewed fixture hooks enabled in this temporary app-server.
  Persistent host configuration and the running native notebook are unchanged.
- Workspace-write sandbox, networking off for model shell tools, no approval
  requests accepted. The model is asked to use only file/shell tools in its task
  directory and to leave tests unchanged.

The independent collector checks for changes to the test files, runs seven existing/acceptance
tests, inspects the public signature, records imports and changed files, and checks
the hook status and exact snapshot against the submitted prompt. See the [six generated solutions](../results/delivery-pilot/outputs/).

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

Enter the three requirements in each automatic group using the macOS app. Leave manual groups empty. For a manual run, click Copy in the app, then paste the text into the form. The form checks the pasted block before submitting. Stop the server with Ctrl-C. Keep notebook backups local.

## Interpretation

Both methods supply the same requirements. Compare the text sent to the host and the seven test outcomes for each run. The timer starts at submission and stops when the model turn finishes.
