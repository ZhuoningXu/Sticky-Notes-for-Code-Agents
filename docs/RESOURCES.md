# Hardware, costs, and configuration

## Hardware and API costs

We built and tested Sticky Notes on an Apple silicon Mac. The editor, MCP server, and local tests run on the CPU without a dedicated GPU. They make no model calls, so the API cost is **$0**.

We used existing Codex and Claude subscriptions for the live demos. The team budgeted **USD 200** for subscriptions. Live prompts count toward the signed-in account's quota. The adapters use the client's existing connection and need no separate API key.

## What to install

| Task | Requirements |
| --- | --- |
| [Build the editor](GETTING_STARTED.md#2-build-and-open-the-native-app) | macOS 13+, Git, and Swift 5.9+ from Xcode or Command Line Tools. See [Package.swift](../development/macos/Package.swift). |
| [Run the Python evaluation](../experiments/README.md#run-locally) | Python 3.9+ on macOS or Linux. The evaluator uses the standard library. |
| [Run the core or full test suite](../development/README.md#local-checks) | Core tests use the Mac build tools and Python 3.9+. The full suite adds Python 3.12, Node.js 20+, and npm. |
| [Replay both adapters](../experiments/README.md#replay-and-snapshot-recovery) | The macOS editor build, Python 3.9+, and Node.js 20+. |
| [Connect Codex](SETUP.md) | A signed-in Codex installation with app-server and hook support, `/usr/bin/python3`, and the Python 3.12 MCP environment. The setup check sends four prompts. |
| [Connect Claude Code](GETTING_STARTED.md#3-package-and-install-the-claude-plugin) | Python 3.9+ to package the plugin and a signed-in Claude Desktop installation with the Code tab and plugin support. |
| [Read notes through MCP](../development/integrations/codex-mcp/README.md) | Python 3.12, the [pinned MCP dependencies](../development/integrations/codex-mcp/requirements.txt), and an MCP client. |

The optional UI probe has its own [npm dependencies](../development/integrations/codex-ui-probe/package-lock.json). The [evaluation configuration](../experiments/cases.json) sets the test inputs, repeats, and timeout.

## Local settings

The default data directory is `development/.data/native-ui-prototype` inside the checkout. Use absolute paths on your Mac in place of the examples below.

| Setting | Example | Purpose |
| --- | --- | --- |
| App and MCP `--data-directory` | `/absolute/notes` | Folder containing the saved notebook. |
| Codex installer `--project-root` | `/absolute/project` | Project folder where the hooks apply, including subfolders. |
| Codex installer `--notebook` | `/absolute/notes/notebook.json` | Same notebook used by the editor. |
| `STICKY_NOTES_CODEX` | `/absolute/bin/codex` | Path to Codex if the setup script cannot find it. |
| Claude Code `/sticky-connect` | `/sticky-connect /absolute/notes/bridge` | Connect the current chat to the app's bridge. |

The [Codex configuration script](../development/integrations/codex/configure.py) sets `STICKY_NOTES_NOTEBOOK` and `STICKY_NOTES_PROJECT_ROOT` for the hooks. Tests can set `STICKY_NOTES_RUNTIME_DIR` to keep their snapshots and logs in a separate location.

If you move the notebook, update the app and MCP paths, [rerun the Codex installer](SETUP.md#4-install-the-scoped-hooks), and [reconnect Claude Code](GETTING_STARTED.md#6-connect-this-session-and-select-its-note-group) using the new bridge path.
