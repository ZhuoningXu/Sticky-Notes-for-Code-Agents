# Data and fixtures

We wrote the local fixtures and included them in this repository. Run the evaluator directly from the checkout.

| Input | Location | Preparation |
| --- | --- | --- |
| Delivery and guard scenarios | [cases.json](../experiments/cases.json) | Runner creates disposable notebooks and synthetic events. |
| Coding demo | [sample project](../demo/sample-project) | Run `python3 demo/prepare.py` to copy the untouched starter. |
| Live note/MCP checks | [smoke runner](../development/spikes/codex_smoke.py) | Generates random verification codes in isolated temporary chats. Uses Codex quota. |

The [results](../development/README.md#results) include test inputs, metrics, six parser solutions, and selected replies. Session IDs, notebooks, and raw events stay on the Mac.
