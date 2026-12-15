# Connect Codex on macOS

This guide sets up automatic delivery for one project and its subdirectories. You can also [ask an agent to install it](AGENT_INSTALL.md#codex). For Claude Code, use the [plugin guide](GETTING_STARTED.md).

## 1. Build and open the local app

[Clone the project](GETTING_STARTED.md#1-check-the-requirements-and-clone), then run the following commands from the Sticky Notes checkout. If the app is already open, continue with step 2.

```sh
bash development/macos/build.sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

## 2. Prepare Python and Codex

Use a signed-in Codex installation with app-server and hook support. Set the executable path for this terminal. If `command -v codex` prints nothing, substitute the full path to the installed binary. The installer uses `/usr/bin/python3` for the hook and Python 3.12 for the MCP test environment.

```sh
export STICKY_NOTES_CODEX="$(command -v codex)"
"$STICKY_NOTES_CODEX" --version
"$STICKY_NOTES_CODEX" login status
/usr/bin/python3 --version
python3.12 -m venv development/integrations/codex-mcp/.venv
development/integrations/codex-mcp/.venv/bin/python -m pip install -r development/integrations/codex-mcp/requirements.txt
```

## 3. Verify in isolated Codex test chats

First, print the commands and paths for the four test hooks. This step runs locally.

```sh
python3 development/spikes/codex_smoke.py --mode inspect --directory "$PWD/development/.runs/codex-smoke"
```

Check the Python, project, and notebook paths in `development/.runs/codex-smoke/hooks-reviewed.json`. The next command sends four test prompts using your Codex quota. It runs with temporary notes and checks initial delivery, an edit, pause, and an MCP read.

```sh
python3 development/spikes/codex_smoke.py --mode smoke \
  --directory "$PWD/development/.runs/codex-smoke" \
  --reviewed-hooks "$PWD/development/.runs/codex-smoke/hooks-reviewed.json"
```

A successful run writes `report.json` with `passed: true`. If another plugin changed the hook list between commands, repeat the inspection first. [Example results](../results/live-smoke/README.md)

## 4. Install the scoped hooks

The commands below use this checkout as the project. To connect a different repository, replace `"$PWD"` after `--project-root` in both commands with its absolute path. **Settings → Connection** can also generate these commands for your chosen folder and notebook.

Preview the changes first.

```sh
python3 development/integrations/codex/install.py --project-root "$PWD" \
  --smoke-report "$PWD/development/.runs/codex-smoke/report.json"
```

If the paths look right, apply them.

```sh
python3 development/integrations/codex/install.py --project-root "$PWD" \
  --smoke-report "$PWD/development/.runs/codex-smoke/report.json" --apply
```

The installer backs up the configuration in `development/.runs/codex-install/` and adds four handlers. The app reads the installation receipt to enable **Automatic**. For a different notebook, add `--notebook /absolute/data/notebook.json` to both commands and start the app with `--data-directory /absolute/data`. To move the integration to a different project, include `--replace-existing` in both commands.

## 5. Connect a Codex chat

Open a chat in the configured project. In Sticky Notes, use **Settings → Connection → Copy chat connection command**. Ask Codex to run it as a tool in that chat. For the default setup, the command is

```sh
python3 development/integrations/codex/connect_current.py
```

The helper reads `CODEX_THREAD_ID` from Codex. A regular Terminal window lacks this value. The helper prints the chat ID so you can [match it to the group in Sticky Notes](../README.md#verify-the-bound-session).

1. Select that group, then choose **Settings → Integration → Codex delivery mode → Automatic (Codex hooks)**.
2. Enable the top switch and the conversation. Save the note `End each reply with PINNED-DEMO-7426.`
3. Send `What is a unit test?` in the connected chat and check the last line. Under **Delivery & history**, `context_prepared` shows the notes the hook prepared for that turn.

Codex adds the notes as context when you send a message. The visible draft stays unchanged. **Follow latest Codex message** switches the note window after a submission. To edit before sending, select the group yourself.

### If the helper reports an out-of-scope directory

Compare the chat's working directory with **Settings → Connection**. Open a chat in the installed project or one of its subdirectories. For a different project or worktree, repeat step 4 with its path. If Automatic is unavailable, use **Check local setup** and verify the receipt from step 4.

## 6. Optional: register read-only MCP

Other clients can request saved notes through MCP. To add this option in Codex, check `mcp list` and use `mcp add` if `sticky_notes` is missing.

```sh
"$STICKY_NOTES_CODEX" mcp list
"$STICKY_NOTES_CODEX" mcp add sticky_notes -- \
  "$PWD/development/integrations/codex-mcp/.venv/bin/python" \
  "$PWD/development/integrations/codex-mcp/mcp_server.py" \
  --data-directory "$PWD/development/.data/native-ui-prototype"
```

Call `list_note_groups`, then `read_pinned_notes` with the group's UUID. The [MCP server](../development/integrations/codex-mcp/README.md) returns the current notes on request. The hooks handle automatic delivery independently.

## Disable or remove

Switch Codex delivery to **Manual** to pause it. The hook can still run while the window is closed.

To uninstall, back up your notes and quit Sticky Notes. Remove the four handlers pointing to this checkout's `development/integrations/codex/hook.py` in `~/.codex/hooks.json` (or the hooks file under `CODEX_HOME`), along with their trust entries. Leave other plugins' entries in place. Delete the receipt at `bridge/codex-hook/installation.json` in the app's data directory.

If you registered MCP, run `"$STICKY_NOTES_CODEX" mcp remove sticky_notes`. The optional UI probe has its own entry, `sticky_notes_ui_probe`.
