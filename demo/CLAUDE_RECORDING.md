# Illustrated Claude Desktop demo

Follow this guide to run the supplied Python task with the native Sticky Notes app,
then show a changed requirement, pause and recovery. Each step says where to act,
what to enter and what a successful result looks like.

**First time here?** Complete [app and Claude installation](../docs/GETTING_STARTED.md), then start at step 1 below. For a shorter automatic demo in either host, use the [article workflow](README.md#short-article-demo).

This guide uses **manual Insert**. Run `/sticky-auto off` in the connected chat to review the draft before sending. The [screenshots](../docs/images/demo/README.md) and [results](../results/claude-demo/README.md) cover the coding task and a follow-up message.

## The task and the two windows

The agent will extend `parse_duration(text)` in a small Python project. The starter
handles lower-case minutes/seconds, such as `2m30s`. The task adds hours,
case-insensitive units and spaces while preserving the existing behavior.

| Location | What belongs there |
| --- | --- |
| Yellow Sticky Notes window | Short requirements that should remain active, one per item. |
| Claude's input box | The coding task or follow-up message. Insert adds the selected group's requirements to this draft. |
| Fresh task folder | `TASK.md`, `duration.py`, `test_existing.py`, and `acceptance.py`. The agent edits `duration.py`. |
| Terminal opened in that task folder | Independent test commands after the agent finishes. |

**The sequence is:** edit notes → type a task → Insert → inspect the draft → Send
→ verify the result. Claude Insert is a user-triggered draft action. It does not
send the message and does not automatically run on every turn.

## 1. Prepare a fresh run

**Where:** Terminal at the Sticky Notes repository root, then Claude Desktop.

Prepare an unsolved workspace and connect its session:

1. Keep the native app open. Menu-bar icon → **Show note** reopens its yellow window.
2. Create a new unsolved task copy:

   ```sh
   python3 demo/prepare.py
   ```

3. Keep the printed **Fresh coding workspace** path. Use Claude Desktop **Code →
   New → Choose folder → Open folder** to open that folder.
4. Use the printed baseline command to check that the three existing tests pass.
5. Send the initialization message, then wait for READY:

   ```text
   This is an isolated Sticky Notes integration demo. Reply READY only. Do not read or modify files and do not use tools yet.
   ```

6. Run `/sticky-connect` with your app's absolute bridge path in that Claude
   session. See [how to obtain the correct command](../docs/GETTING_STARTED.md#6-connect-this-session-and-select-its-note-group).
7. In the native app, select the imported group whose folder and short ID match
   Claude's **Sticky Notes connected** label. Keep global and group delivery on.

**Checkpoint:** the task has not been solved, Claude is connected, and the selected
note group is empty. Empty notes make Copy and Insert unavailable; that is expected.
A group from a previous run belongs to that previous session, even if both folders
are named `repository`.

For recording, finish setup first. Place the yellow window beside Claude, show the
selected group, and hide unrelated windows, account details and chat lists. Keep
Terminal ready in the fresh task directory. The [run of show](#recording-run-of-show)
below starts from this point.

## 2. Add four separate requirements

**Where:** yellow Sticky Notes window → bottom-left **Add**.

Click Add once, then paste the first requirement into the new item. Repeat for the
other three. Use four items, not one item containing the whole block:

**Item 1**

```text
Use only the Python standard library. Do not add dependencies.
```

**Item 2**

```text
Keep the public function signature parse_duration(text) unchanged.
```

**Item 3**

```text
Return integer seconds. Invalid input must raise ValueError.
```

**Item 4**

```text
Finish your response with: Sticky Notes demo complete.
```

<img src="../docs/images/demo/02-four-instructions.png" alt="Separate requirements in the yellow note window, with Add, Copy and Insert controls at the bottom" width="420">

*The fourth item continues below the visible area in this capture. Scroll inside
the note list to check its full text. Edits save automatically; there is no Save button.*

**Checkpoint:** all four items exist, the app reports no save error, and the selected
group is the one connected to this Claude session. The fourth item gives the demo
an easy-to-see result; it is not part of the parser's code tests.

**Suggested narration:** “The user chooses the requirements. Each one can be edited
or removed separately.”

## 3. Put the coding task in Claude's input box

**Where:** Claude → input box in the connected Code session.

Paste this task into Claude, not into the yellow note window:

```text
Implement TASK.md in the current task directory. Run python3 -m unittest test_existing acceptance -v. Do not modify the tests or files outside this task directory. Work directly without subagents.
```

Press **Shift + Enter twice** at the end to leave a separator for the appended
notes. Do not send yet. The bridge appends the block as-is, without adding its own
separator.

<img src="../docs/images/demo/03-task-before-insert.png" alt="Claude's unsent input contains only the coding task; the footer shows Sticky Notes connected" width="900">

**Checkpoint:** the task is still in the editable input box. There is no
`User-pinned instructions:` block yet. The connected-session label below the input
matches the selected native group.

**Suggested narration:** “I enter the coding task here. The requirements are still
in the note window.”

## 4. Insert the notes and inspect the draft

**Where:** yellow Sticky Notes window → bottom **Insert**, then Claude's input box.

In manual mode, use **Insert** for each draft that needs the notes. You can review the text before pressing **Send**.

1. Click Insert once and wait for the draft to update.
2. Check that the original task remains in Claude's input box.
3. Look for `[sticky-notes:…]`, `User-pinned instructions:`, all four requirements,
   and the closing `[/sticky-notes:…]` marker.
4. Verify the text before sending.

<img src="../docs/images/demo/04-task-after-insert.png" alt="The same unsent Claude draft now contains the task followed by all four pinned instructions inside a marked block" width="900">

*The UUID identifies your note group. Insert sends the notes to the chat linked to that group.*

**Checkpoint:** both the task and the current notes are visible in the unsent draft.
The agent has not started another turn. Optionally click Insert again: an identical
block should report **already present**, with one copy still in the input box.

**Suggested narration:** “Insert adds the current requirements to this conversation.
I can review the message before sending it.”

## 5. Send the task and show the coding result

**Where:** Claude → **Send** control beside the input box.

Click Send after inspecting the draft. Wait for the agent to finish before sending
another message. The Send button appears beside the draft.

When the run finishes, inspect the code change and test output. The expected result
is **all seven tests pass**: three existing tests and four acceptance tests. The
reply should also end with **Sticky Notes demo complete.**

<img src="../docs/images/demo/05-coding-result.png" alt="Recorded coding reply describes the duration parser change, reports all seven tests passing, and ends with Sticky Notes demo complete" width="900">

**Checkpoint:** `duration.py` contains the change, the requested tests ran, and the
reply uses the first requested ending. Next, run the tests yourself.

**Suggested narration:** “The agent changed the parser and ran the tests. Its reply
also follows the requirement I added to the note.”

## 6. Verify the task independently

**Where:** Terminal in the **Fresh coding workspace**.

Use the full path printed by `demo/prepare.py`:

```sh
cd "/paste/the/printed/fresh/workspace/path/here"
python3 -m unittest test_existing acceptance -v
```

Replace that placeholder with your own folder. The final lines should report
`Ran 7 tests` and `OK`. Before implementation, the same suite intentionally fails
with three errors; it is the final result that must pass.

Also compare `TASK.md`, `test_existing.py` and `acceptance.py` with the originals in
`demo/sample-project/`. For example, from a **second Terminal tab at the Sticky
Notes repository root**, replace the path below and run:

```sh
STICKY_DEMO_DIR="/paste/the/printed/fresh/workspace/path/here"
for file in TASK.md test_existing.py acceptance.py; do
  diff -u "demo/sample-project/$file" "$STICKY_DEMO_DIR/$file"
done
```

If the command prints nothing, all three files are unchanged. Open `duration.py` to review the implementation.

**Checkpoint:** seven tests pass independently and the task/test files are unchanged.
## 7. Change the fourth note

**Where:** yellow note window → fourth item's text.

Keep the first three items. Replace only the fourth with:

```text
Finish your response with: Updated note received.
```

<img src="../docs/images/demo/06-edited-note.png" alt="The fourth instruction has changed to Finish your response with Updated note received" width="420">

*The footer can still display the previous Insert receipt. Editing a note saves a
edited text locally; it does not update a draft or send that saved text by itself.*

**Checkpoint:** the fourth item now contains the new ending. Wait for the save to
complete before continuing.

**Suggested narration:** “Now I change one requirement. I will insert the saved notes
into the next message.”

## 8. Insert the saved notes and send a follow-up

**Where:** Claude input box → native Insert → Claude Send.

Paste this follow-up into the empty Claude input box:

```text
Without changing any files or using tools, briefly confirm that the coding task is complete.
```

Add two line breaks with Shift + Enter, click Insert, then check that the appended
fourth item says **Updated note received.** Review and Send. If an older marked block
is still in this unsent draft, remove that whole old block first, preserving your
task text. The bridge refuses to overwrite different note text automatically.

<img src="../docs/images/demo/07-updated-reply.png" alt="The follow-up reply ends with Updated note received, matching the revised fourth instruction" width="900">

**Checkpoint:** the next reply ends with **Updated note received.**

**Suggested narration:** “The next reply uses the updated requirement.”

## 9. Pause this group, then resume

**Where:** the bottom **…** menu beside Add, Copy and Insert. This is different
from the **…** menu beside an individual item.

1. Open the bottom menu and choose **Pause this conversation**.
2. Show the footer **This note group is paused** and the disabled Insert button.
3. Open the same menu and choose **Enable this conversation** to resume.

<img src="../docs/images/demo/08-paused.png" alt="Paused note group with This note group is paused in the footer and Insert disabled" width="420">

**Checkpoint:** notes remain visible while paused; Insert becomes available again
after resuming. Pause does not delete text already in a draft or chat history.
There is no need to send another model turn to demonstrate this control.

**Suggested narration:** “I can stop delivery for this conversation without deleting
its requirements.”

## 10. Delete an item and recover it

**Where:** fourth item's **…**, then the bottom **… → Delivery & history…** menu.

1. Open the **…** beside the fourth item and choose **Delete instruction**.
2. Confirm the item disappears.
3. Open the bottom **… → Delivery & history…**.
4. Scroll down to **Recover previous notes**.
5. Expand **Delete instruction · 4 items before change** using its disclosure arrow.
6. Check the four saved items and click **Restore these notes**.
7. Click **Done** and confirm the fourth item is back in the yellow window.

<img src="../docs/images/demo/09-restore-history.png" alt="Recovery history expanded to show four instructions before deletion and the Restore these notes button" width="720">

**Checkpoint:** the restored list includes **Updated note received.** Restoration
replaces this group's instruction list, not just the last deleted item. The upper
sections of this sheet show Codex-specific delivery information; use the visible
Claude draft to demonstrate Claude delivery. History works for this Claude group.

**Suggested narration:** “If I delete a requirement by mistake, I can restore an earlier version.”

## 11. Optional: compare Copy and Insert

**Where:** yellow note window and an empty Claude input box.

1. Click **Copy** in Sticky Notes.
2. Click the intended Claude input box.
3. Press **Command + V** and inspect the note block. Do not send it.
4. Clear that draft, then click **Insert** once to show the same block through the
   connected-session path. Inspect it and clear the draft again before finishing.

**Copy** works with any chat. **Insert** uses the connection you set up earlier. With the group already selected, it takes one click to fill the draft with Insert and three actions with Copy.

## Recording run of show

Finish installation and step 1 before recording. Allow roughly 5–7 minutes plus
variable model response time; rehearse against your own presentation time limit.

| Segment | Show | Simple explanation |
| --- | --- | --- |
| Opening | Connected session and matching native group | “These requirements belong to this conversation.” |
| Edit | Add the four separate items | “The user controls which requirements stay active.” |
| Deliver | Task-only draft, then Insert and the full note block | “The current list is visible before I send.” |
| Run | Send, code change and seven passing tests | “The agent completes the supplied task.” |
| Update | Edit item four, Insert into the next message, show the new ending | “Changed requirements are used on the next turn.” |
| Controls | Pause/resume, delete/restore | “The list can be paused and recovered.” |
| Close | Optional Copy comparison and a clean empty draft | “Claude uses Insert; Codex hooks and MCP are separate delivery paths.” |

For a recorded walkthrough, start with the first two screenshots in the
[installation guide](../docs/GETTING_STARTED.md), then follow the images in this guide.

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| Only Settings is visible | Menu-bar icon → Show note, or Command + 1 while Sticky Notes is active. |
| Slash command is unknown | Confirm Sticky Notes Bridge is Added, then create a new compatible Code session. |
| No matching group | Check the bridge path and keep the native app open. Select the group linked to this chat. |
| Sidebar switch leaves old notes visible | Select the chat in the Sticky Notes window. |
| Insert is disabled | Add nonempty notes, finish saving, check both enable switches and select a Claude-bound group. |
| Insert reports no live adapter | Reconnect in the intended session with the same bridge path. A heartbeat older than ten seconds is rejected. |
| Insert says a different block is present | Remove the old marked block from the unsent draft, preserve the task text, and Insert again. |
| Insert reports an uncertain write | Check whether the notes are already in the draft before trying again. |
| Footer still shows an old successful Insert | Check the current draft after the next Insert. |
| Tests cannot import `duration` | Run them inside the printed fresh workspace, where `duration.py` lives. |
| Starter fails acceptance tests | Expected before implementation. The final run should pass all seven tests. |
| Task is already solved | Run `python3 demo/prepare.py` again and connect a new session in the new folder. |
| Reply does not use the updated ending | Check the saved note and the notes in the sent message. Retry with the correct current instructions and record what happened. |

To finish, clear the remaining demo draft and run `/sticky-disconnect`. To repeat the task, use a new copy of the starter and a fresh chat.

[Automatic Claude delivery](../docs/CLAUDE_AUTOMATIC.md) · [MCP tools](../development/integrations/codex-mcp/README.md) · [Codex hooks](../docs/SETUP.md)
