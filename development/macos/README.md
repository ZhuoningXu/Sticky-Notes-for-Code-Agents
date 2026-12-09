# macOS Sticky Notes app

A SwiftUI + AppKit app for macOS 13+, with no third-party dependencies. It uses a draggable, resizable floating `NSPanel` and a separate settings window. Closing the note window hides it; the menu-bar item can reopen it. Quit through the menu or `Command-Q`.

The app supports Codex automatic submission hooks, Claude Desktop Code automatic context and manual Insert, plus read-only MCP access. See the [evidence index](../../docs/ENGINEERING_CHECKS.md) for recorded host checks. Native Codex Insert and real compaction recovery remain unverified.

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

Run one app instance per data directory. The JSON notebook does not coordinate concurrent writers. Without an argument, the app uses the development data directory embedded at build time. The installed Codex hooks and MCP server read this saved notebook; it is not a copy of the host's entire conversation or internal memory.

## Interaction scope

- Manually create local conversations and add one instruction per entry.
- Edit text in place, including Chinese text. The interface defaults to English; choose Chinese in Settings.
- Pause delivery globally or for one conversation while keeping its notes.
- Merge selected entries in their original order, or split an entry by non-empty lines. These operations do not call AI.
- Use **Copy** for a note block that can be pasted into a draft by hand.
- **Automatic (Codex hooks)** is unlocked by a reviewed installation receipt after setup; a fresh clone starts in Manual mode. It loads notes on the next Codex prompt for the exact registered session when both enable switches are on.
- **Insert** appends notes to an explicitly connected Claude session's unsent draft. It never sends the message. Codex has no native draft-edit capability; use Copy or Automatic.
- **Claude automatic delivery** uses `/sticky-auto on` in the bound Code session. Both native switches gate delivery; the Codex mode picker does not control it.
- **Follow latest Codex message** switches on this project's user-submission events. Sidebar clicks alone are not detected. The panel identifies the last-message group and time; manual group selection disables following, and active note editing defers a switch.
- Codex-bound groups show the real host title when available. Names refresh through the public app-server metadata API without opening history or starting a model turn. Custom aliases remain available in Settings → Conversations.
- Settings manage appearance, language, local conversations, and connection status. The Connection tab selects a working repository, runs read-only diagnostics, and copies reviewed setup/binding commands.
- The Codex footer and Delivery & history view show the automatic byte count, saved-note preview and frozen turn snapshot. Local edit recovery keeps 20 snapshots / 256 KiB per group. Claude groups show their connection/mode; use `/sticky-status` for actual Claude delivery results, not the Codex-format preview.

Conversation names and host labels are local metadata. Selecting one does not switch another app's active chat or bind it to the most recent hook session. A foreground app notification identifies an app, not a conversation or Terminal tab.

## Persistence and errors

The prototype saves `notebook.json`. Invalid or unsupported data must stop editing rather than overwrite the original file. A save failure keeps the in-memory text visible and offers a retry.

Use precise states: saved locally, copied, adapter unavailable, or draft insertion confirmed by the adapter. Do not turn these into claims that a model received or followed the notes. See the [integration design](../docs/integration_design.md).

Closing the native app stops its draft bridge, not the installed Codex hooks. Hooks keep reading saved notes without the app running. To pause automatic loading, save the global or conversation switch as off, or select Manual mode. Merely closing the note window or quitting is not a pause control.

## Local self-checks

```sh
development/.cache/native-prototype/build/debug/StickyNotesPrototype --self-check --data-directory "$PWD/development/.data/native-ui-prototype"
```

Self-checks use a temporary subdirectory and cover local data behavior. They do not verify a real host, input-method behavior, Accessibility access, or operation across full-screen apps and Spaces. Record build, data checks, transport checks, and live-host checks separately.

Run all local suites with `bash scripts/check.sh --all` after preparing the dependencies in the [development guide](../README.md). Local checks and live-host observations are listed separately in [verification status](../../docs/ENGINEERING_CHECKS.md).

## Host integration

Follow [SETUP.md](../../docs/SETUP.md) to install the scoped Codex hooks and optionally register the read-only MCP server. Cloning or building the app installs neither. Automatic mode requires the local verified installation receipt.

Codex hooks and MCP read saved notes independently of the draft bridge. The optional [UI probe](../integrations/codex-ui-probe/README.md) is not connected to native Insert. The [Claude adapter](../integrations/claude-code/README.md) has local checks and recorded Desktop Insert/automatic results. Follow [Claude setup](../../docs/GETTING_STARTED.md) to install and connect it.

No generic keyboard-paste or Accessibility fallback is implemented. If the target cannot be verified, use Copy and choose the destination yourself. The app does not press Return for Insert.

The JSON notebook is a prototype store. A shared service and optional AI organization remain future work.
