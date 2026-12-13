# Python duration parser · explicit and automatic delivery

Both delivery paths completed the task in all three repetitions. Automatic runs
received the notes through the real Codex hook while their user messages contained
only the task. Explicit-message runs received the same note text directly in the
user message, with automatic delivery disabled for the fixture notebook.

| Measure | Explicit note block in user message | Automatic hook |
| --- | --- | --- |
| Fresh coding runs | 3 | 3 |
| Runs passing all 7 tests | 3/3 | 3/3 |
| Exact expected delivery verified | 3/3 | 3/3 |
| Public function signature preserved | 3/3 | 3/3 |
| Test/task files unchanged | 3/3 | 3/3 |
| Standard-library-only output | 3/3; only `re` imported | 3/3; only `re` imported |
| Median model-turn duration | 26.403 s | 26.048 s |

| Execution order | Condition | Turn duration | Tests |
| --- | --- | --- | --- |
| 1 | Explicit 1 | 27.521 s | 7/7 |
| 2 | Automatic 1 | 23.567 s | 7/7 |
| 3 | Automatic 2 | 26.048 s | 7/7 |
| 4 | Explicit 2 | 21.883 s | 7/7 |
| 5 | Explicit 3 | 26.403 s | 7/7 |
| 6 | Automatic 3 | 26.460 s | 7/7 |

The model was `gpt-6-astra` with low effort, using Codex
`0.171.0-alpha.13.2` on macOS arm64. Each run started with a new source copy and a
new session. All runs used the same starter, task and test files. An independent process
ran the original tests after verifying that the model had not changed them. All
six runs modified only `duration.py`. Automatic snapshots were 397 UTF-8 bytes;
explicit-message runs produced `manual_mode` skip events and no snapshot.
The exporter also checks the host's `hook/completed` events: automatic context must
exactly match the snapshot, and explicit-message turns must have no added context.

The runner assembled the explicit note block from the same fixture used by the hook. The ranges overlapped (21.883–27.521 s and 23.567–26.460 s). Times cover the model turn. The [native coding example](../native-coding/README.md) uses notes entered in the app.

- [Protocol and reproduction commands](../../experiments/CODING_PILOT.md)
- [Machine-readable result](report.json)
- [All six generated implementations](outputs/)
- [Starter task and original tests](../../demo/sample-project/)
