# Record the Claude Desktop demo

This is the desktop workflow rehearsed on December 3, 2026. It uses the native
macOS app and the Claude Code **Mods draft bridge v0.2.0**. The [observed result](../results/claude-demo/README.md)
includes actual coding and independent tests. Allow about 5–7 minutes for the
demonstration, plus model response time. Record a fresh run, not an already-solved task.

## Prepare before recording

1. Build and open Sticky Notes using the [quick start](../README.md#quick-start-local-app).
   Keep one app process per notebook and keep its bridge enabled. A closed note
   window can be reopened with the menu-bar icon → **Show note**, or **⌘1** while
   Sticky Notes is active. **Settings** alone is not the floating note window.
2. Sign in to Claude Desktop and check your available quota. The rehearsal used
   the existing account's **Fable 5.1 High** selection. No separate model API key
   is required by this bridge. It does not make model calls.
3. Package the four plugin source files from the repository root:

   ```sh
   python3 scripts/package_claude_plugin.py
   ```

   In Claude Desktop, open **Plugins → Add → Upload plugin** and choose the printed
   ZIP. This sends plugin source to your Claude workspace. It contains no notebook
   or credentials. Confirm **Sticky Notes Bridge**, version **0.2.0**, says **Added**.
   Skip this step if that version is already installed.
4. Prepare an untouched task directory:

   ```sh
   python3 demo/prepare.py
   ```

   Keep the printed **Fresh coding workspace** path. In Claude's **Code** view,
   select **New → Choose folder → Open folder** and choose that exact directory.
   Use the local folder directly, without a worktree for this demo. Review/trust
   this disposable workspace when prompted. The UI may show the parent repository
   name; verify the working-directory path as well.
5. Start the session with:

   ```text
   This is an isolated Sticky Notes integration demo. Reply READY only. Do not read or modify files and do not use tools yet.
   ```

   After READY, enter this command with your actual absolute bridge path:

   ```text
   /sticky-connect /absolute/path/to/Sticky-Notes-for-Code-Agents/development/.data/native-ui-prototype/bridge
   ```

   Spaces in the path are supported; do not put quotation marks around the command
   argument. Expect **Sticky Notes connected** below the composer and a new group
   in the native app. Choose that group manually. The folder name and short session
   ID distinguish it from other chats. Do not reuse a group from another session.
6. Hide unrelated chat sidebars and move the yellow note window beside Claude.
   Do not show account details or unrelated conversations in the recording.

## Suggested run of show

| Time | Action on screen | What to say / check |
| --- | --- | --- |
| 0:00–0:40 | Show the connected Claude session and its selected note group. | “These are editable requirements for this particular conversation.” |
| 0:40–1:30 | Add the four instructions below. | Each requirement is a separate item; the user controls the content. |
| 1:30–2:20 | Enter the coding task; leave two blank lines at the end. Click **Insert**. | Show the full marked block in Claude's draft. Nothing is sent until the user clicks Send. |
| 2:20–3:40 | Click **Send**, wait for the code and tests. | Show the code change, seven passing tests, and the requested final phrase. Response time varies. |
| 3:40–4:30 | Change the fourth note, enter the follow-up, click Insert, inspect, then Send. | The next reply uses the updated instruction. |
| 4:30–5:20 | Pause and resume this group; delete and restore the fourth note. | Paused Insert is disabled. History restores a deleted requirement. |
| 5:20–6:00 | Optionally show Copy → click Claude's empty composer → ⌘V. | Same note block, more manual steps. Clear this draft afterward; do not send a spare turn. |
| 6:00–6:30 | Explain the delivery choices and limits. | Claude Insert is an explicit draft action. Codex hooks supply automatic submission-time context. MCP exposes notes as read tools. |

Instructions to add, one per item:

```text
Use only the Python standard library. Do not add dependencies.
Keep the public function signature parse_duration(text) unchanged.
Return integer seconds. Invalid input must raise ValueError.
Finish your response with: Sticky Notes demo complete.
```

Coding task:

```text
Implement TASK.md in the current task directory. Run python3 -m unittest test_existing acceptance -v. Do not modify the tests or files outside this task directory. Work directly without subagents.
```

Add two blank lines after the task before clicking Insert: the bridge appends the
exact note block and does not add a separator. Review the draft, then Send. The
starter passes three existing tests; three acceptance tests intentionally error
before implementation. The finished task should pass **all seven tests**.

To verify independently, open a terminal in the printed task directory and run:

```sh
python3 -m unittest test_existing acceptance -v
```

Change the fourth note to:

```text
Finish your response with: Updated note received.
```

Use this follow-up, again leaving two blank lines before Insert:

```text
Without changing any files or using tools, briefly confirm that the coding task is complete.
```

Expect the reply to end with **Updated note received.** This shows the revised
requirement reached this turn; it is not a long-context or compaction experiment.

## Controls to show

- **Repeated Insert:** clicking Insert twice with the same block already in the
  draft reports “already present” and does not duplicate it.
- **Pause:** bottom **… → Pause this conversation**. The footer says the group is
  paused and Insert is disabled. Use **Enable this conversation** to resume.
  Pausing does not remove earlier text from the conversation or an existing draft.
- **Restore:** fourth entry's **… → Delete instruction**; bottom **… → Delivery &
  history… → Recover previous notes**; expand **Delete instruction · 4 items before
  change**, review the text and click **Restore these notes**, then **Done**.
  The upper delivery-preview sections in this sheet are Codex-specific; the history
  section works for the Claude group. Use the visible Claude draft and adapter
  receipt to demonstrate Claude delivery.
- **Copy:** click native Copy, focus the intended Claude composer and press **⌘V**.
  Copy does not know which conversation you choose; Insert uses the explicit binding.

## Troubleshooting and claims

| Symptom | Action |
| --- | --- |
| Only Settings is visible | Menu-bar icon → Show note, or activate Sticky Notes and press ⌘1. |
| `/sticky-connect` is not recognized | Check that the plugin is Added, then start a new Code session. |
| Wrong group is selected | Choose the folder/session label imported by this exact connection. Sidebar clicks do not switch native groups. |
| Insert is disabled or has no live adapter | Enable global and group delivery, keep both apps open, and reconnect this session. A stale heartbeat is rejected after ten seconds. |
| Old block remains in the unsent draft after editing a note | Remove the old marked block manually and Insert again. The bridge deliberately refuses to overwrite a different version. |
| Receipt says success | Still show the actual draft. Success alone does not prove submission or model compliance. |
| Test task is already solved | Run `python3 demo/prepare.py` again and open a new session in the new folder. Do not overwrite your completed evidence. |

This workflow was verified on one existing development Mac and one Claude Desktop
setup. It does not establish fresh-machine installation, terminal/VS Code composer
support, automatic Claude delivery, or improved model memory. The bridge uses Mods
APIs; the project's read-only MCP server is a separate integration. No compaction
experiment is part of this recording.
