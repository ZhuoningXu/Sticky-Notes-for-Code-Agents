# Claude Code note bridge prototype

This is a reviewable Claude Code **Mods plugin** for the native macOS Sticky Notes prototype. It connects only after a user runs **Connect** in that exact Claude session. Native Insert requests append a marked note block to that session's composer. They never submit a prompt or call a model. Version 0.3.0 also provides an opt-in `prompt.submit` hook that adds current saved notes when the user sends.

**Status (December 3, 2026):** version 0.2.0 passes the installed Claude Code
2.1.273 engine's `claude plugin validate` and 19 mocked runtime tests. Validation
exposed two loading problems in 0.1.0: an unsupported `session.end` event and
capability helpers nested inside `register`. The adapter now uses
`classic.SessionEnd` and top-level helpers with per-registration connection state.
The plugin was then installed in Claude Desktop and tested with the native app:
explicit connection, Insert into the actual draft without sending, duplicate
protection, a real coding turn with all seven tests passing, updated instructions,
pause/resume, history restoration, and OS Copy/Paste all passed the observed steps.
See the [live result](../../../results/claude-demo/README.md) and
[recording walkthrough](../../../demo/CLAUDE_RECORDING.md). Terminal and VS Code
composers remain unverified. This is historical v0.2.0 evidence, not proof of the new automatic route.

## Insert and Automatic

Insert remains the default, using `$.prompt.fill` so the user can inspect notes
before Send. Version **0.3.0** adds `/sticky-auto on` after explicit Connect.
The `prompt.submit` handler reads the saved notebook, verifies the exact binding,
and appends one context block with `next({ ...e, context: [...] })`. It does not
edit the draft or submit another prompt. `/sticky-auto off` restores manual use;
reconnecting resets Automatic to off.

See the [complete automatic guide](../../../docs/CLAUDE_AUTOMATIC.md) for commands,
limits, duplicate protection, and evidence. On December 7, 2026, 48 Node checks,
Claude Code 2.1.335 validation, and a real Mods-runtime fixture check passed. The
installed Desktop 0.3.0 plugin also completed a [live article demo](../../../results/claude-automatic/README.md):
two model responses without Insert, including a newly saved ending marker on the
next message. Both outputs met the four demo requirements.

## Package the plugin

Create a local upload archive from the repository root:

```sh
python3 scripts/package_claude_plugin.py
```

The ZIP contains only the plugin manifest, hook configuration and two JavaScript
source files. It contains no notebook, conversation history, credentials or logs.
Packaging does not install or upload anything. Claude Desktop's **Plugins → Add →
Upload plugin** sends that source archive to the user's Claude workspace; review
that destination before uploading a private plugin.

## Runtime and transport

- Mods have no Node `fs`, `require`, DOM, or timer globals. This adapter uses documented `$.fs`, `$.store`, `$.clock`, `$.session`, `$.command`, and `$.prompt` APIs.
- `$.fs` provides the local file bridge; no HTTP server or clipboard automation is needed.
- The native app creates `bridge/sessions`, `bridge/commands`, and `bridge/results` under its explicit prototype data directory. Configure that absolute path. The adapter does not read host-private data.
- `$.fs.write` is not atomic. Readers must ignore incomplete JSON and retry. The native app should replace command/state JSON atomically.
- Connected-session heartbeats run every **2 seconds**. The native app must consider a heartbeat stale after **10 seconds**. A heartbeat identifies a connected session, not a frontmost or selected conversation.
- Each session has one command slot. The native app must wait for a result or expiry before replacing that slot.

## Explicit Connect steps

For the verified **Claude Desktop** route, upload the archive through **Plugins →
Add → Upload plugin**, confirm **Sticky Notes Bridge v0.3.0** is added (the earlier recording shows v0.2.0), then start a
new Code session with the demo folder selected. Existing sessions do not necessarily
load a newly added plugin. Follow the desktop [walkthrough](../../../demo/CLAUDE_RECORDING.md).
The CLI route below is a configuration option; its composer was not live-tested.

1. Build and open the native app with the prototype data directory. Leave its integration bridge enabled.
2. On a machine with a compatible Claude Code Mods release, start a **test** interactive session from the chosen repository:

   ```sh
   claude --plugin-dir "/absolute/path/to/project/development/integrations/claude-code"
   ```

3. In **that session**, run this command with the canonical absolute bridge path. A path containing spaces may be passed as the rest of the command without shell quoting; do not include literal quote characters:

   ```text
   /sticky-connect /absolute/path/to/project/development/.data/native-ui-prototype/bridge
   ```

   Alternatively configure the plugin's `bridge_directory` option through Claude's plugin configuration and run `/sticky-connect` with no argument. No global configuration is changed by this repository.

4. The native app imports the attached session as its own note group. Select that group explicitly, add notes, and click **Insert**. Confirm that the block was appended and **no turn was sent**.
5. Optionally run `/sticky-auto on` and send ordinary messages without Insert. `/sticky-status` shows the explicit connection, mode, and last automatic status. `/sticky-disconnect` stops inserts and publishes `attached:false`.
6. After `/clear`, `/resume`, or a project/session identity change, connect again. The adapter does not silently follow another chat. A stopped process is removed by heartbeat expiry even if it could not publish a final disconnect.

A headless session may connect for Automatic with `canInsertDraft:false`. `canInsertDraft:true` advertises the configured capability while attached; it does not prove that a composer is currently mounted. Each Insert checks `$.prompt.fill(...).isFilled`. A dialog, headless session, unsupported surface, or disconnected client may refuse it.

## Protocol v1

`sessionKey = SHA256("Claude Code\n" + sessionID)` as lowercase hexadecimal. All timestamps are Unix **seconds**, not milliseconds.

The adapter writes `sessions/{sessionKey}.json`:

```json
{
  "schemaVersion": 1,
  "host": "Claude Code",
  "sessionID": "host-session-id",
  "projectRoot": "/absolute/repository",
  "title": "repository · host-ses",
  "canInsertDraft": true,
  "attached": true,
  "updatedAt": 1800000000
}
```

The title is a folder/session-ID label, not a claimed host conversation title. No draft or chat summary is exported. The optional `automaticContext` heartbeat field reports this connection's opt-in mode; older apps ignore it.

The native app writes `state.json` with `schemaVersion:1`, `enabled`, `updatedAt`, and `bindings:[{host,sessionID,conversationID,enabled}]`. Before editing the composer, the adapter requires an enabled bridge and exactly one enabled binding matching the command's host session and native conversation ID.

`commands/{sessionKey}.json` contains `schemaVersion:1`, a UUID `requestID`, `host`, `sessionID`, `conversationID`, `text`, `createdAt`, and `expiresAt`. The command expires after **15 seconds**. The complete `text` block, including its markers, is limited to **256 KiB (262,144 UTF-8 bytes)**, matching the native app; this is a byte limit, not a character limit. Native `conversationID` values retain Swift's uppercase UUID spelling. The text block is:

```text
[sticky-notes:<conversationID>]
User-pinned instructions:
- Keep the public API unchanged.
[/sticky-notes:<conversationID>]
```

The adapter uses `$.prompt.fill({text, mode:"append"})`. It reads the draft only locally to detect an identical block; draft content is never written to files or sent elsewhere. An identical block succeeds without another append. A different version with the same marker is refused so the user can remove the old block. The adapter never replaces user text.

It writes `results/{requestID}.json` with `schemaVersion:1`, `requestID`, `sessionID`, `success`, `message`, and `updatedAt`. **Success means a composer accepted the text or already contained it. It does not mean submission, injection into a model request, or model compliance.**

A persistent plugin-store receipt claims each request before editing. Duplicate request IDs do not edit twice. A crash between claiming and recording the outcome is reported as uncertain and is not automatically replayed. Check the draft before requesting a new ID. The prototype assumes one live adapter instance for a given host session; two processes attached to the same session have not been validated as concurrent writers.

## Local validation

```sh
node --test development/integrations/claude-code/tests/*.test.js
claude plugin validate development/integrations/claude-code
claude plugin test development/integrations/claude-code
```

The tests use an in-memory Mods API mock and exercise session identity, explicit connection, binding/expiry gates, duplicate blocks, request replay, failed fills, disconnect, and partial JSON. They do not establish host integration compatibility. On a machine with Claude Code, also run `claude plugin validate` on this directory and inspect the types generated for that installed version before loading into a real workflow.

## Official API evidence

- [Mods reference](https://code.claude.com/docs/en/plugins/mods/reference): module layout, commands, `$.session.id/root`, `$.clock`, `$.fs`, and `$.store`.
- [Mods TypeScript declarations](https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts): `$.prompt.read`, `$.prompt.fill`, `PromptFillMode`, and `isFilled`. The public file can lag the installed engine; use that engine's generated types when they differ.
- [Mods API](https://code.claude.com/docs/en/plugins/mods/api): immediate commands, filesystem and timer runtime, and the non-atomic `$.fs.write` limitation.
- [Manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference): `userConfig` directory options and authoritative host validation.

Frontmost-chat following, draft export, MCP packaging, and plugin-initiated model calls are outside this adapter prototype. Opt-in automatic context is supported on ordinary user submissions; it does not trigger an additional model call.
