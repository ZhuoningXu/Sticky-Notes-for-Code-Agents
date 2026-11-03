# Architecture and integration boundaries

The prototype has one note store, separate host adapters, and a native editor. Read [the product guide](../../README.md) for user operations and [SETUP.md](../../docs/SETUP.md) for installation.

## Data ownership

`NotebookStore` is the only writer of `notebook.json`. The file contains groups, original instruction text, selected group, delivery mode, enable flags, and UI preferences. Saves are atomic; corrupt/unsupported input stops editing rather than creating an empty replacement.

Hooks and MCP read saved data. Closing the app does not pause automatic delivery. One app instance per data directory is required; this is not a concurrent database service.

## Identity

| Value | Meaning |
| --- | --- |
| Group UUID | A local collection of notes. |
| `host` + `hostSessionID` | Exact adapter identity used for delivery. |
| `selectedConversationID` | Group being viewed/edited in the native app. |
| Latest UserPromptSubmit | Most recently observed user submission in the scoped project. |
| Desktop selection | The chat the user is currently viewing; not available to this integration. |

Titles, app focus, timestamp ordering, and native group selection must not be used to guess an injection target. A new local group is unbound. SessionStart/UserPromptSubmit or the explicit connection helper lets the app create a separate bound group.

Codex titles come from `thread/read(includeTurns:false)` and are refreshed in the background. Custom names are preserved. Title lookup never starts a model turn or loads history. Metadata errors leave the saved name intact.

## Codex delivery

1. Project scope is checked before note I/O. Outside the configured root and its subdirectories, the hook returns an empty result.
2. Subagent-marked payloads are ignored so they cannot replace a parent's snapshot.
3. UserPromptSubmit resolves the exact Codex session and checks Automatic mode plus global/group enable flags.
4. The saved note block becomes an immutable snapshot for that session/turn. Duplicate invocations reuse it.
5. `additionalContext` is returned for the host. A metadata-only audit records the outcome, hash, and size.
6. SessionStart with source `compact` restores that active snapshot. It does not adopt pending edits midway through a turn. PostCompact is audit-only.

The complete automatic context cap is 2,000 UTF-8 bytes. Oversize, corrupt, or ambiguous enabled state produces an explicit blocking error; empty/unbound/paused states produce no note context. A new empty or disabled turn clears the old active snapshot pointer.

Current hook output is developer context. This is a delivery mechanism, not a guarantee of model compliance. Removing notes from storage cannot erase earlier text from an existing conversation.

## Native selection and following

The app polls local registrations/audit metadata. Codex registrations remain useful while idle without advertising a live draft connection. The historical `followActiveConversation` JSON flag now controls the explicitly labeled **Follow latest Codex message** mode.

Only exact registered UserPromptSubmit events can trigger that selection change. Background/compaction events, other projects, future timestamps, and duplicate/older messages are ignored. Editing in the active note window defers a switch; manual selection disables following.

This mode runs after submission. The required **switch desktop chat → edit notes → send** workflow still needs manual native selection. No supported global selected-chat signal has been verified. The app does not implement Accessibility, screenshot, clipboard, or private UI-state scraping to infer it.

## MCP

The official Python SDK serves two read-only tools over stdio: list group metadata, then read an explicit UUID. Paused groups return no instruction text. There is no implicit “current group” or verified binding between an arbitrary MCP caller and a notebook group.

MCP reads the latest saved notes. Hooks can restore an older active-turn snapshot. These paths are intentionally distinct in the current prototype; MCP availability alone does not force per-turn loading.

## Draft bridge

Native Insert requires an explicitly bound live adapter with draft capability. The command includes session ID, group ID, request ID, frozen text, and a 15-second expiry. A matching acknowledgement confirms the adapter's result. The native manual-draft cap is 256 KiB, separate from the hook cap.

The Claude prototype uses `$.prompt.fill` to append, never submit. It checks exact bindings and enable gates, detects identical blocks, and refuses a conflicting old version rather than overwriting user draft text. Uncertain writes are not automatically retried.

Codex hook registrations advertise `canInsertDraft:false`. The separate MCP App probe checks a host-advertised draft extension, but no native Codex Insert integration has been verified.

## Evidence and scope

The installer preserves existing handlers, verifies exact trust hashes, and requires matching live smoke evidence before producing the native receipt. It does not configure MCP. The default installer/helper paths support this checkout, not arbitrary external repositories or remote hosts.

Saved text, produced hook context, accepted draft text, and a model obeying requirements are different observations. Local suites validate data/protocol behavior; live smoke tests validate specific host paths; repository experiments must establish any memory-effectiveness claim.

AI organization and a shared note service are future work. No model training or background note extraction is implemented.
