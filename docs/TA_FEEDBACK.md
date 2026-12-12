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

Clients decide when to request notes through MCP. For automatic delivery we use the Codex submission hook and Claude's `prompt.submit` event. All three paths read the [same notebook](../development/docs/integration_design.md).
