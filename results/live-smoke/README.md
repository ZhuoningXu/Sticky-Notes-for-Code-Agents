# Checking note delivery in Codex

We saved a code in a note and asked Codex to repeat it. After we changed the code, the next reply used the new value. We then paused delivery and asked again in a fresh chat so the earlier code was out of context.

| Check | Reply | Time |
| --- | --- | --- |
| First note | `PIN-9CA595BAC9A3` | 3.0 s |
| Edited note in the same chat | `PIN-BA41F1050577` | 2.0 s |
| Delivery paused in a new chat | `NO_PINNED_CODE` | 3.9 s |
| MCP read in Manual mode | `MCP-64F234E9DB89` | 11.6 s |

All four replies matched the expected values. For the last reply, Codex called `list_note_groups` and then `read_pinned_notes`.

We used Codex `0.169.0-alpha.11.1` and `gpt-6-astra` at low reasoning effort. Times include the model turn and local processing. The [run data](report.json) includes the prompts, expected values, and tool calls.

## Reproduce

Follow the [Codex setup guide](../../docs/SETUP.md#3-verify-in-isolated-codex-test-chats). Each run generates new codes. To export the replies, run

```sh
python3 experiments/export_live_smoke.py \
  --input development/.runs/codex-smoke/report.json \
  --output development/.runs/live-summary.json
```
