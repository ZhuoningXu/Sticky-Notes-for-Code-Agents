# Use Sticky Notes in Claude Code

[Install the plugin](GETTING_STARTED.md) once. For each new chat, run the [connection command](GETTING_STARTED.md#6-connect-this-session-and-select-its-note-group), then enter these two commands separately.

```text
/sticky-auto on
/sticky-status
```

When the status reads **Automatic ON**, the plugin adds the saved notes to each ordinary message as it leaves the chat. The draft still shows just your task. Reconnecting turns automatic delivery off again.

## Short before/after check

Try the [four-note article demo](../demo/README.md#short-article-demo) with the top switch off, then on. Edit the closing line and send the next task. In our [writing example](../results/claude-automatic/README.md), we changed the requested ending from `STICKY-DEMO-OK` to `STICKY-DEMO-UPDATED`.

## If a note is missing

Check `/sticky-status` after sending. A result of `context_accepted` means Claude Code kept the notes with the message. Compare the session ID to **Bound session** in the note window. Check both switches and wait for the note to save. Slash commands and background messages skip the notes.

For an oversized message, shorten the notes until the formatted list fits in 2,000 UTF-8 bytes. If you previously used **Insert**, remove the old notes from the draft before sending a revised list.

## Review the draft first

Run `/sticky-auto off` to use **Insert**. [This illustrated example](../demo/CLAUDE_RECORDING.md) shows what changes in the draft. To pause the notes temporarily, use the app's switch. To end the connection, run `/sticky-disconnect`.

See the [plugin guide](../development/integrations/claude-code/README.md) for status codes and local tests.
