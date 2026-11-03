# Codex MCP App capability probe

An isolated test of the MCP Apps host bridge. It displays the host name/version, platform, standard text-message support, and the advertised `openai/message` extension. Loading it does not call a model, read a conversation, modify a draft, or change host configuration.

This is a probe, not a completed Codex draft adapter. Passing an MCP stdio test is not evidence that the desktop app renders the UI or supports its draft action.

Current validation: the bundle builds and the local Node/Python suites pass. The probe has not been opened in the real Codex desktop UI. No actual `ui/initialize` host capability response or draft/no-turn observation has been collected. The user can perform the manual test below after the host connection is prepared.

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

It speaks stdio and waits for a host. It does not install itself. For an independent environment, install the official Python `mcp==1.30.0` package and use that environment's Python executable.

## Host registration

The process command must use absolute paths; the host's working directory is not assumed:

```text
command = /absolute/project/development/integrations/codex-mcp/.venv/bin/python
args = [ /absolute/project/development/integrations/codex-ui-probe/server.py ]
```

The MCP server exposes:

| Item | Purpose |
| --- | --- |
| `open_probe` tool | Opens the capability view; has no chat or draft side effects. |
| `ui://sticky-notes/codex-capability-probe.html` resource | Standard `text/html;profile=mcp-app` resource containing the bundled page. |
| `record_probe_diagnostic` tool | App-only tool that appends an allowlisted summary to a fixed local diagnostic file. |

`open_probe` includes `_meta.ui.resourceUri` and `_meta["openai/ui"].entrypoints = [{"type":"thread"}]`. A host supporting that extension can show a user-opened entrypoint without asking a model to invoke the tool. Tool calls and resource reads alone cannot prove UI rendering.

For local plugin packaging, give the plugin a unique `name`, `version`, and `description`; register this stdio server in the package's MCP configuration. A Codex compatibility manifest can use `mcpServers: "./.mcp.json"`; the referenced file belongs at the plugin root. Example compatibility manifest:

```json
{
  "name": "sticky-notes-ui-probe",
  "version": "0.1.0",
  "description": "User-operated MCP App capability and draft-only probe",
  "mcpServers": "./.mcp.json"
}
```

Example root `.mcp.json`, with real absolute paths substituted:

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

No host registration or plugin installation is performed by the files in this directory.

## Manual host test

1. Open the probe in a dedicated desktop test conversation. The capability display should initialize before any draft action is enabled.
2. If the host does not advertise `hostCapabilities.experimental["openai/message"]` and standard text messages, the draft button stays disabled. Only an explicitly reported `desktop` or `web` platform is accepted; mobile and unknown platforms are disabled. No `ui/message` fallback is sent.
3. Check that the intended test conversation is open and that you are on desktop or Work web. Then explicitly click **Append marker to draft only**. The operation is allowed once per view instance.
4. Inspect the draft. The fixed marker should be appended, the existing draft should remain, and no agent turn should start. Discard the marker after the test.
5. Only after observing that result, click the manual confirmation button. Use **Save diagnostics locally** to record the displayed summary and test stage.

The only draft request is:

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

The extension's default is `send:true` when omitted, so the probe never sends a bare `ui/message`. It never uses `turn/start`, `prompt.submit`, keyboard events, or Accessibility automation. Capability advertising and a successful response are not proof that a host implemented the contract correctly; the final draft/no-turn check is manual. A failed or uncertain append is not retried automatically.

## Diagnostics and privacy

The default file is `development/.runs/codex-ui-probe/diagnostics.jsonl`. Override it only when starting the process:

```sh
../codex-mcp/.venv/bin/python server.py --diagnostics /absolute/path/to/diagnostics.jsonl
```

Saving is an explicit UI action. The server records a timestamp, host name/version, platform, capability flags, extension names, and the test stage. Records are marked `mcp-app-client-reported`; they are not independently verified host traces. Full host context, conversation IDs, chat messages, draft text, tool inputs, and raw errors are not captured.

If the host cannot proxy app tool calls, local saving is disabled. An initialized capability display still provides a useful result. No diagnosis can establish the globally selected desktop chat: the action is scoped by the host to the view's current conversation.

## Local checks

From the repository root:

```sh
development/integrations/codex-mcp/.venv/bin/python -m unittest discover \
  -s development/integrations/codex-ui-probe/tests -p 'test_*.py'
```

The Node tests cover capability rejection, explicit user action, diagnostic filtering, and the official SDK preserving `send:false` on a fake transport. The Python tests use the real MCP SDK for a local stdio handshake, tool discovery, resource reading, and diagnostic writing. These are model-free checks, not a real Codex desktop result.

## Official references

- [MCP Apps build guide](https://modelcontextprotocol.io/extensions/apps/build): standard tool/resource registration and the App SDK.
- [Official App SDK reference](https://apps.extensions.modelcontextprotocol.io/api/classes/app.App.html): initialization, host capabilities, and UI messages.
- [OpenAI plugin extensions](https://developers.openai.com/plugins/build/extensions) and [official specification](https://github.com/openai/mcp-extensions/blob/main/docs/spec.md#uimessage-extensions): `openai/message`, active/new targets, and `send:false` behavior.
- [Plugin packaging](https://developers.openai.com/plugins/build/plugins): local Codex compatibility manifests and MCP configuration.
