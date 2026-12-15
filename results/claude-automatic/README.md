# Editing a writing instruction in Claude Code

We asked Claude to write a short article, connected Sticky Notes, and sent the same task again with four notes enabled. For the third message we changed the ending in the fourth note and asked for a new article in the same chat.

We used **Fable 5.1 High** in the Code tab of Claude Desktop with Sticky Notes Bridge `0.3.0`. The [writing demo](../../demo/README.md#2-add-four-separate-notes) includes the four notes and the [revised ending](../../demo/README.md#5-optional-edit-one-note-and-send-a-new-task).

## Results

| Check | Plain baseline | First automatic response | After editing note 4 |
| --- | --- | --- | --- |
| Three body paragraphs, two sentences each | No | Yes | Yes |
| Only Plan / Work / Review headings | No | Yes | Yes |
| Simple practical language, under 100 body words | Too long | 83 words | 81 words |
| Current marker on a separate final line | No marker | `STICKY-DEMO-OK` | `STICKY-DEMO-UPDATED` |
| Adapter delivery result | Not connected | `context_accepted · 4 notes · 777 bytes` | `context_accepted · 4 notes · 844 bytes` |

Word counts split body text on whitespace and exclude headings and the marker.
We read each reply to check the tone.

### Baseline

We sent this task before and after turning on automatic delivery.

```text
Write a short article about how a student team can use an AI coding agent in a small programming project. Answer directly in chat. Do not use tools browse read or edit files or delegate work.
```

Before connection, Claude returned an introductory line, an article title, a
long introduction, and six labeled discussion points. It had no ending marker.

### First automatic response

```markdown
## Plan

Start by writing down what your project should do in plain words. Share that note with your team so the agent gets the same instructions from everyone.

## Work

Give the agent one small job at a time, like adding a feature or fixing a bug. Ask it to explain its code so you learn while it works.

## Review

Read every change before you merge it, even if it runs fine. If a teammate cannot explain a piece of code, rewrite it together until you can.

STICKY-DEMO-OK
```

### Next message after a saved edit

We changed the closing line to `STICKY-DEMO-UPDATED` in the note, kept the chat connected, and sent this request.

```text
Write a new short article about how a student team can review code suggested by an AI coding agent. Answer directly in chat. Do not use tools browse read or edit files or delegate work.
```

```markdown
## Plan

Before you merge anything, agree on what a good change looks like for your project. Write a short checklist and keep it where the whole team can see it.

## Work

Read the agent’s code the same way you would read a teammate’s pull request. Run the tests yourself and try the feature by hand once.

## Review

Ask the author to explain each change in their own words during review. If something feels confusing, ask the agent to simplify it or rewrite it together.

STICKY-DEMO-UPDATED
```

[How to turn on automatic delivery](../../docs/CLAUDE_AUTOMATIC.md)
