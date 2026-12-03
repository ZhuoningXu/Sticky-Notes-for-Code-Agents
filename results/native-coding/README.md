# Native-note coding rehearsal — December 3, 2026

The core path worked: **native note editing → installed Codex hook → real code
changes → independent tests**. The complete desktop click-through is still only
partially verified. See the [machine-readable result](report.json).

Three requirements were entered into the running macOS app in a newly connected,
disposable `auto-1` group. The UI showed **397 / 2,000 bytes** and saved status.
The Connection screen passed all five local setup checks. The real notebook was
edited only through the native UI; unrelated groups were left unchanged.

| Condition | Requirement delivery | Coding result | Turn time |
| --- | --- | --- | --- |
| Explicit user message | Exact saved note block assembled by the evaluation client; hook status `empty` | 7/7 tests; only `duration.py` changed | 32.419 s |
| Automatic hook | No notes in the user message; `context_prepared`, exact 397-byte snapshot | 7/7 tests; only `duration.py` changed | 25.567 s |

Both runs used fresh copies of the same starter, different real Codex sessions,
`gpt-6-astra`, and low reasoning effort. Each session first received the same
neutral READY message to register its hook. Tests and TASK.md were checked by hash
before the evaluator ran the tests independently. Both outputs kept
`parse_duration(text)`, used only `re` from the standard library, and passed the
integer-result and invalid-input checks. The untouched starter had three expected
acceptance errors.

Codex's own `hook/completed` event contained the exact prepared context in the
automatic turn. The explicit-message turn's host event contained no added context.
This host acknowledgement is checked separately from the adapter's saved status.

The native Copy button was clicked and showed its success message. An actual OS
paste was **not** verified: the in-app browser used a separate virtual clipboard,
and subsequent native-control calls timed out. The explicit-message condition
therefore used the exact saved text programmatically. Model turns were sent using
the official Codex app-server interface, not the Codex desktop composer. These
times measure coding turns, not human effort or copy/paste speed.

## Observed UI coverage

| Step | Observation |
| --- | --- |
| Native app open; Connection diagnostics | Passed; all five local checks green |
| Exact test group | Verified by its `auto-1` working-directory footer and actual session binding |
| Add and save three instructions | Passed; text and byte count inspected |
| Automatic delivery and code result | Passed through the real installed hook and app-server |
| Copy button | Success message observed; cross-app paste not completed |
| Details snapshot screen | Not observed during this rehearsal; snapshot verified from hook evidence |
| Edit → next-turn delivery, delete → history restore | UI steps not completed during this rehearsal |
| Pause, group isolation, long-note warning | Full UI walkthrough not completed during this rehearsal |
| Claude desktop access | Input focus verified; no Claude plugin or model-turn validation |

The separate [six-run delivery pilot](../delivery-pilot/README.md) uses disposable
fixture notes. Neither result is a human user study, a large-repository benchmark,
or a context-compaction experiment. A presenter should still rehearse the remaining
UI controls using the [live checklist](../../docs/LIVE_DEMO_CHECKLIST.md).

Raw prompts, session IDs, notebook backups and host events remain in the ignored
local run directory. Shared JSON exports only known task text, hashes, statuses,
counts and timings. The [observed automatic implementation](auto-duration.py) and
[explicit-message implementation](explicit-duration.py) are included as outputs,
not as replacements for the deliberately incomplete starter.
