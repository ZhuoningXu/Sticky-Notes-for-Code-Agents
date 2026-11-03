"""Read-only Sticky Notes tools over official MCP SDK stdio transport."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from notebook_reader import NotebookReader


def create_server(data_directory: str | Path) -> FastMCP:
    reader = NotebookReader(data_directory)
    server = FastMCP(
        "Sticky Notes (read-only)",
        instructions=(
            "Read user-managed note groups from a local prototype notebook. "
            "First list groups, then pass an explicit conversation UUID to read notes. "
            "The native app's selected group is not an MCP session binding. "
            "Paused groups return no instruction text. These tools neither insert into "
            "an agent draft nor enforce per-turn prompt injection."
        ),
        log_level="WARNING",
    )
    annotations = ToolAnnotations(
        readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
    )

    @server.tool(
        name="list_note_groups",
        description=(
            "List note-group metadata, UUIDs, instruction counts and global/group enabled flags. "
            "Does not return instruction text or select a group."
        ),
        annotations=annotations,
    )
    def list_note_groups() -> dict[str, Any]:
        return reader.list_note_groups()

    @server.tool(
        name="read_pinned_notes",
        description=(
            "Read original pinned instructions for one explicit conversation UUID from list_note_groups. "
            "Never defaults to the selected native group. If globally or individually paused, "
            "returns enabled flags and an empty instructions array."
        ),
        annotations=annotations,
    )
    def read_pinned_notes(conversation_id: str) -> dict[str, Any]:
        """conversation_id: Explicit UUID of the note group to read."""
        return reader.read_pinned_notes(conversation_id)

    return server


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-directory", type=Path, required=True,
        help="Explicit native-prototype data directory containing notebook.json (read-only).",
    )
    args = parser.parse_args()
    create_server(args.data_directory).run(transport="stdio")


if __name__ == "__main__":
    main()
