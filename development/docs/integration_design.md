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

The app polls local registrations/audit metadata. Codex registrations remain useful while idle without advertising a live draft connection. The `followActiveConversation` JSON flag controls **Follow latest Codex message**.

Only exact registered UserPromptSubmit events can trigger that selection change. Background/compaction events, other projects, future timestamps, and duplicate/older messages are ignored. Editing in the active note window defers a switch; manual selection disables following.

This mode runs after submission. The required **switch desktop chat → edit notes → send** workflow still needs manual native selection. No supported global selected-chat signal has been verified. The app does not implement Accessibility, screenshot, clipboard, or private UI-state scraping to infer it.

## MCP

The official Python SDK serves two read-only tools over stdio: list group metadata, then read an explicit UUID. Paused groups return no instruction text. There is no implicit “current group” or verified binding between an arbitrary MCP caller and a notebook group.

MCP reads the latest saved notes. Hooks can restore an older active-turn snapshot. These paths are intentionally distinct in the current prototype; MCP availability alone does not force per-turn loading.

## Claude automatic context

After `/sticky-connect`, the session starts in manual mode. `/sticky-auto on` opts it into `prompt.submit`. On each eligible user submission, the plugin reads `notebook.json` and bridge state, validates one exact host/session/project/group binding, and checks the global/group switches. It adds the saved note block to context while preserving task text and other hooks' context; it does not edit the draft or create an extra model turn.

The complete context block is capped at 2,000 UTF-8 bytes. An identical current block in the message is not duplicated; stale/malformed blocks or invalid enabled data stop submission. Paused/empty states add nothing. Reconnecting resets the opt-in. Slash commands and background/meta/plugin triggers are skipped. `/sticky-status` distinguishes prepared, accepted, dropped and unconfirmed outcomes. The native Codex snapshot preview is not a Claude delivery receipt.

## Draft bridge

Native Insert requires an explicitly bound live adapter with draft capability. The command includes session ID, group ID, request ID, frozen text, and a 15-second expiry. A matching acknowledgement confirms the adapter's result. The native manual-draft cap is 256 KiB, separate from the hook cap.

The Claude prototype uses `$.prompt.fill` to append, never submit. It checks exact bindings and enable gates, detects identical blocks, and refuses a conflicting old version rather than overwriting user draft text. Uncertain writes are not automatically retried.

Codex hook registrations advertise `canInsertDraft:false`. The separate MCP App probe checks a host-advertised draft extension, but no native Codex Insert integration has been verified.

## Evidence and scope

The installer preserves existing handlers, verifies exact trust hashes, and requires matching live smoke evidence before producing the native receipt. It does not configure MCP. The source checkout is distinct from the configured working repository. `--project-root` selects one repository scope (including subdirectories); default data and backups remain in the source checkout. The connection helper accepts an explicit notebook directory and validates the invoking chat against the receipt scope. Remote hosts are not supported.

Saved text, produced hook context, accepted draft text, and a model obeying requirements are different observations. Local suites validate data/protocol behavior; live smoke tests validate specific host paths; repository experiments must establish any memory-effectiveness claim.

AI organization and a shared note service are future work. No model training or background note extraction is implemented.

## Editing recovery and delivery inspection

Each conversation optionally stores `history`, a bounded array of previous instruction
lists with IDs, timestamps, and operation labels. Missing history migrates to an empty
array. The native writer captures changes atomically with the notebook; typing within
two seconds is coalesced. History is bounded to 20 entries / 256 KiB per group and is
never included in the hook or MCP instruction output. Whole-group deletion removes it.
Restore preserves instruction IDs and captures the state it replaces.

The native byte counter uses the hook's whitespace and wrapper rules, verified against
the Python payload for Unicode and length boundaries. It uses a fixed-width placeholder
for the version hash. Details reads only a validated active snapshot path with matching
session, group, turn, byte length, and content hash. It compares the frozen text with
saved notes; it never infers model compliance from a local record.

Connection setup copies explicit review/install/bind commands. The read-only doctor
checks local scope, notebook, receipt, adapter source hashes and exact hook definitions.
It does not query live trust, submit model prompts or modify user configuration.
