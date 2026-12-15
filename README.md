# Sticky Notes for Code Agents

Keep a short list of instructions beside a Codex or Claude Code chat on macOS. For example, pin **Use only the Python standard library** in the chat where you're preparing a release. You can try a new dependency in another chat in the same project.

Once connected, the app supplies the saved notes when you send a message. Each chat has its own list. You can leave one list open while working in another chat.

| Task | Quick links |
| --- | --- |
| Install Sticky Notes | [Quick start](#quick-start) · [Ask an agent to install it](docs/AGENT_INSTALL.md) · [Troubleshooting](#troubleshooting) |
| Connect Codex | [Set up hooks](docs/SETUP.md) · [Connect a new chat](docs/SETUP.md#5-connect-a-codex-chat) |
| Connect Claude Code | [Install the plugin](docs/GETTING_STARTED.md) · [Connect a new chat](docs/GETTING_STARTED.md#6-connect-this-session-and-select-its-note-group) · [Automatic delivery or Insert](docs/CLAUDE_AUTOMATIC.md) |
| Run a demo | [Compare notes off and on](demo/README.md#short-article-demo) · [Python walkthrough with screenshots](demo/CLAUDE_RECORDING.md) |
| Check the results | [Run local tests](development/README.md#local-checks) · [Reproduce the evaluation](experiments/README.md#run-locally) · [View results](development/README.md#results) |
| Explore the code | [How notes reach a chat](development/docs/integration_design.md) · [MCP server](development/integrations/codex-mcp/README.md) |
| Project details | [TA feedback and response](docs/TA_FEEDBACK.md) · [Hardware, costs, and configuration](docs/RESOURCES.md) |

<img src="docs/images/demo/02-four-instructions.png" alt="Sticky Notes with separate instructions for a coding task" width="720">

## Quick start

The editor needs macOS 13+, Git, and Swift 5.9+ from Xcode or Command Line Tools. It runs locally on the CPU. Editing notes and running local tests are free. The live demos use your account's model quota.

```sh
git clone https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents.git
cd Sticky-Notes-for-Code-Agents
bash development/macos/build.sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

On later launches, run just the `open` command from the project root. If the window is hidden, choose **Show note** from the menu bar or press **Command + 1** in Sticky Notes.

You can use **Add** and **Copy** immediately. To send notes automatically, set up the client you use, or [ask your agent to install it](docs/AGENT_INSTALL.md).

## Connect a chat

**[Codex](docs/SETUP.md)** uses hooks. After installation, open a chat in the configured project and ask that chat to run the command from **Settings → Connection → Copy chat connection command**. In **Settings → Integration**, set **Codex delivery mode** to **Automatic**.

**[Claude Code](docs/GETTING_STARTED.md)** uses a plugin in the Code tab of Claude Desktop. After installation, run `/sticky-connect <bridge path>` in the chat, then `/sticky-auto on`. [How to find the path and check delivery](docs/CLAUDE_AUTOMATIC.md).

<a id="verify-the-bound-session"></a>
Select the matching group at the top of the note window. Under **… → Delivery & history → Next submission → Bound session**, compare the ID with the Codex command output or Claude's `/sticky-status`. Clicking a chat in the sidebar doesn't change the list you're editing.

## Try it

1. Add a note that says `End your reply with STICKY-DEMO-OK.`
2. Check that the top switch and the chat are enabled, then wait for the note to save.
3. Ask the connected agent `What does a unit test do?` and check the last line.
4. Change the ending to `STICKY-DEMO-UPDATED` and ask another question.

For a side-by-side comparison, try the [short writing demo](demo/README.md#short-article-demo). To review the notes in a Claude Code draft before sending, use `/sticky-auto off` and **Insert**. The [Python walkthrough](demo/CLAUDE_RECORDING.md) shows each step.

## Working with notes

Use a note's menu to split it by line or delete it. The bottom menu lets you merge selected notes, pause one chat, or recover previous notes. The top switch pauses every chat. Earlier messages keep the text they already received.

Notes are stored in `development/.data/native-ui-prototype/notebook.json`. Keep automatic notes under 2,000 UTF-8 bytes including formatting. See the [app guide](development/macos/README.md) for pinning, language settings, and history.

## Tests and results

Run these commands from the project root. They use temporary notes and make no model calls.

```sh
bash scripts/check.sh --core
python3 experiments/evaluate.py --output development/.runs/evaluation
```

The [19 local scenarios](results/engineering/README.md) check which notes reach each chat. The [parser comparison](results/delivery-pilot/README.md) uses the same three instructions in the message or through the Codex hook. The [Claude Code example](results/claude-automatic/README.md) follows one edit to the next reply.

To reproduce Section 5.1 of the report, [compare both adapters with Copy and test snapshot recovery](experiments/README.md#replay-and-snapshot-recovery).

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The note window is hidden | Choose **Show note** from the menu bar or press **⌘1** with Sticky Notes active. |
| Codex says the chat is outside the configured repository | Open a chat in the configured project or [change the project path](docs/SETUP.md#if-the-helper-reports-an-out-of-scope-directory). |
| Codex Automatic is unavailable | Run **Settings → Connection → Check local setup**. Follow the [hook setup steps](docs/SETUP.md#3-verify-in-isolated-codex-test-chats) for any missing checks. |
| Claude Code doesn't recognize `/sticky-connect` | Confirm **Sticky Notes Bridge** is marked **Added**, then open a [new local Code chat](docs/GETTING_STARTED.md#5-open-a-new-claude-code-session). |
| A message is missing its notes | [Match the chat ID](#verify-the-bound-session), check both switches, and wait for the notes to save. In Claude Code, run `/sticky-auto on` after reconnecting. |
| **Insert** is disabled | Select a connected Claude Code group with a saved note and enable both switches. In Codex, use **Copy** or **Automatic**. |
