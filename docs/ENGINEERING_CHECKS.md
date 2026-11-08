# Engineering verification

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
