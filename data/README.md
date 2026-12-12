# Data and fixtures

We wrote the local fixtures and included them in this repository. Run the evaluator directly from the checkout.

| Input | Location | Preparation |
| --- | --- | --- |
| Delivery and guard scenarios | [cases.json](../experiments/cases.json) | Runner creates disposable notebooks and synthetic events. |
| Coding demo | [sample project](../demo/sample-project) | Run `python3 demo/prepare.py` to copy the untouched starter. |
| Live note/MCP checks | [smoke runner](../development/spikes/codex_smoke.py) | Generates random verification codes in isolated temporary chats. Uses Codex quota. |

The shared `results/` include synthetic test inputs, recorded metrics, generated
code from the coding pilot, and selected model responses from the live demos.
User notebooks, history, snapshots, session registrations, live raw logs, account
configuration and API keys stay excluded from Git. The live-results exporter copies only the fields listed in its schema.

Each result directory records its inputs, configuration, and observed outputs.
