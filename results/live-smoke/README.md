# Live Codex fixture result

Four isolated Codex app-server chats tested initial delivery, a saved edit, pause and MCP access.

Client: Codex `0.169.0-alpha.11.1`. Resolved model: `gpt-6-astra`. Requested effort: `low`.

| Check | Expected synthetic answer | Observed answer | Seconds (one observation) |
| --- | --- | --- | --- |
| hook_initial | `PIN-9CA595BAC9A3` | `PIN-9CA595BAC9A3` | 3.042 |
| hook_revision | `PIN-BA41F1050577` | `PIN-BA41F1050577` | 1.989 |
| global_pause_fresh_thread | `NO_PINNED_CODE` | `NO_PINNED_CODE` | 3.927 |
| codex_mcp_read | `MCP-64F234E9DB89` | `MCP-64F234E9DB89` | 11.612 |

The MCP check observed completed `list_note_groups` and `read_pinned_notes` calls on the fixture server.
The runner verified that only the four reviewed fixture hooks were enabled/trusted for this process.
The pause check started in a fresh chat so earlier notes could not affect the answer. Times include the model turn and local processing.

The [sanitized JSON](report.json) includes prompts, outputs, versions, tool names and adapter hashes.
Raw model events, local paths, session IDs, notebook snapshots and host configuration are excluded.

## Reproduce

Follow [inspect → smoke in SETUP.md](../../docs/SETUP.md#3-verify-in-isolated-codex-test-chats), then export:

```sh
python3 experiments/export_live_smoke.py \
  --input development/.runs/codex-smoke/report.json \
  --output development/.runs/live-summary.json
```

Random fixture codes will differ. Export only a successful run after isolation has been verified.
The exported summary is not an installation receipt and cannot unlock Automatic mode.

The runner checks the current hook inventory before starting. This avoids selecting the wrong hook if the host has changed the order of installed hooks.
