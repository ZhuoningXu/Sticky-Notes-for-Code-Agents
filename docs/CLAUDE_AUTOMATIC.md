# Claude automatic note delivery

After connecting a Claude Desktop Code session, run `/sticky-auto on`. Each eligible user submission reads that session's saved notes and adds them as model context. **No Insert click is needed.** The visible task text stays unchanged.

For building, plugin upload and first connection, use [Getting started](GETTING_STARTED.md). For a repeatable OFF → ON comparison, use the [short article demo](../demo/README.md#short-article-demo).

## Connect and enable

1. Open the native app and a local Claude Desktop Code session with Sticky Notes Bridge installed.
2. In that session, run `/sticky-connect <absolute bridge path>`, using the app's data directory plus `/bridge`. Paths with spaces need no literal quote characters.
3. Run `/sticky-status`. Select the matching native group and compare its **… → Delivery & history → Next submission → Bound session** ID.
4. Add notes, wait for Save, enable the global switch and the group. The group menu says **Pause this conversation** when enabled; otherwise click **Enable this conversation**.
5. Run `/sticky-auto on` in that session. Expect `Sticky Notes Automatic ON`.
6. Send an ordinary task without Insert. Check `/sticky-status` and the response.

The native **Codex delivery mode** picker controls Codex only. Neither Codex hooks nor MCP is required for Claude. Connection does not force native group selection.

## Commands and switches

| Control | Effect |
| --- | --- |
| `/sticky-connect <path>` | Bind this exact session; automatic mode starts off, including reconnects. |
| `/sticky-auto on` | Read current saved notes when this session submits an eligible user message. |
| `/sticky-auto off` | Return to manual Insert. |
| `/sticky-status` | Show binding, automatic mode and last automatic outcome. |
| `/sticky-disconnect` | End the connection and automatic delivery. |
| Native global/group switch | Permit or pause future delivery; the automatic opt-in remains configured. |

Save an edit before sending the next message. It does not change an already submitted request. Pausing does not erase notes in conversation history. Use a fresh chat for a clean baseline.

## Reading the result

| Status | Meaning |
| --- | --- |
| Automatic ON | This session opted in; it does not confirm a submission occurred. |
| `global_disabled` | The top native switch prevented addition of notes. |
| `context_prepared` | The adapter built a block; final acceptance is not yet established. |
| `context_accepted` | The host's returned submission result retained the added block. |
| `acceptance_unconfirmed` | The adapter cannot confirm that the returned result retained its block. |
| `submission_dropped` | The submission was stopped. Inspect the displayed error. |

The actual response establishes whether the model followed the requirements. A successful context status alone does not. Native Delivery & history snapshots and byte previews use the Codex format; use `/sticky-status` for Claude's delivery result.

## Limits and draft conflicts

- The complete automatic block is limited to **2,000 UTF-8 bytes**, including its wrapper. Shorten notes if the plugin reports an oversized block. Invalid or ambiguous enabled data stops submission with an explanation rather than silently sending partial instructions.
- The selected native group is not the delivery target. The adapter checks the exact session, project and group binding.
- Empty or paused groups add no context. Slash commands, meta prompts, scheduled/plugin/peer/background messages are skipped.
- If the current note block is already in the submitted text, the automatic adapter avoids duplicating it. An old or malformed block stops submission; remove that complete block or use manual mode and inspect it.
- The plugin preserves task text, attachments and existing context. It does not start an extra model turn or click Send.
- This is per-user-submission delivery, not a promise to insert at every internal model step or after compaction.

## Short before/after check

Follow the [shared demo steps](../demo/README.md#short-article-demo): connect → enable automatic mode → add four notes → global OFF baseline → global ON with the same task → optional saved-marker edit. Keeping the detailed task in one guide avoids conflicting copies.

## Implementation and validation

The Mods `prompt.submit` handler reads `notebook.json` beside the configured bridge directory, checks bridge state and exact identity, appends context, and calls `next` once. The native app is the notebook writer. Note text is not copied into adapter status records.

```sh
node --test development/integrations/claude-code/tests/*.test.js
claude plugin validate development/integrations/claude-code
claude plugin test development/integrations/claude-code
```

These are local checks and do not install the plugin. The [recorded Desktop result](../results/claude-automatic/README.md) includes actual automatic delivery and a saved edit used by the next message. It is one bounded integration observation, not a certification of every Desktop, terminal, VS Code or managed client. See the [adapter README](../development/integrations/claude-code/README.md) for the transport contract.
