# Local engineering evaluation

The evaluator ran 19 scenarios with synthetic events and a temporary notebook.

## Fresh note payload comparison

| Method | Exact fresh payload / nonempty submissions |
| --- | --- |
| no_reattachment | 0 / 35 |
| ideal_manual_refresh | 35 / 35 |
| automatic_hook | 35 / 35 |

The evaluator builds a reference block from the saved notes. It compares that block with
the hook output and with an empty attachment. Only submissions with active notes count here.

## Automatic hook outcomes

- Exact output/status, clean exit and unchanged notebook: 95 / 95.
- Guard/error cases with their expected outcome: 55 / 55.
- Empty-group checks: 5 / 5.
- Full hook process time (startup and file I/O included): median 25.318 ms, p95 27.291 ms; range 23.758-28.784 ms, n=95.

A paused group should skip delivery. Oversized notes should block it. Both outcomes count
as passes when they match the scenario. Times cover the local Python process.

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
This estimate counts one Copy and one Paste per submission with active notes.

## Reproduce and inspect

Run `python3 experiments/evaluate.py --output development/.runs/evaluation` from the repository root.
Run `python3 experiments/evaluate.py --summarize results/engineering/report.json --output development/.runs/reanalysis` to regenerate analysis from recorded rows.
The [JSON report](report.json) includes every synthetic output, check, runtime version and source hash.
See [methodology](../../experiments/README.md) for assumptions, failure cases and limits.
