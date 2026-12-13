# Coding with notes from the macOS app

We compared the installed Codex hook with a message containing the saved notes. Both solutions passed seven tests. See the [run data](report.json).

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
neutral READY message to register its hook. We checked that the tests and TASK.md were unchanged
before the evaluator ran the tests independently. Both outputs kept
`parse_duration(text)`, used only `re` from the standard library, and passed the
integer-result and invalid-input checks. The untouched starter had three expected
acceptance errors.

Codex's own `hook/completed` event contained the exact prepared context in the
automatic turn. The explicit-message turn's host event contained no added context.
This host acknowledgement is checked separately from the adapter's saved status.

The native Copy button displayed a success message. The browser and desktop used different clipboards, so the evaluation client assembled the explicit message from the saved text. Both runs used the Codex app-server. Times cover the coding turn.

## Observed UI coverage

| Step | Observation |
| --- | --- |
| Native app open; Connection diagnostics | Passed; all five local checks green |
| Exact test group | Verified by its `auto-1` working-directory footer and actual session binding |
| Add and save three instructions | Passed; text and byte count inspected |
| Automatic delivery and code result | Passed through the real installed hook and app-server |
| Copy button | Success message observed |

The separate [six-run delivery pilot](../delivery-pilot/README.md) uses disposable
fixture notes. The [Claude manual rehearsal](../claude-demo/README.md) records
Copy/Paste, Insert, editing, pause, and history restore in that client. Use the
[live checklist](../../docs/LIVE_DEMO_CHECKLIST.md) to record a new rehearsal.

Raw prompts, session IDs, notebook backups and host events remain in the ignored
local run directory. Shared JSON exports only known task text, statuses,
counts and timings. The [observed automatic implementation](auto-duration.py) and
[explicit-message implementation](explicit-duration.py) are included alongside the [starter](../../demo/sample-project/).
