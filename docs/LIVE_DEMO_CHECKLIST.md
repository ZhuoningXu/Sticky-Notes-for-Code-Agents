# Live demo acceptance record

The [Claude Desktop recording route](../demo/CLAUDE_RECORDING.md) now has a
[completed observed rehearsal](../results/claude-demo/README.md), including actual
Insert, coding/tests, updates, pause/resume, history and OS Copy/Paste. The template
below is specifically for the **Codex automatic-hook** workflow; Claude results
do not automatically check off Codex-only items.

The [December 3 rehearsal record](../results/native-coding/README.md) contains
actual results, including the successful coding path and the remaining UI steps.
It does not turn the unchecked template below into observed passes.

Use this with the [coding walkthrough](../demo/README.md). The record below is a
template: unchecked items are **not observed passes**. Copy it to an ignored local
run directory, fill it during rehearsal, and share a sanitized result afterward.

## Record the environment

- Date, OS/architecture, source commit, Swift/Python versions:
- Codex version and selected model (write `not exposed` if unavailable):
- Whether this is a fresh installation or the existing development machine:
- Subscription/API quota used; measured usage/cost, or `not measured`:
- Demo workspace created with `python3 demo/prepare.py`:
- Live presentation or clearly labeled backup recording:

## Observe, do not infer

- [ ] Build/open the actual native app; one process per notebook.
- [ ] Connection → Check local setup passes for the working repository.
- [ ] Connect the exact test chat; select the matching note group manually.
- [ ] Enter the three demo instructions and enable Automatic + both switches.
- [ ] Submit the coding task without copying those instructions into the message.
- [ ] Details shows the correct bound group and this turn's prepared note snapshot.
- [ ] Review actual code changes and the unchanged public function signature.
- [ ] Run existing + acceptance tests; record exit code, test count and failures.
- [ ] Edit an instruction; the next submission's snapshot contains the new text.
- [ ] Delete an instruction and restore the intended history snapshot through the UI.
- [ ] Pause delivery, submit again, and inspect the skip status. Earlier context is not erased.
- [ ] Switch note groups manually and verify their separate contents.
- [ ] Exercise a long-note warning and recover by shortening it.

## Capture outcomes

| Observation | Result and evidence |
| --- | --- |
| Coding task and actual tests | Not run in this record |
| Connection/Details/history UI | Not run in this record |
| Errors and recovery | Not run in this record |
| Setup workarounds | Not run in this record |
| Limitations visible during rehearsal | Not run in this record |

The four live verification-code checks are separate evidence. They do not complete
this coding/UI checklist. Screenshots of an earlier app build and local synthetic
events also cannot complete it. Real compaction testing is intentionally excluded.
