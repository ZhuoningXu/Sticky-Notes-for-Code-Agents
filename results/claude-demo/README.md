# Copy and Insert in Claude Code

We put the same four instructions into a Claude Code draft twice. We started with the note group selected and stopped counting when the instructions appeared in the draft.

| Method | Steps | Actions |
| --- | --- | --- |
| Copy | Click **Copy**, focus the Claude draft, press **⌘V** | 3 |
| Insert | Click **Insert** | 1 |

Both drafts contained the same text. Clicking **Insert** again left one copy in the draft. We reviewed the draft before pressing **Send**.

## Coding task

The first three notes asked Claude to use the Python standard library, keep the signature of `parse_duration(text)`, and return integer seconds or raise `ValueError`. The fourth specified the last line of the reply.

Claude changed only [duration.py](duration.py). We reran the [seven tests](test-output.txt) from the [starter project](../../demo/sample-project/) and all passed. The reply ended with **Sticky Notes demo complete.** After we edited the fourth note and clicked **Insert** again, the next reply ended with **Updated note received.**

We used the Code tab of Claude Desktop `18.19841.1` with Sticky Notes Bridge `0.2.0` and the model labeled **Fable 5.1 High**. The [run data](report.json) includes the environment, draft actions, and checks for duplicate notes, pause, and restore.

[Follow the illustrated demo](../../demo/CLAUDE_RECORDING.md) · [Try automatic delivery](../claude-automatic/README.md)
