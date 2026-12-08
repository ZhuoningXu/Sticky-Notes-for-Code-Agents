# Sticky Notes for Code Agents

A native macOS note window for the instructions you want a coding agent to keep using during a long conversation.

Write one requirement per note, change it when the task changes, and keep separate notes for separate chats. Codex hooks supply saved notes when you submit a message. In a connected Claude Code session, **Insert** adds them to an unsent draft; Bridge **0.3.0** also offers `/sticky-auto on` to add saved notes when you send. The automatic path was verified in a real Desktop demo, including a saved edit taking effect on the next message. A read-only MCP server exposes the same notes to compatible clients.

<img src="docs/images/demo/02-four-instructions.png" alt="Actual demo requirements in the native note window, with Add, Copy and Insert controls" width="420">

*The current demo uses four editable requirements. Scroll to see the complete fourth item. Follow the [illustrated installation guide](docs/GETTING_STARTED.md) and [step-by-step demo](demo/CLAUDE_RECORDING.md) to reproduce the workflow.*

**Try the basic workflow:** choose a group at the top → click **Add** → write a short instruction → click **Copy** and paste it into your chat. After [Codex setup](docs/SETUP.md), **Automatic** supplies saved notes when you submit a message.

**Status: course-project prototype.** The native app, Codex submission integration, and Claude Desktop Insert and automatic delivery have live evidence. The [Claude recording workflow](demo/CLAUDE_RECORDING.md) passed with actual code changes and seven passing tests. This is a source distribution with a packageable Claude plugin, not a one-click installation. Cloning does not connect an agent or install hooks.

**Important limitation:** the app cannot detect which chat you click in the Codex sidebar. For **switch chat → edit notes → send message**, select the matching group in Sticky Notes manually. The optional **Follow latest Codex message** feature switches only after a message is submitted; it does not solve pre-submit chat following.

## Codex and Claude: which action do I use?

Codex Automatic, Claude Insert, and Claude Automatic have live evidence. The [Claude Automatic guide](docs/CLAUDE_AUTOMATIC.md) includes a short before/after demo and a saved-note update check; see the [observed results](results/claude-automatic/README.md).

| Step or behavior | Codex: Automatic | Claude Code: Insert or Automatic |
| --- | --- | --- |
| One-time setup | Install and trust the scoped hooks. | Install Sticky Notes Bridge v0.3.0 (older screenshots show v0.2.0). |
| Connect a chat | Ask Codex to run the chat connection helper as a tool in that exact chat. | Run `/sticky-connect <absolute bridge path>` in that exact Code session. |
| Prepare the notes | Select the matching group, save notes, enable both delivery switches, and select Automatic mode. | Select the matching group, save notes, and enable both delivery switches. |
| Each message that should carry the current notes | Submit normally. **No Insert click is needed.** | Default: **Insert → inspect → Send**. With `/sticky-auto on`: **Send normally, without Insert**. |
| Where the notes appear | The submission hook provides extra context; it does not paste text into the input box. | Insert shows the block in the unsent draft. Automatic adds model context on Send without changing the visible task. |
| Current limitation | Native Codex Insert is not connected. | Enable `/sticky-auto on` for each connected session. Reconnecting resets it to off. The native mode picker controls Codex only; terminal/VS Code remain unverified. |

Connecting a chat only establishes its binding. It does not deliver notes by
itself. An earlier note block may remain in conversation history, but that is not
a fresh delivery of the current list. MCP is a separate read-only path; registering
it does not force a read on every message.

**How the paths differ:** Codex uses its submission hook. Claude Insert uses
`$.prompt.fill`, while the new automatic route uses the documented Mods
[`prompt.submit` context field](https://code.claude.com/docs/en/plugins/mods/events#rewrite-or-add-to-a-prompt).
Both Claude paths require an explicit session binding. Connect starts in manual
mode; `/sticky-auto on` opts this session in. See [setup, status meanings, and
verification limits](docs/CLAUDE_AUTOMATIC.md).

Follow [Codex connection and automatic delivery](docs/SETUP.md#5-connect-a-codex-chat)
or [Claude connection and group selection](docs/GETTING_STARTED.md#6-connect-this-session-and-select-its-note-group).

## Start here

**Want your agent to handle setup?** Copy the [Codex or Claude installation prompt](docs/AGENT_INSTALL.md).
An optional [installation skill](skills/install-sticky-notes/SKILL.md) follows the
same setup and verification steps. The agent checks existing configuration first
and reports any remaining GUI actions.

| What you want to do | Where to go |
| --- | --- |
| Ask an agent to install or connect Sticky Notes | [Copyable prompts and portable skill](docs/AGENT_INSTALL.md) |
| Install from a fresh clone and connect Claude | [Illustrated installation guide](docs/GETTING_STARTED.md) |
| Try the editor without an agent | [Quick start](#quick-start-local-app) |
| Run the supplied task with screenshots | [Step-by-step Claude demo](demo/CLAUDE_RECORDING.md) |
| Choose Claude, Codex or local checks | [Demo overview and task description](demo/README.md) |
| Prepare a recording or screenshot explanation | [Run of show](demo/CLAUDE_RECORDING.md#recording-run-of-show) · [Actual results](results/claude-demo/README.md) |
| Reproduce engineering evaluation | [Methods and commands](experiments/README.md) · [Results](results/engineering/README.md) |
| Check course repository requirements | [Rubric audit and remaining items](docs/REPOSITORY_RUBRIC.md) |
| Check resources and account costs | [Resources and configuration](docs/RESOURCES.md) |
| Try Claude automatic delivery without Insert | [Claude Automatic guide](docs/CLAUDE_AUTOMATIC.md) |
| Set up Codex automatic delivery | [Installation guide](docs/SETUP.md) |
| Match a chat to its notes using the session ID | [Verify the bound session](#verify-the-bound-session) |
| Understand each button | [Daily use](#daily-use) |
| Diagnose missing groups or notes | [Troubleshooting](#troubleshooting) |
| Run tests or work on the code | [Development guide](development/README.md) |
| Understand bindings and snapshots | [Architecture](development/docs/integration_design.md) |
| Review what has actually been tested | [Verification status](development/docs/codex_integration.md) |

## From installation to your first demo

For a quick **no-Insert** demonstration, use the [three-request article demo](docs/CLAUDE_AUTOMATIC.md#short-beforeafter-check): connect and fill notes → run the task with delivery OFF → turn delivery ON and repeat the same task → optionally edit a note and send a new topic.

For the illustrated coding route with manual Insert, follow these steps in order. Each linked step
includes exact commands or text and a checkpoint. The screenshots are from a real
December 3, 2026 walkthrough; use your own paths and session IDs.

| Step | Where | What you should see |
| --- | --- | --- |
| 1. [Build and open the app](docs/GETTING_STARTED.md#2-build-and-open-the-native-app) | Terminal → Sticky Notes | A floating yellow note window. |
| 2. [Package and upload the bridge](docs/GETTING_STARTED.md#3-package-and-install-the-claude-plugin) | Terminal → Claude Plugins | Sticky Notes Bridge v0.3.0 marked Added; reference screenshot is v0.2.0. |
| 3. [Prepare a fresh task](docs/GETTING_STARTED.md#4-create-a-fresh-demo-task-folder) | Terminal → new Claude Code session | A new unsolved copy of the supplied Python project. |
| 4. [Connect and select the group](docs/GETTING_STARTED.md#6-connect-this-session-and-select-its-note-group) | Claude `/sticky-connect` → note group menu | Matching folder and short session ID in both apps. |
| 5. [Add notes, Insert, and Send](demo/CLAUDE_RECORDING.md#2-add-four-separate-requirements) | Native editor → Claude draft | The task plus all four current requirements before submission. |
| 6. [Verify, edit, pause and restore](demo/CLAUDE_RECORDING.md#6-verify-the-task-independently) | Terminal and native editor | Seven passing tests, an updated reply ending, and recovered notes. |

**Before Insert:** the Claude input box contains just the task.

<img src="docs/images/demo/03-task-before-insert.png" alt="Claude demo input before Insert, containing only the coding task" width="850">

**After Insert:** the same unsent draft includes the current note block. You still
review it and click **Send** yourself.

<img src="docs/images/demo/04-task-after-insert.png" alt="The same Claude input after Insert, with all four user-pinned requirements appended" width="850">

The supplied task extends a duration parser; it needs no downloaded dataset or
third-party Python packages. [The full walkthrough](demo/CLAUDE_RECORDING.md) shows
how to test it independently, update a requirement, and prepare another fresh run.
For automatic Codex delivery, use [Codex setup](docs/SETUP.md) and the
[Codex demo](demo/README.md#prepare-a-live-coding-example) instead. Claude Insert,
Codex hooks, and MCP reads are separate paths with different triggers.

## Current features

| Feature | Current behavior / status |
| --- | --- |
| Native floating window | SwiftUI + AppKit; draggable, resizable, optional always-on-top. |
| Settings window | Appearance, language, note groups, delivery mode, integration status. |
| Instruction editing | Add, edit, delete, merge selected entries, split by nonempty lines. No model calls. |
| Persistence | Local JSON; corrupt or unsupported data stops editing instead of being overwritten. |
| Edit recovery | Up to 20 snapshots / 256 KiB per group; restore previous instructions through Details. |
| Delivery details | Codex UTF-8 byte count, next-submission preview, exact active-turn snapshot, and recent hook outcome. History also works for Claude groups. |
| Connection setup | Choose a working repository, check local configuration, and copy explicit setup/binding commands. |
| Per-chat groups | Explicit host/session bindings. Manually created groups start unbound. |
| Pause controls | Global and per-group switches stop delivery without deleting notes. |
| Language | English UI by default; Chinese available in Settings. Notes are not translated. |
| Copy | Copies the selected group's note block for you to paste. |
| Codex automatic loading | Implemented; real smoke checks passed for initial notes, updates, and pause in a fresh thread. Requires setup and binding. |
| Codex chat names | Reads real titles through metadata-only app-server requests; preserves custom names. |
| Follow latest Codex message | Implemented for registered chats in the configured project. Manual selection turns it off. Not sidebar tracking. |
| Read-only MCP | Implemented and tested with a real Codex client; lists groups and reads an explicit UUID. Does not force loading. |
| Compaction recovery | Implemented and unit-tested; note-bearing recovery during real compaction remains unverified. |
| Codex Insert | Native draft insertion is not connected. Use Copy or Automatic. A separate probe is experimental. |
| Claude Code Insert | Mods bridge v0.2.0 verified in Claude Desktop: explicit connect, draft append, duplicate protection, and real coding. Terminal/VS Code composers unverified. v0.3.0 preserves this route. |
| Claude Automatic | Opt-in `/sticky-auto on`; fresh saved notes on ordinary user submissions. Verified in Desktop: two real responses without Insert, including a changed marker on the next message. [Evidence](results/claude-automatic/README.md). |

AI organization/compression, full prompt capture, sidebar selection tracking, automatic cross-project discovery, a shared database service, and the repository-task evaluation are **not implemented**. The project does not guarantee that a model will obey every note.

## Quick start: local app

Requirements: macOS 13+, Git, and Swift tools 5.9+ from Xcode or Apple Command Line Tools. No Python, Node.js, model account, or API key is needed for the local editor.

```sh
git clone https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents.git
cd Sticky-Notes-for-Code-Agents
bash development/macos/build.sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

The repository may require GitHub access. The build produces an unsigned development app, not a notarized release. Output stays in `development/.cache/`.

You can now edit notes and use **Copy**. The initial local group has no agent binding. **Automatic** stays unavailable until a local Codex installation receipt exists; follow [SETUP.md](docs/SETUP.md).

Run only one app instance per data directory. Keep the checkout at a stable path after installation: the default data path is embedded at build time, and agent configuration uses absolute paths.

**Next:** for Claude, continue with [plugin installation](docs/GETTING_STARTED.md#3-package-and-install-the-claude-plugin).
For Codex, use [the automatic-delivery setup](docs/SETUP.md). To try only the editor,
continue below with Add and Copy.

## Daily use

*The group-picker, merge and settings images in this section use an earlier editor
layout with example local groups. They explain those controls; the current Claude
workflow above and in the demo guide uses real connected groups. A purple badge in
an older capture is a macOS capture indicator, not an app control.*

### 1. Choose the right group

Use the conversation menu at the top. Codex-bound groups display their actual chat title when available. Settings → Conversations lets you set a custom name or return to **Use Codex title**.

<img src="docs/images/conversation-picker.jpg" alt="Conversation menu with API cleanup selected and Documentation update available as a second group" width="360">

*Click the group name, then choose the notes you want to edit. The checkmark shows the selected group.*

**New local conversation** creates an unbound group. Giving it the same name as a Codex chat does not bind it. After installation, a hook event or the explicit connection helper registers the real chat; see [Connect a Codex chat](docs/SETUP.md#5-connect-a-codex-chat).

Selection controls which notes you view and edit. Automatic delivery independently looks up the exact session that submitted the prompt. Selecting group A does not send A's notes to chat B.

#### Verify the bound session

First obtain the ID from the intended agent chat, then compare it with the note
group. You do not need to memorize the ID.

| Agent | Where to find the current chat's full ID |
| --- | --- |
| Claude Desktop Code | Run `/sticky-status` in that chat. When connected, its status includes `Sticky Notes attached to <session ID> at <bridge path>`. The connection label also shows a short ID for quick matching. |
| Codex | Read the connection helper's output: `Registered this exact Codex chat for the native app: <session ID>`. If needed, ask that chat to read `CODEX_THREAD_ID` from its tool environment and report the value. |

In Sticky Notes, select a group, open **… → Delivery & history** (called
**Details** in older layouts), then read **Next submission → Bound session**. You can also use **Settings → Integration → Status → Bound
session**. Match the full ID with the agent's output; the text can be selected and
copied. This is the host session ID, not the note group's own UUID.

**Bound session describes the selected note group. It does not detect the chat
currently visible in another app.** Connection creates or reuses a group without
forcing the note window to select it. Choose the matching group before editing.
Codex's optional [message following](#5-optional-message-following) operates after
submission, not when you click a chat in the sidebar.

### 2. Write and organize instructions

- Click **Add** and write one instruction per entry, such as “Keep the public API unchanged.”
- Edit directly and check the saved/error status before submitting a task.
- Use an entry's menu to split multiline text or delete the entry.
- Use the bottom menu to select entries and merge them in their existing order.
- Use the pin button to stay above ordinary windows; the gear opens Settings.

<img src="docs/images/merge-instructions.jpg" alt="Two instructions selected in the note window, with a Merge 2 button and a Done button at the bottom" width="385">

**To merge:** open the bottom **…** menu → choose **Select and merge instructions** → select at least two entries → click **Merge 2** (the number changes with your selection). **Done** exits selection mode. To split an entry, write at least two nonempty lines, then use that entry's **…** menu → **Split by non-empty lines**.

Merge and split are text operations. **Details → Recover previous notes** restores earlier instructions, including deleted entries. Up to 20 snapshots / 256 KiB are kept per group; continuous typing is grouped until a two-second pause. Restore preserves instruction IDs and does not change other groups or delivery switches. History is saved locally and never injected. Whole-group deletion is not recoverable through this history. There is no AI rewriting. Closing the window hides it; the menu-bar icon reopens it.

### 3. Choose a delivery method

**Copy** needs no integration. Copy, paste into the intended chat, review the draft, and send it yourself. Copy remains available when automatic delivery is paused.

**Automatic (Codex hooks)** requires:

1. Installed and trusted scoped hooks, plus a recognized local installation receipt.
2. A group bound to the intended Codex session.
3. Both global and group switches on.
4. Settings → Integration → Mode set to Automatic.
5. A Codex working directory inside the repository selected during setup, or one of its subdirectories.

<img src="docs/images/integration-settings.jpg" alt="Settings with the Integration tab selected, a disabled Manual insert mode selector before hook setup, and the Follow latest Codex message option below" width="620">

**Where to enable it:** click the gear in the note window → **Integration** → **Mode** → **Automatic (Codex hooks)**. The screenshot shows a fresh, unconfigured notebook, so Mode and message following are disabled. Complete [SETUP.md](docs/SETUP.md) to unlock Automatic; a disabled control here is expected before installation.

Save the notes, then submit your task in that chat. No Insert click is needed. Each submission reads the saved version and freezes a snapshot for the turn. Edits made while the agent is working take effect on the next user submission.

The footer displays the complete automatic block size. Click **Details** to compare saved notes with the last prepared turn snapshot and inspect its exact text, version, timestamp, and recent hook result. Pending edits are marked as waiting for the next submission. The preview uses a zero hash placeholder of the same length as the real version.

The complete automatic block is limited to **2,000 UTF-8 bytes including its wrapper**. This is not a character or token limit; non-ASCII text uses more bytes. Oversized or invalid enabled notes produce an error rather than silent truncation.

**Insert** is a separate draft action. The [Claude Desktop bridge](demo/CLAUDE_RECORDING.md) appends notes to the explicitly connected session's draft; you review and send. **In manual mode, click Insert before each Claude message that should carry the current notes.** With Bridge 0.3.0, use [`/sticky-auto on`](docs/CLAUDE_AUTOMATIC.md) to add notes at Send instead. Connecting alone leaves Automatic off, and the native mode picker controls Codex only. Repeating an identical block does not duplicate it. If an older version is still in the draft, remove that block before inserting updated notes. The Codex hook path does not edit the composer; native Codex Insert remains unavailable.

### 4. Pause or change notes

Turn off the global switch or pause a group to stop future automatic additions. For Codex, choosing Manual also stops them; for Claude, use `/sticky-auto off`. These actions do not erase instructions already present in an agent conversation. Deleting or replacing a note cannot retroactively remove its old text from previous turns; behavior after revisions is part of the planned evaluation.

Quitting the app does **not** disable installed hooks. They continue reading saved notes. Use a saved delivery switch or Manual mode to pause them.

### 5. Optional message following

The circular-arrow button enables **Follow latest Codex message**. It follows user submissions from registered chats in this project, displays the last message time, and defers switching while you edit a note in the active app. Manual group selection disables following.

It cannot identify a newly opened blank chat, a sidebar click, or an arbitrary chat in another project. Keep it off if you want to select and edit notes before sending each message.

## How it works

```text
Native macOS app
    │ writes saved, user-managed instructions
    ▼
notebook.json
    ├── Codex hook → exact session lookup → turn snapshot → host context
    ├── read-only MCP → list groups → read an explicit group UUID
    ├── native Insert → local bridge → Claude Mods → bound session's draft
    └── Claude /sticky-auto on → prompt.submit → bound session's saved notes as context
```

MCP makes notes available as tools; a client must call them. Hooks provide automatic context at supported lifecycle events. A successful save, MCP read, or hook output is not proof of model compliance.

The default scope is this checkout. **Settings → Connection** lets you choose a different working repository, check local setup, and copy review/install and chat-binding commands. The installer keeps source/runtime files in this checkout and scopes hooks to the selected working repository. Changing folders in the UI alone does not change installed hooks. One repository scope is configured at a time; this does not apply to every Codex project on the machine. See [architecture and scope](development/docs/integration_design.md).

## Troubleshooting

| Symptom | Check / action |
| --- | --- |
| Automatic is disabled | Use Settings → Connection → Check local setup, then complete the smoke test and installation. A fresh clone has no receipt. |
| New chat has no group | Check its working directory. Run the helper as a tool in that exact chat, or let its first real hook event register it. |
| Sidebar clicks do not switch notes | Expected limitation. Select the matching group manually before editing. |
| Another project is ignored | Expected with project-scoped hooks. App focus does not change the configured scope. |
| Saved notes were not applied | Check binding, both switches, Automatic mode, and the next submission's hook status. |
| No live adapter while Codex is idle | Hook registration is not a continuous draft heartbeat. This alone does not mean hooks are uninstalled. |
| Insert unavailable | For Codex, use Copy or Automatic. For Claude, install the bridge, explicitly connect this session, select its group, and enable global/group delivery. |
| Oversized notes | Use the live byte count and Details preview; shorten the full block to fit 2,000 UTF-8 bytes. |
| Custom name does not update | Use Settings → Conversations → Use Codex title. Unknown titles retain a short ID. |
| Editing stopped after a file error | Preserve the original notebook and inspect the error; do not replace it with an empty file. |
| Integration broke after moving files | Rebuild and review absolute MCP/hook paths. Avoid duplicate old/new handlers. |

See [SETUP.md](docs/SETUP.md) for setup failures, custom paths, and removal.

## Data and privacy

Default storage is `development/.data/native-ui-prototype/notebook.json`. The app is its only writer; hooks and MCP read saved data. Notes are sent to the configured model host when Codex/Claude automatic delivery or an MCP read is used. Claude Insert puts notes into the host's draft; the user controls submission. Installing the Claude plugin through Upload sends its four source files to the user's Claude workspace, without notebook data or credentials.

The app does not capture the full composer or copy chat histories. Title sync requests metadata only. Hook audits contain identifiers, hashes, sizes, timestamps, and outcomes; recovery snapshots contain the note text. MCP clients can list all groups in the configured notebook, so use a dedicated notebook when needed.

User notes, snapshots, raw logs, config backups, virtual environments, build products, and host settings are excluded from Git. Raw live-model reports are local-only. Shared results contain invented scenario outputs, allowlisted live fixture codes, and the small coding pilot's generated code and metrics, without raw host events or real conversation IDs.

## Reproduce the engineering results

```sh
python3 experiments/evaluate.py --output development/.runs/evaluation
```

The [recorded evaluation](results/engineering/README.md) runs 19 synthetic scenarios five times. All 95 automatic-hook invocations met their expected outputs/statuses, including deliberate skip/block cases. Automatic delivery matched all 35 nonempty current-note payloads, as did an ideal manual refresh baseline. This measures fresh note delivery, not improved model memory or coding success. The manual baseline assumes correct copy/paste; it is not a user study.

[Four real Codex fixture checks](results/live-smoke/README.md) also passed on November 15, 2026: initial delivery, changed notes, pause in a fresh chat, and MCP list/read. The report records the client/model, prompts and safe synthetic outputs.

On December 3, the [native-note coding path](results/native-coding/README.md) worked end to end: requirements entered in the macOS app reached the installed hook, and the real agent changed the starter code and passed all seven tests. Model requests used the Codex app-server API. Full desktop UI rehearsal remains partial because the interface-control tool timed out.

Later that day, the [Claude Desktop rehearsal](results/claude-demo/README.md) completed the actual desktop workflow: native editing → Insert → visible unsent draft → Send → code changes → seven independently passing tests. Updated instructions, pause/resume, delete/restore, actual OS Copy/Paste and duplicate Insert were also observed. The [recording guide](demo/CLAUDE_RECORDING.md) provides exact steps. This does not retrospectively complete the separate Codex UI checklist.

On December 7, the [Claude Automatic rehearsal](results/claude-automatic/README.md) verified Bridge 0.3.0 in the actual Desktop UI: a plain baseline, a response with four native notes delivered without Insert, and a second response using a newly saved marker. Both automatic turns reported `context_accepted`; their actual outputs met the four requirements. This checks delivery and next-message updates, not long-context memory.

A separate [six-run coding pilot](results/delivery-pilot/README.md) compared an explicit note block in the user message with automatic hook delivery. Both conditions passed all tests in 3/3 runs. The explicit baseline was assembled programmatically; this is not a human Copy/Paste timing study. See the [protocol and commands](experiments/CODING_PILOT.md). No real context-compaction experiment was run.

See [evaluation methods](experiments/README.md), [data provenance](data/README.md), [resources/costs](docs/RESOURCES.md), and [TA feedback response](docs/TA_FEEDBACK.md).

## Repository layout

```text
README.md                          Overview, demo entry points and daily usage
docs/GETTING_STARTED.md            Illustrated app + Claude installation
docs/images/demo/                 Actual demo screenshots and provenance
docs/SETUP.md                      Codex hooks, optional MCP and removal
scripts/check.sh                   Local checks without model calls
demo/                              Starter task, local smoke runner, illustrated walkthrough
experiments/                       Scenario data, evaluator, analysis and safe live export
results/                           Shared synthetic and live fixture evidence
data/README.md                     Fixture provenance and preparation
development/
  macos/                          SwiftUI + AppKit app
  integrations/
    codex/                        Hooks, installer, binding, title lookup
    codex-mcp/                    Read-only stdio MCP server
    claude-code/                  Claude Mods draft bridge (desktop verified)
    codex-ui-probe/                Experimental Codex MCP App probe
  spikes/codex_smoke.py            Opt-in live Codex verification
  docs/                           Architecture and verification status
```

Earlier course proposals, research notes, PDFs, and abandoned designs are kept outside the tracked source distribution. The [development guide](development/README.md) lists tests and outstanding work.

## Current scope and research status

The current milestone focuses on the engineering workflow: connection, editing/recovery, observable delivery, and a reproducible demo. Real compaction experiments are deferred. The [demo guide](demo/README.md) separates synthetic local checks from a live coding walkthrough. The [repository audit](docs/REPOSITORY_RUBRIC.md) maps implemented artifacts and remaining acceptance work to the course requirements.

The optional later study starts with a pilot, then approximately 40 repository coding tasks comparing default host memory, explicitly refreshed Markdown, and the note workflow. Metrics include current-rule compliance, outdated-rule errors, executable task success, and cost.

No repository-task study has established a memory improvement yet. The coding pilot demonstrates delivery and task completion on one small task, with no measured accuracy advantage. Better desktop integration and an effective memory method are separate outcomes.
