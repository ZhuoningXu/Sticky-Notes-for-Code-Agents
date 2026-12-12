# Claude Code note bridge

The plugin connects a Claude Desktop Code session to the macOS note window. Run `/sticky-connect` in each chat you want to use.

## Insert and Automatic

Manual Insert uses `$.prompt.fill` to append a marked note block to the connected session's unsent draft. It never submits the message. Automatic delivery is opt-in: run `/sticky-auto on` after connecting. The `prompt.submit` handler reads current saved notes, verifies the exact binding, and appends one context block with `next({ ...e, context: [...] })` while preserving the task and existing context.

`/sticky-auto off` restores manual use. Connecting or reconnecting resets Automatic to off. Both native delivery switches apply to either route; the Codex mode picker does not control Claude. See [installation](../../../docs/GETTING_STARTED.md), [automatic usage](../../../docs/CLAUDE_AUTOMATIC.md), and [recorded evidence](../../../docs/ENGINEERING_CHECKS.md).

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
Add → Upload plugin**, confirm **Sticky Notes Bridge** is Added, then start a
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

Automatic delivery works without a composer. Insert needs a visible composer and checks `$.prompt.fill(...).isFilled`. If a dialog is open, close it before retrying.

## Bridge protocol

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

The group title combines the folder name and a short session ID. The `automaticContext` heartbeat field reports whether the session has opted into automatic delivery.

The native app writes `state.json` with `schemaVersion:1`, `enabled`, `updatedAt`, and `bindings:[{host,sessionID,conversationID,enabled}]`. Before editing the composer, the adapter requires an enabled bridge and exactly one enabled binding matching the command's host session and native conversation ID.

`commands/{sessionKey}.json` contains `schemaVersion:1`, a UUID `requestID`, `host`, `sessionID`, `conversationID`, `text`, `createdAt`, and `expiresAt`. The command expires after **15 seconds**. The complete `text` block, including its markers, is limited to **256 KiB (262,144 UTF-8 bytes)**, matching the native app. Native `conversationID` values retain Swift's uppercase UUID spelling. The text block is:

```text
[sticky-notes:<conversationID>]
User-pinned instructions:
- Keep the public API unchanged.
[/sticky-notes:<conversationID>]
```

The adapter uses `$.prompt.fill({text, mode:"append"})`. It reads the draft only locally to detect an identical block; draft content is never written to files or sent elsewhere. An identical block succeeds without another append. A different version with the same marker is refused so the user can remove the old block. The adapter never replaces user text.

Each `results/{requestID}.json` receipt includes `schemaVersion:1`, `requestID`, `sessionID`, `success`, `message` and `updatedAt`. Success means the draft contains the requested block. The user reviews it and presses Send.

The adapter records the request ID before editing to prevent duplicate inserts. If the process stops mid-write, check the draft before clicking Insert again. Use one adapter per session.

## Local validation

```sh
node --test development/integrations/claude-code/tests/*.test.js
claude plugin validate development/integrations/claude-code
claude plugin test development/integrations/claude-code
```

The Node suite exercises connection, expiry, replay, draft edits, automatic context and pause controls. The dispatcher test runs the plugin with a temporary notebook. Claude Code 2.1.345 passed both validation and dispatch. Version 2.1.273 validates the manifest but rejects `session.root` when loading the dispatcher test.

## Official API evidence

- [Mods reference](https://code.claude.com/docs/en/plugins/mods/reference): module layout, commands, `$.session.id/root`, `$.clock`, `$.fs`, and `$.store`.
- [Mods TypeScript declarations](https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts): `$.prompt.read`, `$.prompt.fill`, `PromptFillMode`, and `isFilled`. The public file can lag the installed engine; use that engine's generated types when they differ.
- [Mods API](https://code.claude.com/docs/en/plugins/mods/api): immediate commands, filesystem and timer runtime, and the non-atomic `$.fs.write` limitation.
- [Manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference): `userConfig` directory options and authoritative host validation.

Frontmost-chat following, draft export, MCP packaging, and plugin-initiated model calls are outside this adapter prototype. Opt-in automatic context is supported on ordinary user submissions; it does not trigger an additional model call.
