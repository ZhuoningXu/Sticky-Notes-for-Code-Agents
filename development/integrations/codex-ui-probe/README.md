# Codex MCP App capability probe

Open the probe in a test chat to see the host version, platform, and support for `openai/message`. On a compatible host you can append a marker to the draft with one click.

## Build

From this directory:

```sh
npm ci --ignore-scripts
npm run build
npm test
```

The official `@modelcontextprotocol/ext-apps` SDK is pinned in `package-lock.json`. The build bundles the SDK, JavaScript, and styles into `dist/probe.html`; the UI needs no CDN or network connection. Node dependencies are local to this directory.

The server uses the existing sibling runtime with `mcp==1.30.0`:

```sh
../codex-mcp/.venv/bin/python server.py
```

The server waits for a client on standard input. For a separate environment, install the official Python `mcp==1.30.0` package and use that environment's Python executable.

## Host registration

Use absolute paths in the client configuration.

```text
command = /absolute/project/development/integrations/codex-mcp/.venv/bin/python
args = [ /absolute/project/development/integrations/codex-ui-probe/server.py ]
```

The MCP server exposes:

| Item | Purpose |
| --- | --- |
| `open_probe` tool | Opens the capability view. |
| `ui://sticky-notes/codex-capability-probe.html` resource | Standard `text/html;profile=mcp-app` resource containing the bundled page. |
| `record_probe_diagnostic` tool | App-only tool that appends a capability summary to a fixed local diagnostic file. |

`open_probe` includes `_meta.ui.resourceUri` and `_meta["openai/ui"].entrypoints = [{"type":"thread"}]`. Supporting hosts can show an entry point for opening the probe directly.

For local plugin packaging, give the plugin a unique `name`, `version`, and `description`; register this stdio server in the package's MCP configuration. A Codex compatibility manifest can use `mcpServers: "./.mcp.json"`; the referenced file belongs at the plugin root. Example compatibility manifest:

```json
{
  "name": "sticky-notes-ui-probe",
  "version": "0.1.0",
  "description": "User-operated MCP App capability and draft-only probe",
  "mcpServers": "./.mcp.json"
}
```

Use your local paths in the root `.mcp.json` file.

```json
{
  "mcpServers": {
    "sticky_notes_ui_probe": {
      "command": "/absolute/project/development/integrations/codex-mcp/.venv/bin/python",
      "args": ["/absolute/project/development/integrations/codex-ui-probe/server.py"]
    }
  }
}
```

## Manual host test

1. Open the probe in a test chat and wait for the capability display.
2. The draft button requires a `desktop` or `web` host with support for text messages and `hostCapabilities.experimental["openai/message"]`.
3. Check the chat and click **Append marker to draft only**. You can do this once per view.
4. Check that the draft contains both the original text and the marker, and that the chat stays idle. Remove the marker.
5. Confirm the result and click **Save diagnostics locally** to record the displayed summary.

The probe sends this request to the host.

```json
{
  "method": "ui/message",
  "params": {
    "role": "user",
    "content": [{"type":"text","text":"[Sticky Notes probe: draft insertion test. Do not send.]"}],
    "_meta": {"openai/message":{"target":"active","send":false}}
  }
}
```

The probe sets `send:false` to leave the text in the draft.

## Diagnostics and privacy

The default file is `development/.runs/codex-ui-probe/diagnostics.jsonl`. Override it only when starting the process:

```sh
../codex-mcp/.venv/bin/python server.py --diagnostics /absolute/path/to/diagnostics.jsonl
```

The saved record includes the timestamp, host name and version, platform, capabilities, extension names, and test stage. It uses the label `mcp-app-client-reported`. Local saving requires a host that can forward tool calls from the app.

## Local checks

From the repository root:

```sh
development/integrations/codex-mcp/.venv/bin/python -m unittest discover \
  -s development/integrations/codex-ui-probe/tests -p 'test_*.py'
```

The Node tests check the draft button, diagnostic fields, and `send:false`. The Python tests start a local MCP session to list tools, read the probe page, and save diagnostics.
