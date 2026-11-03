"""Local MCP App probe. No model calls, chat reads, or host configuration changes."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent, ToolAnnotations
from pydantic import BaseModel, ConfigDict, Field


ROOT = Path(__file__).resolve().parent
RESOURCE_URI = "ui://sticky-notes/codex-capability-probe.html"
RESOURCE_MIME = "text/html;profile=mcp-app"
DEFAULT_DIAGNOSTICS = ROOT.parents[1] / ".runs/codex-ui-probe/diagnostics.jsonl"


class Diagnostic(BaseModel):
    """Allowlist only: never accept a full host context or conversation content."""

    model_config = ConfigDict(extra="forbid", strict=True)
    host_name: str = Field(max_length=128, pattern=r"^[^\r\n\t]*$")
    host_version: str = Field(max_length=128, pattern=r"^[^\r\n\t]*$")
    platform: Literal["desktop", "web", "mobile", "unknown"]
    message_text: bool
    openai_message: bool
    server_tools: bool
    extension_names: list[str] = Field(max_length=32)
    stage: Literal[
        "initialized", "append-requested", "append-acknowledged",
        "append-rejected", "append-uncertain", "manual-confirmed",
    ]


def append_diagnostic(path: Path, report: Diagnostic) -> None:
    # Capability names, not their values: values could contain host-specific data.
    import re

    if any(not re.fullmatch(r"[A-Za-z0-9_/-]{1,100}", name)
           for name in report.extension_names):
        raise ValueError("Invalid extension name")
    payload = {
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "source": "mcp-app-client-reported",
        **report.model_dump(),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
    try:
        os.write(fd, (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))
    finally:
        os.close(fd)


def create_server(diagnostics_path: Path = DEFAULT_DIAGNOSTICS) -> FastMCP:
    server = FastMCP(
        "Sticky Notes UI Probe",
        instructions=(
            "A local user-operated capability probe. Open its UI to inspect the host. "
            "It never starts a model turn. The optional draft-only marker requires a "
            "user click and the advertised openai/message extension."
        ),
    )

    @server.tool(
        name="open_probe",
        title="Open Sticky Notes UI capability probe",
        description="Open a local capability display. Does not read chats or send prompts.",
        annotations=ToolAnnotations(
            readOnlyHint=True, destructiveHint=False, openWorldHint=False,
        ),
        meta={
            "ui": {"resourceUri": RESOURCE_URI, "visibility": ["model", "app"]},
            "openai/ui": {"entrypoints": [{"type": "thread"}]},
        },
    )
    def open_probe() -> CallToolResult:
        return CallToolResult(content=[TextContent(
            type="text",
            text=("The capability probe UI is ready. No draft test has run. "
                  "If the UI is not rendered, this only verifies the MCP tool."),
        )])

    @server.resource(
        RESOURCE_URI,
        name="codex-capability-probe",
        title="Sticky Notes UI capability probe",
        mime_type=RESOURCE_MIME,
        meta={"ui": {
            "csp": {"connectDomains": [], "resourceDomains": []},
            "prefersBorder": True,
        }},
    )
    def probe_resource() -> str:
        asset = ROOT / "dist/probe.html"
        if not asset.exists():
            raise FileNotFoundError("Build the probe first: npm ci && npm run build")
        return asset.read_text(encoding="utf-8")

    @server.tool(
        name="record_probe_diagnostic",
        title="Save capability summary locally",
        description=(
            "Append only the allowlisted probe capability summary to its fixed local "
            "diagnostic file. Never accepts chat, draft, or full host-context content."
        ),
        annotations=ToolAnnotations(
            readOnlyHint=False, destructiveHint=False, openWorldHint=False,
        ),
        meta={"ui": {"visibility": ["app"]}},
    )
    def record_probe_diagnostic(report: Diagnostic) -> dict[str, bool]:
        append_diagnostic(diagnostics_path, report)
        return {"saved": True}

    return server


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnostics", type=Path, default=DEFAULT_DIAGNOSTICS)
    args = parser.parse_args()
    create_server(args.diagnostics.resolve()).run(transport="stdio")


if __name__ == "__main__":
    main()
