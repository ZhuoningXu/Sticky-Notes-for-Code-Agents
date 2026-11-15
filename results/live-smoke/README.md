# Live Codex fixture result

Recorded November 15, 2026. Four real model turns through isolated ephemeral Codex app-server chats.

Client: Codex `0.169.0-alpha.11.1`. Resolved model: `gpt-6-astra`. Requested effort: `low`.

| Check | Expected synthetic answer | Observed answer | Seconds (one observation) |
| --- | --- | --- | --- |
| hook_initial | `PIN-9CA595BAC9A3` | `PIN-9CA595BAC9A3` | 3.042 |
| hook_revision | `PIN-BA41F1050577` | `PIN-BA41F1050577` | 1.989 |
| global_pause_fresh_thread | `NO_PINNED_CODE` | `NO_PINNED_CODE` | 3.927 |
| codex_mcp_read | `MCP-64F234E9DB89` | `MCP-64F234E9DB89` | 11.612 |

The MCP check observed completed `list_note_groups` and `read_pinned_notes` calls on the fixture server.
The runner verified that only the four reviewed fixture hooks were enabled/trusted for this process.
It did not alter persistent host settings or the real notebook. The pause check used a fresh chat,
so it does not claim that pausing erases previously supplied instructions.

This is a four-check integration result, not a model comparison, coding benchmark, full native UI
acceptance, or memory/compaction experiment. Times are single-run observations of a complete model
turn with local orchestration, not a latency guarantee. Account quota was used; tokens and dollars
were not measured. No real compaction event was observed in the recorded turns.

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

Before the shared run, an initial attempt exposed an isolation weakness: an old receipt indexed
hooks by their former positions. The helper now uses the current inventory and refuses to start
if another hook is enabled. The earlier attempt is excluded from this shared result; its fixture
sessions were not imported into the real notebook. Regression tests cover inserted/reordered hooks.
