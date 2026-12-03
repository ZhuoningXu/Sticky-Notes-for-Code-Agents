# Small coding delivery pilot — December 3, 2026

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
new session. Starter/task/test hashes match across runs. An independent process
ran the original tests after verifying that the model had not changed them. All
six runs modified only `duration.py`. Automatic snapshots were 397 UTF-8 bytes;
explicit-message runs produced `manual_mode` skip events and no snapshot.
The exporter also checks the host's `hook/completed` events: automatic context must
exactly match the snapshot, and explicit-message turns must have no added context.

**This is a delivery-path pilot, not a human Copy/Paste study.** The baseline note
block was assembled by the runner, so no copying mistakes or human times were
measured. Notes came from an isolated fixture notebook. Actual native app editing
and installed-hook use were checked separately in the
[native coding rehearsal](../native-coding/README.md).

This is one small task repeated three times per condition, not six different
repository issues. There was no no-note control. Coding success alone cannot show
that the notes were necessary, because ordinary agent behavior or the task/tests
may already imply the same requirements. The tiny timing difference does not
establish a speed advantage. Real context compaction was not tested.

- [Protocol and reproduction commands](../../experiments/CODING_PILOT.md)
- [Machine-readable result](report.json)
- [All six generated implementations](outputs/)
- [Starter task and original tests](../../demo/sample-project/)

The useful engineering result is that automatic delivery reached the model and
supported the same successful task outcome as a correctly prepared explicit note
block. User-effort savings remain a workflow expectation, not a measured result.
