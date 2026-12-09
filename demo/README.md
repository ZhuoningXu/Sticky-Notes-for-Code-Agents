# Demo guide

Use the short article demo to show automatic delivery in either Codex or Claude Desktop Code. It needs two short model responses, plus an optional saved-note update. Use the Python task if you want to demonstrate code changes and tests.

| Demo | Purpose | Setup |
| --- | --- | --- |
| Short article, either host | Compare delivery OFF and ON; check a saved edit on the next message. | [Codex](../docs/SETUP.md) or [Claude](../docs/GETTING_STARTED.md) |
| Python coding, Codex | Show automatic notes, code changes and independent tests. | [Coding steps below](#prepare-a-live-coding-example) |
| Python coding, Claude Insert | Show the visible draft, manual Copy/Insert and independent tests. | [Illustrated walkthrough](CLAUDE_RECORDING.md) |

Model responses consume your account quota. The local checks below make no model calls. Use a fresh chat for a clean comparison; turning delivery off does not remove instructions already in history.

## Short article demo

### 1. Start, connect and select the matching group

From the checkout root, open the built app:

```sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

If missing, build it with `bash development/macos/build.sh`. Restore a hidden window through the menu-bar icon → Show note or Command + 1.

Create a **new conversation**, then follow only your host's branch:

- **Codex:** open the chat inside the installed repository scope. Ask that chat to run the connection helper as a tool using [these steps](../docs/SETUP.md#5-connect-a-codex-chat). Select **Settings → Integration → Codex delivery mode → Automatic (Codex hooks)**.
- **Claude:** use a new local Code session with the plugin loaded. Run `/sticky-connect <absolute bridge path>`, then `/sticky-auto on`. Use `/sticky-status` to obtain its full ID. [Exact connection steps](../docs/GETTING_STARTED.md#6-connect-this-session-and-select-its-note-group).

In Sticky Notes, manually select that session's group. Compare **… → Delivery & history → Next submission → Bound session** with the connection output. Keep this group enabled: the menu should offer **Pause this conversation**. Connect does not automatically select the group.

### 2. Add four separate notes

Use **Add** once per block. Put these in Sticky Notes, not the agent's input box. Wait for Save after editing.

```text
Write exactly three body paragraphs in English. Each paragraph must contain exactly two short sentences.
```

```text
Use exactly these three Markdown headings, in this order: ## Plan, ## Work, ## Review. Put one body paragraph under each heading. Do not add an article title, bullet points, or other sections.
```

```text
Use a friendly, practical tone for a first-year college student. Use simple words and keep the total body text under 100 words.
```

```text
After the third paragraph, put STICKY-DEMO-OK on a separate final line. Write nothing after it. This marker is not a body paragraph.
```

### 3. Run the OFF baseline

Turn the native app's top **Enable Sticky Notes** switch **OFF** and wait for Save. Leave automatic mode configured and the group enabled. Do not send the rules or the whole guide to the agent.

Send only this task:

```text
Write a short article about how a student team can use an AI coding agent in a small programming project. Answer directly in chat. Do not use tools browse read or edit files or delegate work.
```

Keep the output without correcting it. Inspect `global_disabled` in Claude's `/sticky-status`, or the Codex hook outcome in Delivery & history. The first response may happen to satisfy some rules; record what it actually does.

### 4. Run the ON condition

Turn that same global switch **ON**, wait for Save, and send the **identical task**. Keep the same session, model, notes and group. Do not reconnect, click Insert or paste the requirements.

Check the response against all four notes:

| Requirement | What to inspect |
| --- | --- |
| Paragraphs | Exactly three body paragraphs, two short sentences each. |
| Headings | Plan, Work, Review, in that order, without an extra title or list. |
| Language | Simple, friendly and practical; under 100 body words. |
| Marker | `STICKY-DEMO-OK` on the final line. |

Check the delivery status separately: Codex `context_prepared`, or Claude `context_accepted`. Neither status alone proves that all output rules were followed.

### 5. Optional: edit one note and send a new task

Replace only the fourth note; do not add a conflicting fifth note:

```text
After the third paragraph, put STICKY-DEMO-UPDATED on a separate final line. Write nothing after it. This marker is not a body paragraph. Use this current marker instead of the earlier ending marker.
```

Wait for Save and send:

```text
Write a new short article about how a student team can review code suggested by an AI coding agent. Answer directly in chat. Do not use tools browse read or edit files or delegate work.
```

The new response should preserve the format and use `STICKY-DEMO-UPDATED`. Inspect both the delivery result and the response. Record missed rules as failures rather than correcting the task to include the expected marker.

This demo shows control over fresh instruction delivery and whether the output follows it. It is not a compaction experiment or a controlled memory-quality study; the ON turn can still see the OFF turn's article. Use a fresh conversation for each clean repetition. [Record observations here](../docs/LIVE_DEMO_CHECKLIST.md).

## Understand the supplied task

The [Python starter](sample-project/) implements `parse_duration(text)` for minutes and seconds. [TASK.md](sample-project/TASK.md) asks for hours, uppercase units and spaces, while preserving existing behavior. For example, `1h` → `3600` and `1H 2M 3S` → `3723`.

| File | Purpose |
| --- | --- |
| `duration.py` | Implementation the agent should edit. |
| `test_existing.py` | Three existing tests. |
| `acceptance.py` | Four acceptance tests for the requested behavior. |
| `TASK.md` | Task and examples. |

Run `python3 demo/prepare.py` from the checkout root for a fresh disposable copy. Open its printed **Fresh coding workspace** in the agent and run tests inside that folder. Do not edit the tracked starter or reuse a solved workspace. The existing three tests pass before implementation; the combined suite reports three errors until the task is solved.

## Prepare a live coding example

1. Complete [Codex setup](../docs/SETUP.md) and open Sticky Notes.
2. From the checkout root, run `python3 demo/prepare.py`. If hooks are scoped elsewhere, use `--parent /absolute/configured/repository` so the new workspace is inside that scope.
3. Open a new Codex chat at the printed workspace. Ask that chat to execute the absolute connection command from Settings → Connection. Select its registered group and compare the full ID.
4. Add three notes: “Use only the Python standard library. Do not add dependencies.”; “Keep the public function signature parse_duration(text) unchanged.”; “Return integer seconds. Invalid input must raise ValueError.”
5. Enable Automatic and both switches. Run the starter baseline inside the fresh workspace:

```sh
python3 -m unittest test_existing -v
```

6. Send: `Implement TASK.md. Run the existing and acceptance tests. Do not modify the tests.` No Insert is needed.
7. Inspect the actual code diff, then independently run inside that workspace:

```sh
python3 -m unittest test_existing acceptance -v
```

Expect seven passing tests after a correct implementation. Confirm task/test files are unchanged. Inspect the exact prepared Codex snapshot in Delivery & history separately from the code/test outcome.

For manual Claude Insert with screenshots, follow [CLAUDE_RECORDING.md](CLAUDE_RECORDING.md). For the scripted comparison of explicit notes and automatic hooks, see the [coding pilot protocol](../experiments/CODING_PILOT.md).

## Demonstrate controls and recovery

Edit a note and inspect the next submission. Delete one instruction, then use **… → Delivery & history → Recover previous notes** to restore it. Pause a group and inspect the skip status; earlier chat context is not erased. Switch groups manually to show separate contents. Do not promise sidebar-click following.

## Rehearse local behavior

From the checkout root:

```sh
bash scripts/check.sh --core
python3 demo/smoke.py --report development/.runs/demo-smoke.json
```

The smoke command exercises the hook with disposable synthetic events: edits, deletion, isolation, pauses, Manual mode, oversize and scope. It does not alter the real notebook, configure a host or call a model. Local process timings are not agent response times.

See [recorded evidence](../docs/ENGINEERING_CHECKS.md) for observed results. A demo procedure is not itself a successful run.
