# Install Sticky Notes and connect Claude Desktop

Prefer agent-assisted setup? Use the
[Claude installation prompt or optional skill](AGENT_INSTALL.md#copy-a-prompt-claude-desktop-code-insert).

This guide takes you from a fresh clone to a connected, empty note group. Then
follow the [illustrated coding demo](../demo/CLAUDE_RECORDING.md) to add requirements,
run the supplied task, and show edits, pause and recovery.

The screenshots show a real December 3, 2026 run with **Sticky Notes Bridge 0.2.0**.
Your folder names, session IDs and model label will differ. The recorded host was
Claude Desktop 18.19841.1; its installed Claude Code validator was 2.1.273. This is a
source prototype tested on the development Mac, not a verified fresh-machine installer.

**New in Bridge 0.3.0:** an opt-in [Claude Automatic path](CLAUDE_AUTOMATIC.md) adds notes at Send without Insert. It passed a [real Desktop demo](../results/claude-automatic/README.md), including editing a note before the next message. The screenshots below document the earlier Insert route.

## Choose a workflow

| Workflow | What you install | How notes reach the agent |
| --- | --- | --- |
| Local editor and manual Copy | Native macOS app only; steps 1–2 below | Copy, paste into your chosen chat, then Send. |
| Claude Desktop demo | Native app and Sticky Notes Bridge; all steps below | Connect the session, click Insert, review the draft, then Send. |
| Claude Automatic (new) | Native app + Bridge 0.3.0; [automatic guide](CLAUDE_AUTOMATIC.md) | Connect, then `/sticky-auto on`; submit without Insert. Initial and updated notes verified in Desktop. |
| Codex automatic delivery | Native app, compatible Codex and scoped hooks; [Codex setup](SETUP.md) | Saved notes are supplied when you submit in a bound chat. |
| Read-only MCP access | Python MCP environment and a client; [MCP setup](SETUP.md#6-optional-register-read-only-mcp) | The client calls list/read tools. MCP does not force a read every turn. |

**You do not need Codex hooks or MCP for either Claude delivery mode.**
The Claude plugin uses Mods for draft insertion or opt-in submission context. It is distinct from this project's MCP
server. Use Claude Desktop's **Code** view for the steps below; terminal and VS Code
composers have not been verified.

**In the default Claude Insert mode, for each message that should include the current notes:** save the
notes → click **Insert** → inspect the draft → click **Send**. Connect only binds
the session. It does not enable automatic delivery, and the app's Automatic mode
is for Codex hooks. Bridge 0.3.0 has a separate `/sticky-auto on` command; see the [automatic guide](CLAUDE_AUTOMATIC.md). [Compare the two workflows](../README.md#codex-and-claude-which-action-do-i-use).

## 1. Check the requirements and clone

**Where:** Terminal.

For the app, use macOS 13 or later, Git, and Swift tools 5.9 or later from Xcode or
Apple Command Line Tools. The demo preparation and packaging scripts need Python
3.9 or later. Claude coding turns need a signed-in account with Code access, a
compatible plugin runtime, and available usage quota. The bridge itself needs no
separate API key and makes no model calls.

Check the local tools:

```sh
git --version
swift --version
python3 --version
```

If Git or Swift tools are missing, install Apple's command line tools and wait
for the installer to finish before continuing:

```sh
xcode-select --install
```

Clone the repository into a location you intend to keep:

```sh
git clone https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents.git
cd Sticky-Notes-for-Code-Agents
```

Repository access may be required. If cloning says the repository cannot be found,
check that your GitHub account has access before continuing.

**Checkpoint:** this folder contains `README.md`, `development/`, `demo/`, and
`scripts/`. Run the following setup commands from this repository root unless a
step explicitly says to use the fresh task folder.

## 2. Build and open the native app

**Where:** Terminal, then the yellow Sticky Notes window.

```sh
bash development/macos/build.sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

The build prints a `Built app:` path. This creates an unsigned development app,
not an App Store or notarized release. It does not install agent integrations.

Keep one running app instance per data directory. If only Settings appears,
click the Sticky Notes menu-bar icon → **Show note**, or activate Sticky Notes and
press **Command + 1**. Closing the yellow window hides it; it does not quit the app.
Use the pin icon to keep the note above ordinary windows. The gear opens Settings;
English is the default language, with Chinese available in the language setting.

**Checkpoint:** the floating note window opens and **Add** works. A fresh local
group is unbound; its name alone does not connect it to an agent. Copy works
without an integration. Leave the app running for the next steps.

## 3. Package and install the Claude plugin

**Where:** Terminal for packaging; Claude Desktop for installation.

From the repository root:

```sh
python3 scripts/package_claude_plugin.py
```

The command prints JSON containing `path` and `version`. By default the ZIP is
`development/.runs/sticky-notes-bridge.zip`, and the current version is `0.3.0`.
To reveal that file in Finder:

```sh
open -R "$PWD/development/.runs/sticky-notes-bridge.zip"
```

In Claude Desktop:

1. Open **Plugins → Your plugins**.
2. Choose **Add → Upload plugin**.
3. Select the ZIP created above and complete the upload flow.
4. Open its details and confirm **Sticky Notes Bridge**, **v0.3.0**, and **Added**.

Uploading sends the four plugin source files to your Claude workspace. The archive
contains no notebook, conversation history, account credentials or API keys.
Packaging alone does not install it. If this exact version is already Added,
continue without uploading a duplicate.

<img src="images/demo/00-plugin-installed.png" alt="Claude plugin details show Sticky Notes Bridge v0.2.0 with Added status" width="900">

*The screenshot shows the earlier v0.2.0 installed state; verify v0.3.0 for the new automatic feature. If your client has no compatible plugin upload or Mods
support, use the [manual Copy route](../demo/CLAUDE_RECORDING.md#11-optional-compare-copy-and-insert)
or the [Codex route](SETUP.md); a regular Claude chat is not this integration.*

## 4. Create a fresh demo task folder

**Where:** Terminal at the repository root.

```sh
python3 demo/prepare.py
```

Find the line starting **Fresh coding workspace:**. Copy its entire absolute path,
including the final `repository` directory. A typical result is:

```text
/your/checkout/Sticky-Notes-for-Code-Agents/development/.runs/coding-demo-<unique>/repository
```

The script makes a new copy every time and prints a ready-to-run baseline command.
It leaves the tracked starter files, your notebook and previous runs untouched.
Use that printed command to run the three existing tests before asking the agent
to edit anything. They should pass. The combined seven-test suite is expected to
report three errors on the untouched starter, because hours and uppercase/space
support have not been implemented yet.

| File in the fresh folder | Purpose |
| --- | --- |
| `TASK.md` | The requested change, examples and test command. |
| `duration.py` | Starter implementation; this is the file the agent should edit. |
| `test_existing.py` | Three tests for behavior that must keep working. |
| `acceptance.py` | Four tests for the requested behavior; preserve this file. |

The task extends `parse_duration(text)` to accept hours, uppercase units and
spaces. For example, `1h` should return `3600` and `1H 2M 3S` should return `3723`.
Use the copy produced by the script, not `demo/sample-project` itself and not a
previously solved result in `results/`.

## 5. Open that task in a new Claude Code session

**Where:** Claude Desktop → **Code**.

1. Choose **New → Choose folder → Open folder**.
2. Select the exact **Fresh coding workspace** folder from step 4. In a macOS
   folder picker, **Command + Shift + G** lets you paste an absolute path.
3. Use that local folder directly for this demo. If a worktree option is offered,
   choose the local folder so the agent edits the same copy you will test.
4. Review any workspace access prompt. Check the working-directory path, because
   the UI may display a parent repository name instead of the full path.
5. Start the new session with this message:

```text
This is an isolated Sticky Notes integration demo. Reply READY only. Do not read or modify files and do not use tools yet.
```

Wait for **READY**. This is a model turn using the selected account and quota. It
establishes a session without solving the task. A new session is useful after
plugin installation because an already-open one may not load the new plugin.

## 6. Connect this session and select its note group

**Where:** Terminal to obtain the path, then this Claude session's input box.

First return to the Sticky Notes repository root. This prints the exact command
for the default data directory used in step 2:

```sh
python3 -c 'from pathlib import Path; print("/sticky-connect " + str(Path("development/.data/native-ui-prototype/bridge").resolve()))'
```

Copy the **printed line**, paste it into the Claude session from step 5, and run
it as a slash command. It will look like this, with your actual path:

```text
/sticky-connect /absolute/path/to/Sticky-Notes-for-Code-Agents/development/.data/native-ui-prototype/bridge
```

Do not type the placeholder literally. Spaces in the path are supported; do not
wrap the slash-command argument in quotation marks. Do not run `/sticky-connect`
in Terminal. If you launched the app with a different `--data-directory`, use that
directory's `bridge` subfolder instead.

**What Connect does:** the plugin gets the current Claude session ID and registers
it with the local app. The app creates or reuses a group bound to that exact session.
The bridge directory carries local connection state, Insert requests and receipts.
Connect does not insert notes, send a task, install MCP, or choose another chat.

The argument is a local communication directory, not a website or a per-chat
link. New local Code sessions using the same Sticky Notes data directory can use
the same command: the plugin reads each session's own ID, so each gets a separate
group. Running it again in the same session reuses that session's group. The
plugin must be loaded in that Code session and able to access the directory; this
is not an integration for ordinary Claude web chats.

After connecting, manual mode uses Insert for each message that should carry the current list. For automatic delivery in v0.3.0, follow [the opt-in steps](CLAUDE_AUTOMATIC.md).
If you edit a note after inserting it into an unsent draft, remove the old marked
block and Insert again; the draft does not update itself.

| Path | Used for |
| --- | --- |
| Sticky Notes repository root | Building the app and running setup scripts. |
| Fresh coding workspace | Claude's working directory and the test commands. |
| `development/.data/native-ui-prototype/bridge` | Connecting the plugin to the notebook used by the app. |

After the command:

1. Look below Claude's input box for **Sticky Notes connected: folder · short ID**.
2. In Sticky Notes, open the group menu at the top and choose the matching
   **folder · short ID · Claude Code** group.
3. Keep the top delivery switch on. If the bottom menu offers **Enable this
   conversation**, click it. The group should be empty on a fresh session.

<img src="images/demo/01-connected-note.png" alt="An empty Sticky Notes group labeled repository, a short session ID, and Claude Code" width="420">

*The capture uses `5b316b77`. Your ID will be different; match your two apps instead
of copying the image's ID. Copy and Insert are disabled while the group is empty.
The circular-arrow following control is Codex-specific; leave it off for this route.*

You can run `/sticky-status` in this session to inspect the connection and
`/sticky-disconnect` to end it. Reconnect after a session identity change. Merely
clicking another chat in Claude's sidebar does not switch the native note group.
For another chat, connect that chat and manually select its imported group.

### Check the full session ID

Run this in the connected Claude Code session:

```text
/sticky-status
```

The connected status contains:

```text
Sticky Notes attached to <full session ID> at <bridge path>.
```

In Sticky Notes, select the candidate group, open **Details → Next submission →
Bound session**, and compare the full ID. You can also find it under **Settings →
Integration → Status → Bound session**. Both views allow selecting and copying
the text. The folder and short ID in Claude's connection label are enough for a
quick match; use the full ID when labels are unclear.

Connection creates or reuses the group but does not force the note window to
select it. **Bound session is the identity attached to the selected note group,
not a detector of the chat currently visible in Claude.**

**Ready for the demo:** Claude shows the fresh task session, the plugin says
connected, and the yellow note window shows that session's empty group. Continue
with [step 2 of the illustrated demo](../demo/CLAUDE_RECORDING.md#2-add-four-separate-requirements).

## If setup stops here

| Symptom | Next step |
| --- | --- |
| Build cannot find Swift | Finish installing Xcode Command Line Tools, then rerun `swift --version`. |
| Only Settings is visible | Menu-bar icon → Show note, or Command + 1 while Sticky Notes is active. |
| Plugin ZIP cannot be found | Run packaging from the repository root and use the printed `path`. |
| `/sticky-connect` is unknown | Confirm the intended Bridge version is Added and open a new compatible Code session. |
| Connect succeeds but the group is missing | Keep the app open and check that its data directory matches the command's bridge path. |
| Wrong group is shown | Select the folder and short ID from this session's connection label. Renaming a group does not bind it. |
| Insert is unavailable | First add nonempty notes; check global/group switches and reconnect the intended session. |
| Automatic is disabled in Settings | That control belongs to Codex hooks and is not needed for Claude Insert. |

For draft conflicts, tests and recording steps, continue to the
[demo troubleshooting table](../demo/CLAUDE_RECORDING.md#troubleshooting).
