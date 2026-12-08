# Demo overview and supplied coding task

Show a small coding task with user-managed requirements, then demonstrate editing,
pausing, and recovering notes. This is an engineering workflow demo, not a memory
benchmark or a claim of improvement over another agent. Real compaction experiments
are deferred.

## Choose your route

| You want to… | Follow this path |
| --- | --- |
| Start from a fresh clone | [Install the app and Claude bridge](../docs/GETTING_STARTED.md), then the illustrated demo. |
| Run the visible desktop workflow | [Claude screenshot walkthrough](CLAUDE_RECORDING.md): exact clicks, prompts, expected results and troubleshooting. |
| Run a quick Claude demo without Insert | [Automatic article demo](../docs/CLAUDE_AUTOMATIC.md#short-beforeafter-check), with a delivery OFF / ON comparison and an optional saved-note update check. |
| Demonstrate automatic Codex delivery | [Codex setup](../docs/SETUP.md), then [the coding steps below](#prepare-a-live-coding-example). |
| Check local behavior without a model account | [Local rehearsal commands](#rehearse-local-behavior). |
| Record or explain the completed workflow | [Recording run of show](CLAUDE_RECORDING.md#recording-run-of-show). |

**For the verified desktop recording route, use [Claude Desktop](CLAUDE_RECORDING.md).**
Its [December 3 rehearsal](../results/claude-demo/README.md) completed native Insert,
actual coding, seven passing tests, note revisions, pause/resume, history recovery,
and OS Copy/Paste. That illustrated route uses explicit Insert, review, and Send.
Bridge 0.3.0 also passed a [December 7 automatic rehearsal](../results/claude-automatic/README.md)
with real responses and updated notes, without Insert. The Codex instructions below
use its separate automatic hooks.

**December 3 observation:** the native-note → installed-hook → real coding → tests
path passed. The [recorded rehearsal](../results/native-coding/README.md) separates
observed steps from incomplete UI controls. A [six-run delivery comparison](../results/delivery-pilot/README.md)
also passed; its explicit-message baseline was prepared programmatically, not by
observed OS copy/paste. See [reproduction commands](../experiments/CODING_PILOT.md).

Use the [live acceptance record](../docs/LIVE_DEMO_CHECKLIST.md) during rehearsal.
It is deliberately unfilled until the actual UI/coding steps are observed. The
[engineering evaluation](../experiments/README.md) and [live fixture checks](../results/live-smoke/README.md)
provide separate, reproducible evidence. See [resources/costs](../docs/RESOURCES.md)
before preparing account access for the live coding turn.

## Understand the supplied task

The [starter project](sample-project/) is a small duration parser using Python's
standard library. It is included in the repository; no dataset download or extra
Python package is needed.

| File | Role |
| --- | --- |
| [TASK.md](sample-project/TASK.md) | Add hours, uppercase units and spaces, keeping units in hours/minutes/seconds order. |
| [duration.py](sample-project/duration.py) | The starter the agent will modify; `parse_duration(text)` is its public function. |
| [test_existing.py](sample-project/test_existing.py) | Three existing tests that must continue to pass. |
| [acceptance.py](sample-project/acceptance.py) | Four acceptance tests for the requested behavior. |

Expected examples include `1h` → `3600` and `1H 2M 3S` → `3723`. The notes add
requirements about dependencies, the function signature and invalid input. The
Claude walkthrough adds a fourth, visible reply-ending requirement.

Always run `python3 demo/prepare.py` from the repository root to create a fresh
copy. Open the printed **Fresh coding workspace** in the agent and run tests
**inside that folder**. Do not ask the agent to edit the tracked starter directly.
Before implementation the three existing tests pass and the combined seven-test
suite reports three errors. After implementation all seven should pass, with the
task specification and test files unchanged.

For another rehearsal, run preparation again and connect a new session to its
new folder. The script preserves previous runs and never changes your notes or
host configuration. Its `--parent` option places a fresh copy under another
configured repository when needed for Codex hook scope.

## Rehearse local behavior

From the repository root:

```sh
bash scripts/check.sh --core
python3 demo/smoke.py --report development/.runs/demo-smoke.json
```

The smoke command runs the actual hook executable with disposable synthetic events.
It checks initial/updated/deleted notes, exact conversation isolation, global/group
pause, Manual mode, oversize errors, and repository scope. It never touches the real
notebook, changes host settings, starts a model, or tests compaction. The report's
timings are local hook process timings, not agent response times.

## Prepare a live coding example

**This route uses Automatic, not the native Insert button.** The illustrated
Claude route uses the same task but a different delivery method.

1. Complete [Codex setup](../docs/SETUP.md), then open Sticky Notes. In Settings →
   **Connection**, select the working repository and click **Check local setup**.
   The check reads local files; a real message is still needed to test host execution.
2. Create a disposable copy of the starter project:

   ```sh
   python3 demo/prepare.py
   ```

   This prints a new directory under `development/.runs/`. With hooks scoped to
   another repository, use `--parent /absolute/configured/repository`; it creates
   a fresh child directory and never overwrites an existing workspace.
3. Open a **new Codex chat with that printed directory as its working directory**.
   Keep the native app open. Copy **chat connection command** from Connection and
   ask that exact chat to run it as a tool. Select its newly registered note group.
   Do not bind a group by matching a title or by inventing a session ID.
4. Add three notes in the UI:

   - Use only the Python standard library. Do not add dependencies.
   - Keep the public function signature `parse_duration(text)` unchanged.
   - Return integer seconds. Invalid input must raise `ValueError`.

5. Choose **Automatic (Codex hooks)** and keep both delivery switches on. Confirm
   the byte count is below 2,000. In the copied project, the starter baseline passes:

   ```sh
   python3 -m unittest test_existing -v
   ```

6. Submit: **Implement TASK.md. Run the existing and acceptance tests. Do not modify
   the tests.** This is a real model turn using your configured account and quota.
   The starter acceptance tests intentionally fail until the task is implemented:

   ```sh
   python3 -m unittest test_existing acceptance -v
   ```

7. Open **Details** in Sticky Notes. Show the exact prepared turn snapshot and its
   timestamp, then inspect the actual code diff and test output. A prepared snapshot
   establishes what the hook produced; the code/test result establishes this task's
   outcome. Do not describe these as the same evidence.

## Demonstrate controls and recovery

- Edit a note. Details should show that saved notes differ from the previous
  snapshot and wait for the next submission. Send a follow-up task and inspect
  the next hook event.
- Delete an instruction, open **Details → Recover previous notes**, and restore
  the snapshot from before deletion. Its original text and IDs return to this
  group; the other groups and delivery switches stay unchanged.
- Pause the group and submit a follow-up. Check the no-injection hook result.
  Earlier instructions remain in conversation history; a model remembering them
  does not mean pause failed.
- Select another group manually to show isolation. Sidebar-only following remains
  unavailable; do not promise that behavior in the demo.

Prepare the dependencies and account before the presentation. Repeat the walkthrough
in a fresh copy and record any failures. A recording of this actual workflow can be
a labeled backup; screenshots and synthetic smoke checks alone are not a live demo.
Report whether the live host run actually passed, rather than treating this script
or a successful local suite as its result.
