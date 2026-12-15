# Development

The [macOS app](macos/README.md) owns the notes. The [Codex hook](integrations/codex/README.md), [Claude Code plugin](integrations/claude-code/README.md), and [MCP server](integrations/codex-mcp/README.md) read the same file. See [how a note reaches a chat](docs/integration_design.md) for the data flow.

## Local checks

From the project root, with Swift 5.9+ and Python 3.9+ on macOS, run

```sh
bash scripts/check.sh --core
```

This builds the app and checks editing, chat selection, hook delivery, and the demo using temporary data. For the MCP tests, Claude plugin tests, and optional [UI probe](integrations/codex-ui-probe/README.md), install Python 3.12 and Node.js 20+ with npm, then run

```sh
python3.12 -m venv development/integrations/codex-mcp/.venv
development/integrations/codex-mcp/.venv/bin/python -m pip install -r development/integrations/codex-mcp/requirements.txt
npm --prefix development/integrations/codex-ui-probe ci --ignore-scripts
bash scripts/check.sh --all
```


The local suite runs without model calls. Live checks use an existing account and consume quota.

## Results

- [Local evaluation](../results/engineering/README.md). The hook ran 19 scenarios five times each. [Run the evaluation or analyze the saved rows](../experiments/README.md).
- [Codex connection and MCP](../results/live-smoke/README.md). Four requests cover a new note, an edit, a pause, and a tool call. Repeat with [the smoke runner](spikes/README.md).
- [Python parser](../results/delivery-pilot/README.md). All six solutions passed the seven tests. The [native editor example](../results/native-coding/README.md) uses notes entered in the app.
- [Claude Code drafts](../results/claude-demo/README.md) and [automatic delivery](../results/claude-automatic/README.md). The first example shows Insert and Copy. The second follows an edit to the closing line of an article.

## Local files

The default data directory is `development/.data/native-ui-prototype/`. It holds `notebook.json` and the `bridge/` folder. Builds go to `development/.cache/`. Test workspaces, installation backups, and raw logs go to `development/.runs/`. Git ignores these folders because they can contain personal notes, session IDs, and local paths.
