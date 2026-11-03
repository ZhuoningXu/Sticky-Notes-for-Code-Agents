"""Exercise the real SDK client/server protocol; no agent or model calls."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from uuid import uuid4

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class StdioProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_initialize_tools_explicit_reads_pause_and_corruption(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            group_id = str(uuid4())
            notebook = {"schemaVersion": 1, "isEnabled": True, "conversations": [{
                "id": group_id, "title": "Protocol test", "host": "Codex", "project": "/test",
                "enabled": True, "instructions": [{"id": str(uuid4()), "text": "Keep the API."}],
            }]}
            path = directory / "notebook.json"
            path.write_text(json.dumps(notebook), encoding="utf-8")
            before = path.read_bytes()
            server_path = Path(__file__).resolve().parents[1] / "mcp_server.py"
            params = StdioServerParameters(
                command=sys.executable,
                args=[str(server_path), "--data-directory", str(directory)],
                env={"PYTHONDONTWRITEBYTECODE": "1"},
            )
            async with stdio_client(params) as streams:
                async with ClientSession(*streams) as client:
                    initialized = await client.initialize()
                    self.assertEqual(initialized.serverInfo.name, "Sticky Notes (read-only)")
                    tools = await client.list_tools()
                    self.assertEqual({tool.name for tool in tools.tools}, {"list_note_groups", "read_pinned_notes"})
                    self.assertTrue(all(tool.annotations.readOnlyHint for tool in tools.tools))
                    listing = await client.call_tool("list_note_groups", {})
                    self.assertFalse(listing.isError)
                    self.assertEqual(listing.structuredContent["groups"][0]["conversation_id"], group_id)
                    notes = await client.call_tool("read_pinned_notes", {"conversation_id": group_id})
                    self.assertFalse(notes.isError)
                    self.assertEqual(notes.structuredContent["instructions"][0]["text"], "Keep the API.")
                    self.assertEqual(path.read_bytes(), before)
                    missing = await client.call_tool("read_pinned_notes", {})
                    self.assertTrue(missing.isError)
                    notebook["isEnabled"] = False
                    path.write_text(json.dumps(notebook), encoding="utf-8")
                    paused = await client.call_tool("read_pinned_notes", {"conversation_id": group_id})
                    self.assertFalse(paused.isError)
                    self.assertFalse(paused.structuredContent["effective_enabled"])
                    self.assertEqual(paused.structuredContent["instructions"], [])
                    path.write_text("{broken", encoding="utf-8")
                    corrupt = await client.call_tool("list_note_groups", {})
                    self.assertTrue(corrupt.isError)
                    self.assertEqual(path.read_text(encoding="utf-8"), "{broken")


if __name__ == "__main__":
    unittest.main()
