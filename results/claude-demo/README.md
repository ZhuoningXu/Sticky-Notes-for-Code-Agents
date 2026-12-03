# Claude Desktop live demo — December 3, 2026

The native macOS note window was connected to a real Claude Desktop **Code** session.
Clicking **Insert** placed its instructions in that session's actual composer;
clicking Claude's **Send** then ran the coding task. Claude changed `duration.py`,
and an independent terminal run passed **all seven existing/acceptance tests**.
The test files and task specification matched their original SHA-256 hashes.

This is an observed engineering rehearsal on the existing development machine,
not a mock transport run, fresh installation study, or memory benchmark. Follow
the [recording walkthrough](../../demo/CLAUDE_RECORDING.md) to repeat it.

## Environment and loading fixes

- macOS 27.2.1, arm64; Python 3.9.6; Node v26.7.0.
- Sticky Notes Bridge **v0.2.0**, installed using Claude Desktop's plugin upload UI.
- Claude Desktop **18.19841.1**; installed CLI validator: Claude Code **2.1.273**. The selected desktop model was
  displayed as **Fable 5.1 High**; no underlying model identifier was exposed.
- Existing subscription/account; incremental cost and token consumption were not measured.
- One new session in a disposable copy of [the starter](../../demo/sample-project).
  The native app imported the session after the explicit `/sticky-connect` command.

Real engine validation found two loading problems in v0.1.0 despite passing mock
tests: an unsupported `session.end` lifecycle event and helper placement rejected
by capability analysis. V0.2.0 uses `classic.SessionEnd` and top-level helpers with
per-registration connection state. Engine validation and all 19 adapter mock tests
passed before the live run. The uploaded archive contained exactly the manifest,
hook configuration, `register.js`, and `protocol.js`.
The full repository local suite subsequently passed with **161 tests/checks**;
those local checks are separate from the seven live coding tests.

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
| Pause/resume | Paused group label and disabled Insert were observed; resuming re-enabled Insert. No model-memory erasure is claimed. |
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

## What the small comparison shows

In the observed desktop interaction, **Copy → focus composer → ⌘V** and **Insert**
both delivered the same current four-item note block. The former required three
UI actions and the latter one button click, after setup and with the note group
already selected. Both still required user review and Send. These counts exclude
setup, editing, window arrangement and waiting; no human timing study was conducted.

The separate [six-run coding pilot](../delivery-pilot/README.md) compared programmatic
explicit-message notes with automatic Codex hook delivery, with 3/3 successful
coding runs per condition. Do not rename that baseline “observed manual copying,”
and do not rename Claude Insert “automatic per-turn injection.” This desktop check
adds actual clipboard and draft evidence; it is not a controlled accuracy comparison.

## Boundaries

The rehearsal covered this recording workflow, not every menu/error path. Native
control briefly encountered ScreenCaptureKit errors; reselecting the existing
Claude app restored observation and the remaining steps completed. The floating
note window initially needed to be reopened manually. Both are documented in the
walkthrough rather than hidden behind a claim of a flawless unattended installation.

Sidebar-only following, automatic Claude injection, and Claude terminal/VS Code
composers were not verified. History worked, but the delivery-preview sections of
its sheet still use Codex-specific wording. This run did not exercise the MCP server;
its [previous real-client evidence](../live-smoke/README.md) remains separate.
There was no real compaction experiment, recording produced, or measured memory
improvement. The team still needs to record/present the demonstrated workflow.
