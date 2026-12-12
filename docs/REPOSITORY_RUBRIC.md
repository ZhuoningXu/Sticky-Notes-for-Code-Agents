# Course project guide

## Demo and application code (5%)

| Component | Where to look |
| --- | --- |
| Editor, storage and revision history | [macOS app](../development/macos/README.md) and [architecture](../development/docs/integration_design.md) |
| Conversation binding and delivery | [Codex hooks](../development/integrations/codex/README.md) and [Claude plugin](../development/integrations/claude-code/README.md) |
| Read-only access for other clients | [MCP server](../development/integrations/codex-mcp/README.md) and [TA feedback](TA_FEEDBACK.md) |
| Unit, integration and smoke tests | [Test runner](../scripts/check.sh) and [test instructions](ENGINEERING_CHECKS.md) |
| Invalid inputs and recovery | [Expected skips, blocks and fixes](../experiments/README.md#failure-cases-and-interpretation) |

## Experiment results and data (5%)

| Question | Inputs and results |
| --- | --- |
| Does the right group reach the right chat? | The [local evaluator](../experiments/evaluate.py) runs [19 scenarios](../experiments/cases.json) five times each. See [results by scenario](../results/engineering/README.md). |
| What changes when the hook supplies the notes? | The [coding comparison](../results/delivery-pilot/README.md) includes both delivery methods, all six Python solutions, test outcomes and turn times. |
| Does an edit affect the next response? | The [Claude writing task](../results/claude-automatic/README.md) includes the prompts, the changed marker and both replies. |
| How many actions put notes in a draft? | The [Claude coding example](../results/claude-demo/README.md) compares Copy, focus and Paste with one click on Insert. |
| Can a client read notes through MCP? | The [Codex session](../results/live-smoke/README.md) records both tool calls and the answer. |

The [data guide](../data/README.md) lists the inputs. The [evaluation guide](../experiments/README.md) explains how to rerun the checks or regenerate the tables from the recorded data.

## Step-by-step tutorial (5%)

1. Check [requirements and costs](RESOURCES.md), then [build and launch the app](../README.md#quick-start-local-app).
2. Connect [Codex](SETUP.md) or [Claude Desktop Code](GETTING_STARTED.md).
3. Run the [short writing task](../demo/README.md#short-article-demo) or follow the [illustrated coding example](../demo/CLAUDE_RECORDING.md).
4. Compare your output with the [recorded results](ENGINEERING_CHECKS.md#recorded-results). Use [troubleshooting](../README.md#troubleshooting) if a step fails.
