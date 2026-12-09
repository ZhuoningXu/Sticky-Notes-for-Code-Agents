# TA feedback and response

## Feedback provided during proposal review

> Atempt to integrate MCP into proposal for exposing plugins to widely used agent protocols

## Implementation response

The project exposes saved, user-managed notes through a read-only MCP server:

- `list_note_groups` lists group metadata and explicit UUIDs.
- `read_pinned_notes(conversation_id)` reads the selected UUID's current notes.
- Paused global/group settings return no instruction text.
- Recovery history is not included in tool output.

Implementation: [MCP server and usage](../development/integrations/codex-mcp/README.md).
Verification includes reader tests, a real local SDK stdio handshake, and a real Codex
MCP list/read in the [shared live smoke result](../results/live-smoke/README.md).

MCP provides a standard access interface; it does not force a client to read notes on every turn. Automatic delivery uses Codex submission hooks or Claude's opt-in Mods `prompt.submit` context path. Claude also supports user-triggered Insert into a draft. These are separate adapters over the same saved notes. See [architecture](../development/docs/integration_design.md) and [evidence](ENGINEERING_CHECKS.md) for their boundaries. Universal compatibility with every MCP host is not claimed.

The presentation/report should show this interface and explain its role. This records
how the team addressed the feedback, not a claim that the TA has approved the final
implementation or awarded any score.
