# How a note reaches a chat

A developer can have two chats open in the same folder. The release chat may need the standard library, while the other is trying a new dependency. Looking up notes by folder or by the list on screen would mix the two.

## The connection

The [macOS app](../macos/README.md) stores each list in `notebook.json` with the client name, session ID, and a local group ID. The session ID tells the adapter which chat is sending the message. The group ID identifies the list in the notebook, even if the developer renames it.

The app reads registrations from `bridge/sessions/`. Codex can register a chat from a hook event or from `connect_current.py`, which reads `CODEX_THREAD_ID`. In Claude Code, `/sticky-connect` writes a registration for the current chat.

Changing the selected group changes what the user edits. **Follow latest Codex message** can switch the editor after a submission. It waits until the user finishes editing.

## Saving edits

Only the app updates the notebook. It replaces the file in one step so an adapter reading during a save sees a complete list. Each group keeps up to 20 earlier versions within 256 KiB. Restoring one saves the version it replaces. Adapters read the current instructions, leaving the edit history on the Mac.

## Codex

The [hook](../integrations/codex/hook.py) checks the working directory, chat, and switches on `UserPromptSubmit`. It saves the notes for that turn and returns them in `additionalContext`. If Codex summarizes the chat during the turn, `SessionStart` with source `compact` reuses that copy. The next message picks up edits. An empty or paused list clears the previous turn's selection.

The note window shows the saved text and the copy sent for the current turn. A difference means an edit is waiting for the next message. The [parser experiment](../../experiments/CODING_PILOT.md) also checks what Codex received through `hook/completed`.

## Claude Code

The [plugin](../integrations/claude-code/README.md) starts in manual mode. Insert sends a request through `bridge/commands/`. The plugin appends the notes to the draft with `$.prompt.fill` and acknowledges the request in `bridge/results/`. The user decides when to send it.

With `/sticky-auto on`, `prompt.submit` reads the saved notes and adds them to the request without changing the visible task. Both clients have a 2,000-byte limit on automatic notes, including formatting. The [writing example](../../results/claude-automatic/README.md) shows how an edit changes the next request.

## MCP

Our TA suggested exposing the notes through the Model Context Protocol. The [MCP server](../integrations/codex-mcp/README.md) offers two read-only tools over standard input and output. A client calls `list_note_groups` and passes a group's ID to `read_pinned_notes`. A paused group returns its status with an empty list of instructions.

MCP lets clients decide when to fetch a list. For notes that should accompany every message, the two adapters use the submission events above. We tested the MCP tools in a [Codex chat](../../results/live-smoke/README.md).
