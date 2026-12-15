# Local engineering evaluation

19 of 19 scenarios passed on every repetition.
Each run used a synthetic event and a temporary notebook.

## Automatic hook outcomes

- Calls matching the expected outcome: 95/95
- Guard and error cases: 55/55
- Empty note groups: 5/5

A paused group lets the message through without notes. Oversized notes stop the request.
We checked each result against the expected behavior below.

The local hook took 23.8–28.8 ms including startup and file access. The median was 25.3 ms and the 95th percentile was 27.3 ms.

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

## Reproduce and inspect

Run `python3 experiments/evaluate.py --output development/.runs/evaluation` from the repository root.
Run `python3 experiments/evaluate.py --summarize results/engineering/report.json --output development/.runs/reanalysis` to regenerate analysis from recorded rows.
The [JSON report](report.json) includes the synthetic inputs, outputs, checks, and runtime versions.
See the [evaluation guide](../../experiments/README.md) for the test cases and scoring rules.
