# Comparing two ways to send notes to Codex

The [parser task](../demo/sample-project/TASK.md) asks Codex to extend `parse_duration(text)` to support hours, uppercase units, and whitespace. We ran it six times with the same three requirements.

- **In message** — The script placed the saved notes above the task and set the hook to Manual.
- **Automatic** — The script sent the task alone. The hook read the notes for that chat.

Both methods used the same test notebook. The [macOS example](../results/native-coding/README.md) repeats the comparison with notes entered in the app.

## Protocol

Each run starts with a fresh chat and a copy of the starter project. The order is in message, automatic, automatic, in message, in message, automatic. All six runs use the first chat's model with low reasoning effort.

The test process enables the four project hooks. Codex can edit files in its workspace and run shell commands with network access disabled. After each run, the script compares the context Codex received with the saved notes, checks the function signature and imports, and runs the seven tests. It also records which files changed.

[Run times and test results](../results/delivery-pilot/README.md) · [Generated solutions](../results/delivery-pilot/outputs/)

## Run with a logged-in Codex installation

These commands use the account's model quota. Set `STICKY_NOTES_CODEX` if the
executable is not in one of the documented locations. Choose a new directory for each run.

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

The export includes the six completed turns. You can inspect errors in the local `raw-report.json` file.

## Try the macOS editor

To try the task with your own notes, install the app and hooks, then run the command below. It starts six chats with a READY message and prints a local URL for the form.

```sh
python3 experiments/live_coding.py \
  --directory development/.runs/my-native-rehearsal
```

Enter the three requirements in the automatic groups. Leave the manual groups empty. To send notes in the message, use **Copy** in the app and paste the text into the form. The form checks the text before sending. Stop the server with **Ctrl+C**.

The timer runs from submission to the end of the model turn.
