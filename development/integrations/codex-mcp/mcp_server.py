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
            "List groups and use the intended group's UUID to read its notes. "
            "The selection in the editor can belong to another chat. "
            "These tools provide read-only access on request."
        ),
        log_level="WARNING",
    )
    annotations = ToolAnnotations(
        readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
    )

    @server.tool(
        name="list_note_groups",
        description="List group IDs, titles, note counts, and delivery settings.",
        annotations=annotations,
    )
    def list_note_groups() -> dict[str, Any]:
        return reader.list_note_groups()

    @server.tool(
        name="read_pinned_notes",
        description="Read a group by UUID. Paused groups return an empty list of notes.",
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
