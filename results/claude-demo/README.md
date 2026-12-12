# Claude Desktop coding example

Clicking **Insert** added four instructions to the Claude Desktop Code draft. We reviewed the draft and pressed **Send**. Claude changed `duration.py` and the solution passed all seven tests. The original task and test file hashes matched.

[Repeat the coding example](../../demo/CLAUDE_RECORDING.md)

## Environment

- macOS 27.2.1, arm64; Python 3.9.6; Node v26.7.0.
- Sticky Notes Bridge **v0.2.0**, installed using Claude Desktop's plugin upload UI.
- Claude Desktop **18.19841.1**; installed CLI validator: Claude Code **2.1.273**. The selected desktop model was
  displayed as **Fable 5.1 High**; no underlying model identifier was exposed.
- Model access through an existing subscription.
- One new session in a disposable copy of [the starter](../../demo/sample-project).
  The native app imported the session after the explicit `/sticky-connect` command.

## Observed steps

| Step | Actual result |
| --- | --- |
| Plugin installation | Claude showed **Sticky Notes Bridge v0.2.0 — Added**. |
| Explicit connection | `/sticky-connect` was handled as a plugin command. A live heartbeat and matching native group appeared. |
| Native editing | Four requirements were entered as separate items in the selected Claude group. |
| First Insert | The four-item marked block appeared in Claude's unsent draft; the conversation had not started a new model turn. |
| Duplicate Insert | The adapter reported “already present”; the draft retained one copy. |
| Coding turn | After clicking Send, Claude changed the implementation and reported seven passing tests. |
| Independent check | Seven tests passed again; `TASK.md`, `test_existing.py` and `acceptance.py` were unchanged. |
| Visible response requirement | The coding reply ended with **Sticky Notes demo complete.** |
| Edit and reinsert | The fourth note was changed; the updated block appeared in the next draft. The sent follow-up ended with **Updated note received.** |
| Pause/resume | Paused group label and disabled Insert were observed; resuming re-enabled Insert. |
| Delete/restore | The fourth note was deleted in the UI and restored from the pre-deletion history snapshot. |
| Manual OS Copy/Paste | Native Copy → click the real Claude composer → ⌘V produced the expected four-item block. It was not submitted. |
| Insert comparison | After clearing that draft, Insert produced the same block again, without submitting. |

Four real Insert requests produced successful receipts: three appends and one
duplicate-block acknowledgement. UI observations corroborated their draft behavior.
The transcript remained in the local demo chat. Public artifacts below omit real
session IDs, account information, local paths and unrelated notebook content.

## Inputs and outputs

The coding request asked Claude to implement `TASK.md`, run
`python3 -m unittest test_existing acceptance -v`, leave tests and files outside
the task directory unchanged, and work without subagents. Its pinned requirements
were standard-library-only code, an unchanged `parse_duration(text)` signature,
integer results / `ValueError` for invalid input, and the final response phrase.
Exact repeatable prompts are in the recording guide.

- [Generated implementation](duration.py)
- [Independent test output](test-output.txt)
- [Sanitized observations, hashes and receipt outcomes](report.json)

## Copy and Insert

With the group selected, **Copy → focus composer → ⌘V** took three actions. **Insert** took one click. Both put the same four instructions in the draft for review before Send.

For other delivery paths, see [automatic Claude delivery](../claude-automatic/README.md), the [six-run Codex comparison](../delivery-pilot/README.md), and [MCP access](../live-smoke/README.md).
