# Engineering verification

## December 3, 2026 Claude Desktop rehearsal

The [native Claude workflow](../results/claude-demo/README.md) completed with a real
desktop session: explicit connection, draft Insert without sending, duplicate
protection, coding and seven independently passing tests, updated requirements,
pause/resume, delete/restore history, and actual OS Copy/Paste. Tests and task files
retained their starter hashes. The [recording script](../demo/CLAUDE_RECORDING.md)
contains the exact repeatable procedure.

`claude plugin validate` passed on installed Claude Code **2.1.273** after fixing
the unsupported lifecycle event and helper placement rejected by the host's
capability analysis. All **19** mocked bridge tests passed, including the added
`classic.SessionEnd` regression. The complete `bash scripts/check.sh --all` then
passed with **161 local tests/checks**, including native build and both probe
build/test suites. This count excludes the seven live coding acceptance tests.

Claude Insert uses Mods APIs; it is not automatic per-turn injection or MCP. The
Copy/Paste versus Insert comparison records real draft behavior and action counts,
not human speed or an accuracy gain. No compaction experiment was run. The dated
Codex rehearsal below is a separate, earlier result with its original UI limits.

## December 3, 2026 coding rehearsal

`bash scripts/check.sh --all` passed again: the existing 160 local checks remain
separate from the new model runs. The native app's Connection screen also passed
all five local checks.

- [Native-note coding path](../results/native-coding/README.md): UI-authored notes,
  installed hooks and real code generation; explicit and automatic conditions each
  passed all seven tests in fresh task directories.
- [Isolated delivery pilot](../results/delivery-pilot/README.md): three real coding
  runs per condition, all passing. Identical starter hashes, fixed model/effort,
  independent test execution, exact delivery verification and shared code outputs.
- [New runners and protocol](../experiments/CODING_PILOT.md): raw reports stay local;
  allowlisted results contain no host paths, session IDs or raw model messages.

The explicit-message baseline was assembled programmatically. Native Copy showed
success, but actual OS paste was not verified. Codex desktop UI control was denied;
later native-control calls timed out. Full Details/history/pause UI rehearsal
therefore remains partial. No human timing study or real compaction experiment was
performed. Historical verification records follow.

## November 15, 2026 repository audit

The existing full local suite passed again. The evaluation/scoring, safe-export and
live-test-isolation tests subsequently passed as an 18-test suite. Combined local
coverage is **160 tests/checks** (the previous 142 plus those 18), separate from the
95-invocation engineering evaluation and the four real Codex model turns below.

| Check | Observed result | Scope |
| --- | --- | --- |
| Existing native and adapter suites | Passed | Same 142 checks listed in the earlier record. |
| New evaluation/export/isolation tests | 18 passed | Reject misleading scores, raw/unrelated export data and non-isolated live tests. |
| Engineering evaluation | 95 / 95 expected outcomes | 19 synthetic scenarios x 5 repeats; no model or compaction event. |
| Analysis replay | Identical JSON metrics/observations | Regenerated summaries from the committed recorded rows. |
| Clean source-copy build/core suite | Passed, 126 checks | Copied only distributable source into a new directory; no build cache, notebook, receipt or host settings copied. Used the same machine's toolchain. |
| Live Codex fixture smoke | 4 / 4 passed | Initial note, revision, fresh-thread pause and explicit fixture MCP list/read. |

The live run used Codex `0.169.0-alpha.11.1`, resolved model `gpt-6-astra` and low
requested effort. It verified that only fixture hooks were enabled in the temporary
test process; persistent host settings were not changed. See [live evidence](../results/live-smoke/README.md)
and [engineering results](../results/engineering/README.md) for outputs and limits.

The smoke helper now derives isolation from the current hook inventory, rather than
positions in an old installation receipt. An earlier attempt exposed that weakness
and is excluded from the shared live result. No test groups were imported into the
real notebook. Only the corrected, verified-isolated run is reported above.

Full native UI click-through, the actual coding walkthrough and installation on
another machine remain pending. There was no real compaction experiment. The
[rubric audit](REPOSITORY_RUBRIC.md) maps these limits to the requested deliverables.

The clean-copy check ran `bash scripts/check.sh --core` from that copy. It establishes
that the core command does not depend on the development notebook or existing build
products; it does not establish a new user's account setup or a fresh-machine install.

## November 7, 2026 implementation checks

Recorded on November 7, 2026 for the connection, delivery-details and edit-recovery update.

| Check | Result | What it establishes |
| --- | --- | --- |
| Native build | Passed | Updated macOS executable and development app were built. |
| Swift self-checks | 54 passed | Includes edit-history persistence, coalescing, restoration/isolation, snapshot identity/digest checks and byte boundaries. |
| Codex Python tests | 32 passed | Includes external repository scope, explicit replacement, local diagnostics and custom-notebook binding. |
| Swift/Python payload comparisons | 10 passed | Native preview byte counts and text match actual hook formatting, including Unicode and 2,000-byte boundaries. |
| Demo hook subprocess checks | 9 passed | Actual hook executable handles update/delete, isolation, pause, Manual mode, oversize and scope with synthetic events. |
| Demo starter baseline | 3 passed | Existing behavior runs before an agent tackles the demo task. |
| MCP tests | 8 passed | Includes prevention of deleted/history note leakage through MCP. |
| Claude mocked tests | 18 passed | Local draft protocol behavior only. |
| UI probe Node/Python tests | 5 / 3 passed | Local bridge and transport contracts only. |

The full local suite passed; the subsequently added MCP history-exclusion test also
passed with its complete MCP suite. Total: 142 tests/checks across the listed suites.

Reproduce with `bash scripts/check.sh --all` after preparing the dependencies in
[the development guide](../development/README.md). These commands make no model calls.
The demo's four acceptance tests are deliberately excluded: three error on the untouched
starter because hours and spaced/uppercase units are the task to implement. Run them
after the agent completes the task, as explained in [the demo guide](../demo/README.md).

The read-only doctor passed against the existing local installation. No live hook trust,
new external-repository installation, model turn, or real compaction experiment was run
for this update. Historical Codex live evidence remains documented separately in
[verification status](../development/docs/codex_integration.md).

The updated native window was opened with isolated sample data and its byte count,
Details control and disabled Codex Insert were observed. Further interactive checking
was interrupted by a ScreenCaptureKit capture error. Full click-through validation of
Connection and recovery remains outstanding. Existing README screenshots show the
earlier layout; they are not claimed as screenshots of these new controls.

The user notebook and installed host configuration were not modified by this update.
Restart an existing native app process to use the rebuilt executable. Source changes
leave the injection hook and its configuration generator unchanged, so their historical
smoke source hashes are unaffected.

## Claude Automatic, December 7, 2026

Bridge 0.3.0 adds opt-in automatic context at user submission. The 48 Node checks
cover the existing Insert path plus fresh automatic reads, exact session/project
binding, independent group selection, pause/empty gates, duplicate/stale blocks,
UTF-8 limits, background-event exclusion, disconnect races, and downstream errors.
One test through Claude Code 2.1.335's real Mods dispatcher verifies opt-in,
context propagation, unchanged task text, no draft edit, and opt-out.
`claude plugin validate` succeeds on that version. The native app builds and its
54 local self-checks pass. See [commands and evidence limits](CLAUDE_AUTOMATIC.md).

The [live Desktop rehearsal](../results/claude-automatic/README.md) subsequently
verified the installed v0.3.0 plugin with real model responses: a plain baseline,
then automatic delivery of four native notes, then a saved marker edit used by the
next message. Neither automatic turn used Insert. Both reported `context_accepted`;
the actual responses met all four requirements (83 and 81 body words). Final
`/sticky-status` confirmed Automatic ON and the accepted delivery. These are
observed UI/model checks, separate from the fixture suite. Earlier Insert, coding,
and Codex results are unchanged; no real compaction experiment was run.
