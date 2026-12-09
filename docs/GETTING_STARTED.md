# Install Sticky Notes and connect Claude Desktop

Use this guide to build the app and connect a local Claude Desktop **Code** session. For Codex, complete steps 1–2 here and continue with [Codex setup](SETUP.md). An agent can help using the [installation prompts](AGENT_INSTALL.md).

## 1. Check the requirements and clone

**Where: Terminal.** The app requires macOS 13+, Git, and Swift tools 5.9+ from Xcode or Apple Command Line Tools. Packaging requires Python 3.9+. Claude needs a signed-in account, a compatible Code/Mods plugin runtime, and quota for model turns. The bridge itself makes no model calls and needs no separate API key.

```sh
git --version
swift --version
python3 --version
```

If Apple development tools are missing, run `xcode-select --install` and finish the installer. Clone into a stable local directory:

```sh
git clone https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents.git
cd Sticky-Notes-for-Code-Agents
```

Run setup commands from this checkout root. Keep these three paths distinct:

| Path | Purpose |
| --- | --- |
| Source checkout | Build the app and run setup scripts. |
| Working repository | The project opened in Codex or Claude. |
| Notebook data directory | Saves notes; its `bridge` subfolder connects the adapters. |

They may be under the same checkout, but serve different purposes. See [resources](RESOURCES.md) for account and dependency requirements.

## 2. Build and open the native app

**Where: Terminal, then Sticky Notes.**

```sh
bash development/macos/build.sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

For everyday use, run only the `open` command from the checkout root. Keep one app process per data directory. The development app is unsigned and not notarized.

If the yellow window is hidden, use the menu-bar note icon → **Show note**, or activate Sticky Notes and press **Command + 1**. Closing the window hides it. The pin keeps it above ordinary windows; the gear opens Settings, including English/Chinese language selection.

**Checkpoint:** Add and Copy work. A local group is unbound. Building the app installs neither Claude plugins nor Codex hooks. Leave it running while connecting a session.

## 3. Package and install the Claude plugin

**Where: Terminal, then Claude Desktop → Plugins.**

```sh
python3 scripts/package_claude_plugin.py
open -R "$PWD/development/.runs/sticky-notes-bridge.zip"
```

In Claude Desktop:

1. Open **Plugins → Your plugins → Add → Upload plugin**.
2. Choose `sticky-notes-bridge.zip` from the printed path and complete the upload.
3. Confirm **Sticky Notes Bridge** is marked **Added**. Use the package built from this checkout; do not install duplicate copies.

The ZIP contains four plugin source files, without notes, history, credentials or API keys. Uploading sends those source files to your Claude workspace. Packaging alone does not install the plugin.

Neither Codex hooks nor MCP is required for Claude. The verified surface is local Claude Desktop **Code**. Ordinary web Chat is not this integration; terminal and VS Code composers have not been verified. If the host lacks compatible plugin support, use Copy and paste.

## 4. Choose a working folder

For ordinary use, choose the local project you want Claude to work on. The [short article demo](../demo/README.md#short-article-demo) needs no task files and can use the checkout itself.

<a id="4-create-a-fresh-demo-task-folder"></a>
For the optional Python coding demo, prepare a disposable workspace:

```sh
python3 demo/prepare.py
```

Use the entire printed **Fresh coding workspace** path, including its final `repository` directory. The script copies the supplied starter without changing your notes or previous runs. Follow the [coding walkthrough](../demo/CLAUDE_RECORDING.md) for its baseline and acceptance tests.

## 5. Open a new Claude Code session

**Where: Claude Desktop → Code.**

1. Create a new local session and select the working folder from step 4. In the macOS folder picker, **Command + Shift + G** accepts an absolute path.
2. Review the workspace access prompt and confirm the folder. For the supplied demo, use that local copy so your independent tests run against the same files.
3. Use a fresh session after installing the plugin so it can load it.
4. If plugin commands are not available until the session starts, send:

```text
Reply READY only. Do not use tools or read or edit files.
```

Wait for READY. This optional startup message uses model quota; it is not a demo baseline and contains no note requirements.

## 6. Connect this session and select its note group

From the checkout root in **Terminal**, print the connection command:

```sh
python3 -c 'from pathlib import Path; print("/sticky-connect " + str(Path("development/.data/native-ui-prototype/bridge").resolve()))'
```

Paste the **printed line into the intended Claude Code session**, not Terminal:

```text
/sticky-connect /absolute/path/to/Sticky-Notes-for-Code-Agents/development/.data/native-ui-prototype/bridge
```

Use your real absolute path. Preserve spaces without adding literal quotation marks. If the app uses a custom `--data-directory`, use that directory's `bridge` child.

The path is a local communication directory, not a website or a chat-specific link. The plugin reads the executing session's ID and registers it. The native app creates or reuses its bound group. Each new Code session can use the same bridge path and gets its own binding. Connect alone does not enable automatic delivery or select the native group.

1. Run `/sticky-status` in that session. It reports `Sticky Notes attached to <full session ID> at <bridge path>` and the automatic mode.
2. In Sticky Notes, choose the group labeled with the matching folder and short ID.
3. Open **… → Delivery & history → Next submission → Bound session** and compare the full ID. Settings → Integration → Status shows the same value.
4. Add notes to this group. Turn on the top **Enable Sticky Notes** switch. If the bottom menu offers **Enable this conversation**, click it. **Pause this conversation** means the group is already enabled.
5. Wait for the notes to save before sending a task.

The Bound session identifies the selected group's connection; it does not detect the chat currently visible in Claude. Sidebar switching does not switch the native group.

## 7. Choose automatic delivery or manual Insert

**Automatic:** in the connected Claude session, run:

```text
/sticky-auto on
```

Send an ordinary task without Insert. The plugin reads the latest saved notes on each eligible user submission and adds context without changing the visible task. Edits take effect on the next submission. Check `/sticky-status` and the actual response separately. See [automatic delivery details](CLAUDE_AUTOMATIC.md).

**Manual:** run `/sticky-auto off`, type a task, click **Insert** in Sticky Notes, inspect the appended block in Claude's draft, then click Send yourself. Repeat Insert for each message that should carry the current notes. A changed note does not rewrite an existing draft block: remove the old complete block and Insert again. [Illustrated Insert demo](../demo/CLAUDE_RECORDING.md).

The native **Codex delivery mode** picker does not control Claude. Both Claude modes require the global and group switches. Connect/reconnect starts with automatic mode off; run `/sticky-auto on` again if needed.

## 8. Pause or disconnect

- The native global/group switches pause future additions while preserving notes and the automatic opt-in.
- `/sticky-auto off` returns to manual Insert.
- `/sticky-disconnect` ends this session's connection and allows its group to be deleted.
- After a session/project identity change, connect the intended session again and select its group.

Pausing or disconnecting does not erase note text already in the conversation. Use a fresh chat for a clean OFF baseline.

## If setup stops here

| Symptom | Next step |
| --- | --- |
| Swift is missing | Finish Xcode Command Line Tools installation. |
| Plugin ZIP cannot be found | Package from the checkout root and use its printed path. |
| `/sticky-connect` is unknown | Check Added state, local Code mode and a fresh session; use the optional READY message if needed. |
| Connected but no group appears | Keep the app open and confirm its data directory matches the bridge path. |
| Wrong group is shown | Select it manually and compare the full session ID. |
| Automatic is disabled in native Settings | That picker is for Codex. Claude uses `/sticky-auto on`. |
| Automatic ON but no notes arrive | Check both native switches, saved notes, exact binding and `/sticky-status`. |
| Insert is unavailable | Check a live connection, nonempty notes, enabled switches and an available composer. |

Continue with the [short demo](../demo/README.md) or the [Python Insert walkthrough](../demo/CLAUDE_RECORDING.md).
