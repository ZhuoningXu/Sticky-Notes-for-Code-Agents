# Claude Desktop automatic delivery: observed rehearsal

On **December 7, 2026 (America/New_York)**, we upgraded the installed Sticky Notes
Bridge from **0.2.0 to 0.3.0** in Claude Desktop and completed a real before/after
demo. Both note-bearing model requests were sent directly from the composer,
without clicking Insert or copying a note block into the task.

This record is based on observed native UI state and the visible model outputs.
The responses below are transcribed from that UI; they are not expected-output
fixtures. No compaction experiment was performed.

## Setup and procedure

- Client: Claude Desktop **Code**, a local session on the development Mac.
- Model label displayed by the client: **Fable 5.1 High**; unchanged across runs.
- Plugin: **Sticky Notes Bridge v0.3.0**, marked **Added** after **Plugins → Add →
  Upload plugin → Replace existing plugin**. A new Code session loaded it.
- Uploaded ZIP SHA-256: `22ec8eeaac0f04c83e603b2f086ad52d61b896f3aa33ac20c5d9ea232b58f561`.
- Session name: **Sticky Notes - Automatic 0.3 Demo**.
- Session ID: `1b33f349-50b2-417f-a06e-db7333a968fb`.
- Native note-group ID: `31E08903-0DA3-420F-9A2A-3E8117355428`.
- Working folder: the existing disposable `recording-task` demo folder. The
  writing prompts requested no tools, file reads/edits, browsing, or delegation.

We first sent the baseline task in the unconnected session. Then we ran
`/sticky-connect` with the native app's bridge directory and checked
`/sticky-status`. In the native app we manually selected the new group, matched
its full Bound session ID, enabled global delivery, and entered four separate
instructions. The group was already enabled. `/sticky-auto on` enabled the
session's opt-in; the native footer also showed **Claude Automatic on**.

The original four instructions and the exact edit are provided in the
[reproduction guide](../../docs/CLAUDE_AUTOMATIC.md#short-beforeafter-check).
All note writes were made through the native editor, not by editing JSON.

## Results

| Check | Plain baseline | First automatic response | After editing note 4 |
| --- | --- | --- | --- |
| Three body paragraphs, two sentences each | No | Yes | Yes |
| Only Plan / Work / Review headings | No | Yes | Yes |
| Simple practical language, under 100 body words | Length failed | Yes; 83 words | Yes; 81 words |
| Current marker on a separate final line | No marker | `STICKY-DEMO-OK` | `STICKY-DEMO-UPDATED` |
| Adapter delivery result | Not connected | `context_accepted · 4 notes · 777 bytes` | `context_accepted · 4 notes · 844 bytes` |

Word counts split body text on whitespace and exclude headings and the marker.
The tone check is a manual reading, not a validated style metric. The different
payload sizes reflect the saved edit; size alone is not proof of model use.

### Baseline

The first and second writing requests used exactly this same visible task:

```text
Write a short article about how a student team can use an AI coding agent in a small programming project. Answer directly in chat. Do not use tools browse read or edit files or delegate work.
```

Before connection, Claude returned an introductory line, an article title, a
long introduction, and six labeled discussion points. It had no ending marker.
We retained that response without correcting it or showing an output example.
The full baseline remains in the local demo chat; this record summarizes it.

### First automatic response

The composer contained only the task above. The response was:

```markdown
## Plan

Start by writing down what your project should do in plain words. Share that note with your team so the agent gets the same instructions from everyone.

## Work

Give the agent one small job at a time, like adding a feature or fixing a bug. Ask it to explain its code so you learn while it works.

## Review

Read every change before you merge it, even if it runs fine. If a teammate cannot explain a piece of code, rewrite it together until you can.

STICKY-DEMO-OK
```

The visible plugin status was:

```text
Sticky Notes Automatic: context_accepted · 4 notes · 777 bytes
```

### Next message after a saved edit

In the native editor, we replaced only the fourth note with the updated-marker
instruction. We did not reconnect, run Insert, or mention the new marker in the
next task. We sent:

```text
Write a new short article about how a student team can review code suggested by an AI coding agent. Answer directly in chat. Do not use tools browse read or edit files or delegate work.
```

The response was:

```markdown
## Plan

Before you merge anything, agree on what a good change looks like for your project. Write a short checklist and keep it where the whole team can see it.

## Work

Read the agent’s code the same way you would read a teammate’s pull request. Run the tests yourself and try the feature by hand once.

## Review

Ask the author to explain each change in their own words during review. If something feels confusing, ask the agent to simplify it or rewrite it together.

STICKY-DEMO-UPDATED
```

The visible plugin status changed to:

```text
Sticky Notes Automatic: context_accepted · 4 notes · 844 bytes
```

After completion, `/sticky-status` showed the same bound session ID,
**Automatic ON**, and **Last automatic delivery: context_accepted**.

## What this establishes

This rehearsal verifies the installed Desktop plugin's opt-in path, delivery of
saved native notes without Insert, and use of a newly saved marker on the next
real message. It supplements the local and Mods-runtime checks in
[ENGINEERING_CHECKS.md](../../docs/ENGINEERING_CHECKS.md#claude-automatic-december-7-2026).

It is a three-request engineering demonstration with one model and one session.
The baseline is the first turn in the same conversation, not an independent
randomized condition. It does not establish a memory or coding-performance gain,
compaction recovery, universal instruction compliance, or compatibility with
ordinary web Chat, terminal clients, or VS Code. `context_accepted` is the host's
submission result; we checked the actual responses separately.
