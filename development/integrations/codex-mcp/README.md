# Read notes through MCP

A client can use this server to list note groups and read one by ID. For notes on every message, set up the [Codex hooks](../../../docs/SETUP.md) or [Claude Code plugin](../../../docs/GETTING_STARTED.md).

## Install in the project

We used Python 3.12 and the Python MCP SDK 1.30.0. From the project root, run

```sh
python3.12 -m venv development/integrations/codex-mcp/.venv
development/integrations/codex-mcp/.venv/bin/python -m pip install -r development/integrations/codex-mcp/requirements.txt
```

The environment stays inside `development/` and is excluded from Git. For Codex registration and a complete fresh installation, see [SETUP.md](../../../docs/SETUP.md).

## Server command

From the project root:

```sh
development/integrations/codex-mcp/.venv/bin/python \
  development/integrations/codex-mcp/mcp_server.py \
  --data-directory "$PWD/development/.data/native-ui-prototype"
```

Save a note in the app first. Point `--data-directory` at the folder containing `notebook.json`. When configuring a client, use absolute paths for Python, the script, and the data directory. The server reads the saved file on every call and uses standard input and output for MCP messages.

## Tools

| Tool | Input | Output |
| --- | --- | --- |
| `list_note_groups` | None | Group IDs, titles, hosts, projects, counts, and switch settings. |
| `read_pinned_notes` | Required `conversation_id` UUID | That group's original instruction objects, counts, and enabled flags. |

Call `list_note_groups` first and pass the group's UUID to `read_pinned_notes`. The client can see every group in the configured directory. To share only a subset, use a separate notebook.

When either switch is off, `read_pinned_notes` returns `status: "paused"` and an empty `instructions` array. The `instruction_count` field still shows how many notes are saved. Earlier messages keep their original text.

The reader expects schema version 1 and a notebook up to 16 MiB. If a read fails, check the JSON, group IDs, and file size.

## Local tests

```sh
PYTHONDONTWRITEBYTECODE=1 development/integrations/codex-mcp/.venv/bin/python \
  -m unittest discover -s development/integrations/codex-mcp/tests -v
```

The tests use a temporary notebook to check group selection, the two switches, and Unicode text. A Python SDK client also starts the server and calls both tools. See [the Codex run](../../../results/live-smoke/README.md) for an example of an MCP read.
