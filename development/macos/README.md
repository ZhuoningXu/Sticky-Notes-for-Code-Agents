# macOS Sticky Notes app

Sticky Notes runs on macOS 13+ using SwiftUI and AppKit. Drag or resize the floating note window, or use the menu bar to reopen it. Press **Command + Q** to quit.

[Connect Codex](../../docs/SETUP.md) · [Connect Claude Code](../../docs/GETTING_STARTED.md) · [Read notes through MCP](../integrations/codex-mcp/README.md)

## Build

Use the Swift toolchain from Xcode or Apple Command Line Tools. Run from the repository root:

```sh
bash development/macos/build.sh
```

Build files and module caches stay in `development/.cache/native-prototype/`. The app is written to `development/.cache/native-prototype/Sticky Notes.app`. It is unsigned and not notarized, and the build does not open it.

## Run

Use the prototype's separate data directory:

```sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

Or run the executable in the foreground:

```sh
development/.cache/native-prototype/build/debug/StickyNotesPrototype --data-directory "$PWD/development/.data/native-ui-prototype"
```

Use one app instance per data directory. The app saves notes and edit history in `notebook.json`. The Codex hooks and MCP server read that same file.

## Working with notes

- Select a chat or create a local group. Use **Add** for each instruction.
- Edit an instruction in place, split it by line, or merge selected notes in their original order.
- Use **Copy** to paste the list into any draft. In Claude Code, **Insert** puts the notes in the connected draft for review before you press **Send**.
- The top switch pauses all groups. The group menu pauses just the selected chat.
- Open **Settings** to change the appearance, switch between English and Chinese, or rename a chat.

## Automatic delivery

**Codex** starts in Manual mode. After [installing the hooks](../../docs/SETUP.md#4-install-the-scoped-hooks), choose **Automatic**. Each message gets the saved notes for the chat that sent it. The hooks keep running when the app closes, so use either switch or return to Manual to pause delivery.

**Follow latest Codex message** selects the group after you send a message. While you're typing a note, the switch waits until you finish. To edit before sending, select the group yourself. This turns off following.

**Claude Code** uses `/sticky-auto on` in the connected chat. Use `/sticky-status` to check the last delivery. Both switches in the note window apply to Claude as well.

## History and recovery

In **Delivery & history**, compare the saved notes with the snapshot for the current Codex turn. Each group keeps up to 20 earlier versions within 256 KiB. Choose **Recover previous notes** to restore one.

If a save fails, the text stays visible so you can retry. If the app can't read the notebook, it pauses editing and keeps the file for recovery.

## Local self-checks

```sh
development/.cache/native-prototype/build/debug/StickyNotesPrototype --self-check --data-directory "$PWD/development/.data/native-ui-prototype"
```

Self-checks use a temporary subdirectory for the notebook, bridge, and snapshot files.

For the full test suite, see the [development guide](../README.md). The [UI probe](../integrations/codex-ui-probe/README.md) checks which draft features the host supports.
