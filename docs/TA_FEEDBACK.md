# TA feedback and response

## Proposal review

> Atempt to integrate MCP into proposal for exposing plugins to widely used agent protocols

## What we built

We added a [read-only Model Context Protocol (MCP) server](../development/integrations/codex-mcp/README.md) so other clients can use the notes saved in the macOS app. A client makes two calls.

1. `list_note_groups` returns group IDs, titles, and delivery settings.
2. `read_pinned_notes(conversation_id)` takes a group ID and returns the current instructions. If the group or the whole notebook is paused, it returns an empty list.

The client chooses when to read notes through MCP. For delivery on every message, Codex uses `UserPromptSubmit` and Claude Code uses `prompt.submit`. All three paths read the [same notebook](../development/docs/integration_design.md).

## How we checked it

We switched Codex to Manual mode and asked it to read a code saved in a test note. Codex called both MCP tools and returned the expected value, `MCP-64F234E9DB89`. The [run log](../results/live-smoke/report.json) includes the prompt, tool calls, and reply.

The [reader tests](../development/integrations/codex-mcp/tests/test_notebook_reader.py) check group selection, paused notes, and edit history. The [protocol test](../development/integrations/codex-mcp/tests/test_stdio_protocol.py) starts the server and calls both tools through the Python MCP SDK.

[Run the local tests](../development/integrations/codex-mcp/README.md#local-tests) · [Repeat the Codex check](../results/live-smoke/README.md#reproduce)
