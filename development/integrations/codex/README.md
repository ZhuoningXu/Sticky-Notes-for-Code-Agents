# Codex hooks

[Install the hooks](../../../docs/SETUP.md#4-install-the-scoped-hooks) for the project where you use Codex. The [connection helper](../../../docs/SETUP.md#5-connect-a-codex-chat) reads `CODEX_THREAD_ID` in the chat and registers that ID with the app.

## How a message gets its notes

Codex sends one JSON object to `hook.py` on standard input. The hook checks the working directory (`cwd`) and looks up the note group by `session_id`. You can keep a different group open in the editor.

- `SessionStart` registers the chat. The app looks up its title with `thread/read(includeTurns:false)`.
- `UserPromptSubmit` reads the enabled notes in Automatic mode and saves a copy for that `turn_id`. If the hook runs twice for the same turn, it reuses that copy.
- `SessionStart` with `source: "compact"` restores the saved copy while the group is still enabled. Edits take effect on the next message. `PostCompact` records the event.
- `SessionEnd` marks the chat as detached.

Codex receives the notes as developer context. A typical response looks like this.

```json
{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"<formatted notes>"}}
```

The full text, including the wrapper, must fit in 2,000 UTF-8 bytes. If the notes are too long or two groups claim the same chat, the hook blocks delivery and reports the problem. A paused or empty group lets the message through without notes.

## Local files

The default notebook is `development/.data/native-ui-prototype/notebook.json`. Next to it, `bridge/sessions/` holds chat registrations. A session's filename comes from the SHA-256 hash of `"Codex\n" + session_id`.

`bridge/codex-hook/` stores the saved copies and delivery history. The copies contain note text. The history records IDs, note versions, timestamps, sizes, and outcomes. `context_prepared` marks a submission and `context_restored` marks a restore. **Follow latest Codex message** uses the most recent submission to select a group in the editor.

## Local testing

From the project root, print a configuration for a test notebook and run the adapter tests.

```sh
python3 development/integrations/codex/configure.py \
  --notebook /absolute/test-data/notebook.json \
  --runtime /absolute/test-data/hook-runtime \
  --project-root /absolute/path/to/the/project \
  --format toml
python3 -m unittest discover -s development/integrations/codex/tests -v
```

The generator sets `STICKY_NOTES_NOTEBOOK`, `STICKY_NOTES_RUNTIME_DIR`, and `STICKY_NOTES_PROJECT_ROOT` for the hook. Use `--format json` for a `hooks.json` file. For a live run, follow the [Codex test guide](../../../docs/SETUP.md#3-verify-in-isolated-codex-test-chats).

[Codex hook events](https://learn.chatgpt.com/docs/hooks) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-advanced)
