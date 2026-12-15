# Claude Code note bridge

The plugin connects a Claude Code session to the macOS note window. Run `/sticky-connect` in each chat you want to use.

## Insert and Automatic

Insert appends the selected notes to the draft with `$.prompt.fill`. With `/sticky-auto on`, the plugin uses `prompt.submit` to add the current notes to the message context instead.

Each connection starts in manual mode. Run `/sticky-auto off` to return to it. Both switches in the note window apply to Claude. The mode picker controls Codex.

[Installation](../../../docs/GETTING_STARTED.md) · [Automatic delivery](../../../docs/CLAUDE_AUTOMATIC.md) · [Results](../../README.md#results)

## Package the plugin

Create a local upload archive from the repository root:

```sh
python3 scripts/package_claude_plugin.py
```

The ZIP contains the plugin manifest, hook configuration, and two JavaScript files. In Claude Desktop, choose **Plugins → Add → Upload plugin** to upload it to your Claude workspace. Once Sticky Notes Bridge appears as **Added**, open a new Code chat. See the [desktop walkthrough](../../../demo/CLAUDE_RECORDING.md).

## Runtime and transport

The plugin uses `$.fs` to exchange files with the macOS app through `bridge/sessions`, `bridge/commands`, and `bridge/results`. Because a reader may catch `$.fs.write` mid-write, it retries incomplete JSON on the next poll.

Each chat sends a heartbeat every 2 seconds. The app treats the connection as stale after 10 seconds. It waits for the current command to finish or expire before sending another one to that chat.

## Connect from the CLI

For a CLI installation that supports Mods, use the following configuration.

1. Build and open the native app with the prototype data directory. Leave its integration bridge enabled.
2. Start a test session in the project folder.

   ```sh
   claude --plugin-dir "/absolute/path/to/project/development/integrations/claude-code"
   ```

3. In that chat, enter the full bridge path without quotes, even if it includes spaces.

   ```text
   /sticky-connect /absolute/path/to/project/development/.data/native-ui-prototype/bridge
   ```

   You can also set `bridge_directory` in the plugin settings and run `/sticky-connect` without an argument.

4. Select the new group in Sticky Notes, add notes, and click **Insert**. Review the draft before you press **Send**.
5. For automatic delivery, run `/sticky-auto on`. Check the connection and most recent delivery with `/sticky-status`. Run `/sticky-disconnect` to detach the chat.
6. Reconnect after `/clear`, `/resume`, or a change of project or chat.

Automatic delivery works without a composer. Insert needs a visible composer and checks `$.prompt.fill(...).isFilled`. If a dialog is open, close it before retrying.

## Bridge protocol

`sessionKey = SHA256("Claude Code\n" + sessionID)` as lowercase hexadecimal. Timestamps use Unix seconds.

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

The plugin checks the draft for an existing copy before appending. An identical copy stays in place. If the wording changed, remove the old copy and click Insert again.

Each `results/{requestID}.json` receipt includes `schemaVersion:1`, `requestID`, `sessionID`, `success`, `message` and `updatedAt`. Success means the draft contains the requested block. The user reviews it and presses Send.

The adapter records the request ID before editing to prevent duplicate inserts. If the process stops mid-write, check the draft before clicking Insert again. Use one adapter per session.

## Local validation

```sh
node --test development/integrations/claude-code/tests/*.test.js
claude plugin validate development/integrations/claude-code
claude plugin test development/integrations/claude-code
```

The Node suite exercises connection, expiry, replay, draft edits, automatic context and pause controls. The dispatcher test runs the plugin with a temporary notebook. Claude Code 2.1.345 passed both validation and dispatch. Version 2.1.273 validates the manifest but rejects `session.root` when loading the dispatcher test.

## API references

- [Mods reference](https://code.claude.com/docs/en/plugins/mods/reference): module layout, commands, `$.session.id/root`, `$.clock`, `$.fs`, and `$.store`.
- [Mods TypeScript declarations](https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts): `$.prompt.read`, `$.prompt.fill`, `PromptFillMode`, and `isFilled`. The public file can lag the installed engine; use that engine's generated types when they differ.
- [Mods API](https://code.claude.com/docs/en/plugins/mods/api): immediate commands, filesystem and timer runtime, and the non-atomic `$.fs.write` limitation.
- [Manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference): `userConfig` directory options and host validation.
