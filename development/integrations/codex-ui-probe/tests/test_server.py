from pathlib import Path
import importlib.util
import json
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ui_probe_server", ROOT / "server.py")
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)


class ServerTests(unittest.TestCase):
    def report(self, **changes):
        return module.Diagnostic(**{
            "host_name": "Example Host", "host_version": "1", "platform": "desktop",
            "message_text": True, "openai_message": True, "server_tools": True,
            "extension_names": ["openai/message"], "stage": "initialized", **changes,
        })

    def test_diagnostic_rejects_conversation_content_and_coercion(self):
        with self.assertRaises(ValidationError):
            self.report(draft_text="must never be logged")
        with self.assertRaises(ValidationError):
            self.report(openai_message="true")

    def test_diagnostic_appends_only_allowlisted_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "diagnostics.jsonl"
            module.append_diagnostic(path, self.report())
            payload = json.loads(path.read_text())
            self.assertEqual(payload["source"], "mcp-app-client-reported")
            self.assertEqual(payload["stage"], "initialized")
            self.assertNotIn("draft", payload)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)


class StdioTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_sdk_handshake_tools_resource_and_diagnostic(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "diagnostics.jsonl"
            params = StdioServerParameters(
                command=sys.executable,
                args=[str(ROOT / "server.py"), "--diagnostics", str(path)],
            )
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = {tool.name: tool for tool in (await session.list_tools()).tools}
                    self.assertEqual(set(tools), {"open_probe", "record_probe_diagnostic"})
                    self.assertEqual(tools["open_probe"].meta["ui"]["resourceUri"], module.RESOURCE_URI)
                    self.assertEqual(tools["record_probe_diagnostic"].meta["ui"]["visibility"], ["app"])
                    result = await session.call_tool("open_probe", {})
                    self.assertFalse(result.isError)
                    resource = await session.read_resource(module.RESOURCE_URI)
                    self.assertEqual(resource.contents[0].mimeType, module.RESOURCE_MIME)
                    self.assertIn("Codex UI capability probe", resource.contents[0].text)
                    self.assertIn("ui", resource.contents[0].meta)
                    saved = await session.call_tool("record_probe_diagnostic", {
                        "report": ServerTests().report().model_dump(),
                    })
                    self.assertFalse(saved.isError)
                    self.assertEqual(json.loads(path.read_text())["stage"], "initialized")


if __name__ == "__main__":
    unittest.main()
