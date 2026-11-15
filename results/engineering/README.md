# Local engineering evaluation

Recorded 2026-11-15T22:26:38.775840+00:00. Synthetic fixtures; no model calls or compaction events.

## Fresh note payload comparison

| Method | Exact fresh payload / nonempty submissions |
| --- | --- |
| no_reattachment | 0 / 35 |
| ideal_manual_refresh | 35 / 35 |
| automatic_hook | 35 / 35 |

The manual baseline is an idealized correct copy/paste, not observed UI behavior. Its perfect
score follows from its definition. No reattachment means no **new** notes are appended;
it says nothing about what an agent retains in earlier context. This comparison measures
fresh payload delivery, not coding success, memory, or instruction following.

## Automatic hook outcomes

- Exact output/status, clean exit and unchanged notebook: 95 / 95.
- Guard/error cases with their expected outcome: 55 / 55.
- Empty-group checks: 5 / 5.
- Full hook process time (startup and file I/O included): median 25.318 ms, p95 27.291 ms; range 23.758-28.784 ms, n=95.

These are five repetitions of a small designed scenario set, not independent users or
repository tasks. Guard cases include expected blocks and skips, not application failures.
Timing is local subprocess overhead, not model latency or a comparison with human speed.

## Per-scenario outcomes

| Scenario | Category | Expected status | Passed / runs |
| --- | --- | --- | --- |
| initial_notes | comparison | context_prepared | 5 / 5 |
| edited_requirement | comparison | context_prepared | 5 / 5 |
| deleted_requirement | comparison | context_prepared | 5 / 5 |
| other_chat_selected | comparison | context_prepared | 5 / 5 |
| multiline_unicode | comparison | context_prepared | 5 / 5 |
| empty_group | comparison | empty | 5 / 5 |
| history_excluded | comparison | context_prepared | 5 / 5 |
| nested_working_directory | comparison | context_prepared | 5 / 5 |
| global_pause | guard | global_disabled | 5 / 5 |
| group_pause | guard | group_disabled | 5 / 5 |
| manual_mode | guard | manual_mode | 5 / 5 |
| unbound_chat | guard | unbound | 5 / 5 |
| outside_repository | guard | ignored (no status) | 5 / 5 |
| subagent_event | guard | ignored (no status) | 5 / 5 |
| oversized_notes | guard | blocked_adapter_error | 5 / 5 |
| invalid_notebook_json | guard | blocked_adapter_error | 5 / 5 |
| duplicate_binding | guard | blocked_adapter_error | 5 / 5 |
| missing_turn_identity | guard | blocked_adapter_error | 5 / 5 |
| missing_notebook | guard | notebook_missing | 5 / 5 |

## Workflow operation estimate

For these nonempty submissions, ideal manual refresh requires 70 Copy/Paste operations; automatic delivery requires 0.
One Copy and one Paste per nonempty submission; setup, editing, focus, group selection and sending are excluded. Not observed user actions or measured time.

## Reproduce and inspect

Run `python3 experiments/evaluate.py --output development/.runs/evaluation` from the repository root.
Run `python3 experiments/evaluate.py --summarize results/engineering/report.json --output development/.runs/reanalysis` to regenerate analysis from recorded rows.
The [JSON report](report.json) includes every synthetic output, check, runtime version and source hash.
See [methodology](../../experiments/README.md) for assumptions, failure cases and limits.
