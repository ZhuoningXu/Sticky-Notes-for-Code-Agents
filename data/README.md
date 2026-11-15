# Data and fixtures

This milestone uses team-authored synthetic fixtures, not downloaded repositories,
private chats, or a public benchmark. No dataset account, permission, preprocessing,
or network download is required for the local evaluation.

| Input | Location | Preparation |
| --- | --- | --- |
| Delivery and guard scenarios | [cases.json](../experiments/cases.json) | Runner creates disposable notebooks and synthetic events. |
| Coding demo | [sample project](../demo/sample-project) | Run `python3 demo/prepare.py` to copy the untouched starter. |
| Live note/MCP checks | [smoke runner](../development/spikes/codex_smoke.py) | Generates random verification codes in isolated temporary chats. Uses Codex quota. |

Only fabricated instruction text and synthetic outputs are committed in `results/`.
User notebooks, history, snapshots, session registrations, live raw logs, account
configuration and API keys stay excluded from Git. The live-results exporter uses
an allowlist rather than copying raw reports and removing a few known fields.

The roughly 40 repository-issue tasks mentioned as a possible later study have not
been collected or evaluated. There is no claim of results on that dataset. Context
compaction experiments are outside the current milestone.
