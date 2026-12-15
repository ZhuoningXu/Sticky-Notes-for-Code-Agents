# Using notes from the macOS app in Codex

We saved three requirements in Sticky Notes and gave Codex the same [parser task](../../demo/sample-project/TASK.md) in two new chats. In one chat, the script put the saved text above the task. In the other, the script sent the task alone and the Codex hook supplied the notes.

| How Codex received the notes | Tests passed | Turn time | Solution |
| --- | --- | --- | --- |
| In the message | 7/7 | 32.4 s | [duration.py](explicit-duration.py) |
| Through the hook | 7/7 | 25.6 s | [duration.py](auto-duration.py) |

Both solutions changed only `duration.py`, kept the `parse_duration(text)` signature, and used the standard library's `re` module. The hook added 397 bytes in the second chat and none in the first.

The [run data](report.json) includes the instructions, prompt, and timings for both Codex app-server runs with `gpt-6-astra` at low reasoning effort. The [six-run comparison](../delivery-pilot/README.md) uses the same task with a test notebook.
