# Codex automatic context hook prototype

This local Python adapter reads the native prototype's `notebook.json` without modifying it. It matches **`host == "Codex"` and the exact `hostSessionID`** from Codex's hook `session_id`. It never selects the native app's current group as a fallback.

## Input and output

Codex sends one JSON object on stdin. Shared fields include `session_id`, `cwd`, `hook_event_name`, and optional `transcript_path`. `UserPromptSubmit` also supplies `turn_id` and `prompt`; this adapter does not record or interpret `prompt`, and never opens the transcript.

- `SessionStart` registers the real session with the native bridge. Only `source:"compact"` restores context. The other sources (`startup`, `resume`, `clear`, `fork`) do not load notes early.
- `UserPromptSubmit` reads the exact bound group when global delivery, that group, and **automatic mode** are enabled. It prepares one immutable snapshot for the turn.
- `SessionStart(source:"compact")` restores the active snapshot, including during an automatic compaction inside a turn. Pending note edits/deletions take effect at the next user turn. Global/group disabling or returning to manual mode stops restoration.
- `PostCompact` records the event only: it does not accept `additionalContext`.
- `SessionEnd` publishes `attached:false`. Changing the visible UI conversation does not reliably trigger it.

Supported injections return:

```json
{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"the complete frozen note block"}}
```

Codex treats this as additional **developer context**. The wrapper, markers, and notes together must fit **2,000 UTF-8 bytes**. Configuration uses `additionalContextLimit:0` with this strict adapter cap, so a supported handler does not spill the note block to a file preview. The automatic cap is intentionally smaller than the manual draft Insert limit. Oversize, corrupt, or ambiguous bound state blocks the affected prompt/compact continuation rather than silently sending partial notes.

Empty notes, disabled delivery, manual mode, missing notebook, unbound session, and missing active snapshots return an explicit no-injection status. A new empty/disabled turn clears the active pointer to prevent an earlier turn's notes from returning.

## Paths and reviewable configuration

Defaults:

- Notebook: `development/.data/native-ui-prototype/notebook.json`, resolved from this adapter's location.
- Native session discovery: `<notebook directory>/bridge/sessions/{sessionKey}.json`.
- Snapshots, active pointers, status, locks, audit: `<notebook directory>/bridge/codex-hook/`.
- `sessionKey` is lowercase SHA-256 of `"Codex\n" + session_id`.

The registration uses `attached:true`, `canInsertDraft:false`, Unix-second timestamps, and a folder/session-ID fallback title. It is refreshed only at hook events, **not a continuous heartbeat and not UI focus detection**. The native app retains idle Codex registrations for group discovery and reads real titles using `read_titles.py` through public app-server `thread/read(includeTurns:false)`. The live draft-adapter freshness limit is 10 seconds. Hook registrations never advertise composer insertion. The separate [MCP App probe](../codex-ui-probe/README.md) checks the host's draft capability; its native-app integration remains unverified.

The native **Follow latest Codex message** option reads the existing metadata-only
audit tail and selects the exact bound group for the latest `UserPromptSubmit`.
Compaction, other-project records, and duplicate/older events do not change the
selection. This does not detect clicking a different chat in Codex's sidebar.
The app remains the notebook's only writer; the title helper does not modify hooks,
config, chats, instructions, or the selected group and does not invoke a model.

To explicitly register the chat running a Codex tool before its next real hook event, run `python3 development/integrations/codex/connect_current.py` from the project root. It reads that tool's `CODEX_THREAD_ID` and lets the native app create a separate group. It does not invoke a hook, write `notebook.json`, send a prompt, or infer the most recently active conversation. See [verified integration scope](../../../docs/ENGINEERING_CHECKS.md).

Override paths for isolated tests with absolute `STICKY_NOTES_NOTEBOOK` and `STICKY_NOTES_RUNTIME_DIR`. Optional `STICKY_NOTES_PROJECT_ROOT` restricts the adapter to that canonical absolute project root and its subdirectories. Outside that scope it returns `{}` without reading notes or writing registration, audit, status, or snapshots. Use this restriction if adding a handler to a shared/global hook layer. Do not use the user's notebook as a test fixture. Example, from the project root:

```sh
python3 development/integrations/codex/configure.py \
  --notebook /absolute/test-data/notebook.json \
  --runtime /absolute/test-data/hook-runtime \
  --project-root /absolute/path/to/the/project \
  --format toml
```

The generator prints an inline `[hooks]` TOML fragment; `--format json` prints a `hooks.json` object. It performs no installation and changes no host settings. Review the absolute script, Python, and notebook paths before using the generated configuration in a dedicated test session. Its shell command is quoted with Python's `shlex`, including paths with spaces.

Codex discovers `hooks.json` or inline hooks next to active config layers. User/project/plugin hooks require review and trust of their exact current hash through `/hooks`. Merely copying configuration is not proof that the hook ran. Avoid configuring this adapter twice, because hook layers merge.

For an end-to-end smoke run, first let `SessionStart` register the test session. The native app can then import a separate Codex note group. Add a short test note, choose automatic mode, and send a second prompt in that same session. Alternatively prepare an isolated fixture with a known, real session ID before resuming it. A fresh random session cannot consume a fixture bound to an invented ID.

## Evidence and privacy

`events.jsonl` and `status/{sessionKey}.json` contain allowlisted session/event/turn IDs, outcome, note version/hash, byte count, native group ID, and timestamps. They contain neither user prompt text nor note text. The immutable snapshot files necessarily contain the pinned notes for restoration and are written with user-only permissions. Session locks serialize this adapter's invocations; snapshot and pointer writes are atomic.

`context_prepared` / `context_restored` means the adapter produced the supported output. It does not prove the host delivered every final request or that a model obeyed the notes. No real Codex model run is performed by the local unit tests below; record host smoke evidence separately.

```sh
python3 -m unittest discover -s development/integrations/codex/tests -v
```

Official references: [Codex hooks](https://learn.chatgpt.com/docs/hooks) for event schemas, developer context, compact restoration, output limits, and trust; [advanced configuration](https://learn.chatgpt.com/docs/config-file/config-advanced) for config layering. The prototype uses command hooks and does not require an API key or new model calls of its own.

## Reviewed installation

`install.py --project-root /absolute/project` defaults to a **dry run**: it prints the exact four scoped hooks, original/result file hashes, and proposed backup paths without writing anything. Add `--apply` only after reviewing that plan. Existing hooks, including memory-bar hooks, are retained; identical Sticky Notes handlers are reused, while conflicting definitions cause the installer to stop. It backs up the old hooks/config before writing and checks the original hooks hash immediately before atomic replacement under an installer lock.

The installer uses the local smoke client's app-server transport without creating a model turn. `hooks/list` supplies the actual `key` and `currentHash`; only the four exact user-source commands from this hooks file are trusted through `config/batchWrite`, with the user config's `expectedVersion`. It does not bypass trust or replace unrelated trust entries. If trust verification fails, review the backup and status before retrying; the newly appended handlers may remain installed but untrusted.

An installation receipt is written only when `--smoke-report /absolute/report.json` verifies `passed:true`, all four expected checks, and `codeSha256` entries for the current `hook.py` and `configure.py`, plus the report's `smokeVerifiedAt`. It records the evidence and trusted hashes rather than inventing an acceptance result. This command installs hooks only; MCP configuration is a separate step.
