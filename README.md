# Sticky Notes for Code Agents

A native macOS note window for requirements you want to keep using in a coding-agent chat. Write one instruction per note, edit it when the task changes, and keep a separate group for each conversation.

**Codex and Claude Desktop Code can both receive saved notes when you send a message, without clicking Insert.** Codex uses scoped submission hooks. Claude uses an explicitly connected plugin with `/sticky-auto on`. Claude also supports manual Insert into an unsent draft. A read-only MCP server exposes the same notes to compatible clients.

This is a source-distributed course project. Building the app does not install an agent integration. Start with the setup guide for your host.

## Start here

| Goal | Guide |
| --- | --- |
| Build and start the macOS app; install and connect Claude | [Getting started](docs/GETTING_STARTED.md) |
| Install Codex hooks and connect a Codex chat | [Codex setup](docs/SETUP.md) |
| Ask a local agent to handle installation | [Copyable prompts and installation skill](docs/AGENT_INSTALL.md) |
| Use Claude without Insert | [Claude automatic delivery](docs/CLAUDE_AUTOMATIC.md) |
| Run a short OFF → ON demo in either host | [Demo guide](demo/README.md) |
| Run the supplied Python task with manual Insert | [Illustrated Claude coding demo](demo/CLAUDE_RECORDING.md) |
| Understand bindings, files and adapters | [Architecture](development/docs/integration_design.md) |
| Run checks or reproduce results | [Development](development/README.md) · [Evaluation](experiments/README.md) · [Evidence](docs/ENGINEERING_CHECKS.md) |
| Review course deliverables and resources | [Rubric mapping](docs/REPOSITORY_RUBRIC.md) · [Resources](docs/RESOURCES.md) · [TA feedback](docs/TA_FEEDBACK.md) |

## Quick start: local app

Requirements: macOS 13+, Git, and Swift tools 5.9+ from Xcode or Apple Command Line Tools. The local editor needs no model account or API key.

```sh
git clone https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents.git
cd Sticky-Notes-for-Code-Agents
bash development/macos/build.sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

For later launches, run only the `open` command from the checkout root. If the note window is hidden, use the menu-bar note icon → **Show note**, or activate Sticky Notes and press **Command + 1**. Run one app instance per data directory. The build is unsigned and not notarized; keep the checkout at a stable path because integrations use absolute paths.

You can immediately use **Add → Copy → paste into a chat**. For automatic delivery, complete [Codex setup](docs/SETUP.md) or [Claude setup](docs/GETTING_STARTED.md).

## Codex and Claude: which action do I use?

| Step | Codex | Claude Desktop Code |
| --- | --- | --- |
| One-time installation | Install and trust scoped hooks using local smoke evidence. | Package and upload Sticky Notes Bridge through Plugins. |
| Connect each chat | Ask that exact chat to run `connect_current.py` as a tool inside the configured repository scope. | In that exact Code session, run `/sticky-connect <absolute bridge path>`. |
| Select notes | Manually select the group whose Bound session matches the connection output. | Manually select the group whose Bound session matches `/sticky-status`. |
| Enable automatic delivery | Settings → Integration → Codex delivery mode → Automatic (Codex hooks). | Run `/sticky-auto on` after connecting. Reconnecting resets it to off. |
| Native switches | Keep the global switch and the group's switch enabled. | Keep the global switch and the group's switch enabled. |
| Send a task | Send normally. No Insert click; notes arrive as extra context. | Send normally. No Insert click; notes arrive as extra context. |
| Manual alternative | Copy and paste. Native Codex Insert is unavailable. | `/sticky-auto off`, then Insert → inspect the draft → Send. |
| Inspect delivery | Delivery & history shows prepared hook context. | `/sticky-status` shows the automatic result. |

**Connecting, selecting a group, and enabling automatic delivery are separate steps.** Neither connection command forces the note window to switch groups. Clicking a chat in another app's sidebar is not detected. Select the matching group before editing its notes.

MCP is another access method: a client calls list/read tools. Registering MCP does not bind a chat or force notes into every message.

## Daily use

### Choose and verify a group

Use the menu at the top of the note window. Codex groups show the chat title when available; Claude groups show a folder and short session ID. A manually created group starts unbound. Giving it the same name as a chat does not connect it.

<a id="verify-the-bound-session"></a>
**Verify the bound session:** compare the Codex connection helper's full ID, or Claude's `/sticky-status`, with **… → Delivery & history → Next submission → Bound session**. The same ID is shown in Settings → Integration → Status. This is the host's session ID, separate from the note group's UUID.

Selection only controls which notes you view and edit. Each adapter routes delivery by the actual submitting session. Selecting group A does not send A's notes to chat B.

### Write and organize notes

- **Add:** create one instruction per entry. Edit the text and wait for it to save before sending a task.
- **Split:** use an entry's menu → **Split by non-empty lines**.
- **Merge:** bottom **… → Select and merge instructions**, select at least two entries, then click **Merge**. The original order is kept.
- **Copy:** copy the selected group's block for manual pasting. Copy works while delivery is paused.
- **Insert:** append notes to the explicitly connected Claude session's unsent draft. It does not send the message.
- **Pin / Settings:** keep the note above ordinary windows; adjust appearance and choose English or Chinese. Notes are not translated.
- **History:** **… → Delivery & history → Recover previous notes** restores instructions. Each group keeps up to 20 snapshots / 256 KiB; whole-group deletion is not recoverable through this history.

<img src="docs/images/demo/03-task-before-insert.png" alt="Claude's draft contains the coding task before Insert" width="850">

*Manual Insert: first type the task in Claude.*

<img src="docs/images/demo/04-task-after-insert.png" alt="Claude's unsent draft contains the task followed by a Sticky Notes block" width="850">

*Then click Insert in the note window. Inspect the appended block and send it yourself. These are actual manual-route captures; the automatic route leaves the visible task unchanged.*

### Pause, edit or delete

The top **Enable Sticky Notes** switch pauses delivery for all groups. The bottom menu's **Pause this conversation** pauses only the selected group; **Enable this conversation** resumes it. Both hosts honor these switches after automatic delivery is configured. Pausing preserves your notes.

Saved edits apply on the next user submission. They do not change a request already sent. Pausing or deleting notes does not erase text already in chat history. Closing the window or quitting is not a delivery switch: installed Codex hooks can continue reading saved notes.

To delete an individual instruction, use its menu. To delete an entire connected group, disconnect its adapter first. For Claude, run `/sticky-disconnect` in the bound session. Codex has no equivalent slash command; pause its notes and use the [removal steps](docs/SETUP.md#disable-or-remove) if you want to remove the integration. Do not delete live bridge files to bypass a deletion warning.

### Inspect delivery

Automatic blocks are limited to **2,000 UTF-8 bytes including the wrapper**, not 2,000 characters or tokens. Invalid or oversized enabled notes produce an error rather than silent truncation.

Codex's Delivery & history view shows the saved-note preview, active-turn snapshot and hook status. `context_prepared` means the hook produced context for the host. For Claude, use `/sticky-status`; `context_accepted` means the host retained the added block. The native snapshot/byte preview uses Codex formatting and is not Claude's exact delivery log. Always inspect the actual response separately to see whether the model followed the notes.

### Optional message following

**Follow latest Codex message** selects the group of the most recently observed in-scope user submission. It runs after submission, defers a switch while you edit, and turns off when you select a group manually. It does not track sidebar clicks or a new blank chat. For switching chats before editing notes, use manual selection.

## How it works

```text
Native macOS app → notebook.json (saved notes and settings)
    ├─ Codex hook → exact session → frozen turn snapshot → host context
    ├─ Claude automatic adapter → exact session → saved notes → submission context
    ├─ Native Insert → local bridge → connected Claude session's unsent draft
    └─ Read-only MCP → list groups → read an explicit group UUID
```

The native app is the notebook's normal writer. Adapters read saved data and exchange connection/delivery metadata through the local bridge. The configured Codex repository and its subdirectories form one scope; selecting another folder in Settings alone does not reinstall hooks.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No yellow note window | Menu-bar icon → Show note, or Command + 1 while Sticky Notes is active. |
| Codex Automatic is disabled | Complete the smoke test and scoped installation; use Settings → Connection → Check local setup. |
| Codex says the working directory is outside the configured repository | Open the intended chat in the installed scope, or reconfigure that scope using [SETUP.md](docs/SETUP.md). Running the helper in an unrelated chat does not bind the desired one. |
| New chat has no note group | Keep the app open; run its connection procedure and check the notebook/bridge path. |
| Claude command is unknown | Confirm Sticky Notes Bridge is Added and use a fresh compatible local Code session. Ordinary web Chat is not supported. |
| Claude is connected but notes are not automatic | Run `/sticky-auto on`; check both native switches and the matching group. |
| Insert is disabled | Codex has no native Insert. For Claude, connect, select its group, add notes, and enable both switches. |
| Draft has a stale marked block | Remove the complete old block before inserting again or sending automatically. The plugin does not overwrite your draft. |
| Notes are delivered but an output rule is missed | Record the missed rule. Delivery does not guarantee model compliance. |
| Group deletion is blocked | Disconnect its adapter first; individual instructions can still be deleted. |

## Data, scope and evidence

Notes are stored locally at `development/.data/native-ui-prototype/notebook.json`. Delivered content is sent to the chosen agent host. The app does not capture full conversations or automatically extract requirements from the composer. Title sync reads metadata only. The plugin upload contains source files, not your notebook or credentials. See [architecture](development/docs/integration_design.md) for file ownership and access boundaries.

The project includes working native editing, both automatic adapters, Claude Insert, read-only MCP, history, and scoped bindings. Sidebar tracking, AI compression, a shared database, and native Codex Insert are outside the implemented product. Real compaction recovery and a broad repository-task memory benefit have not been established.

[Recorded evidence](docs/ENGINEERING_CHECKS.md) includes 95 synthetic hook cases, real Codex fixture checks, a six-run coding pilot, Claude manual coding, and Claude automatic delivery with a saved-note update. These are bounded integration results, not a user study or a guarantee for every client/model.

## Repository layout

```text
docs/          Installation, usage, resources and evidence index
development/   Native app, adapters and architecture
demo/          Short article demo and supplied Python coding task
experiments/   Reproducible evaluation and analysis
data/          Data provenance
results/       Recorded results and reproducibility metadata
skills/        Portable agent installation instructions
scripts/       Check and packaging commands
```
