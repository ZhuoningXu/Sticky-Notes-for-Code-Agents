# Sticky Notes: read-only MCP integration

This experimental server exposes the native app's local note groups through the official Python MCP SDK over **stdio**. It can be launched by Codex or another compatible MCP client. It does not edit notes, attach an agent session, insert text into a composer, call a model, or change any agent configuration.

MCP reads are requested by the client. Registering these tools does **not** force every model turn to include the notes, protect previously read text from compaction, or prove that the model followed an instruction. Automatic delivery needs a separate host integration.

## Install in the project

The verified environment is Python 3.12 with official `mcp==1.30.0`. `requirements.txt` pins the complete tested dependency set. Dependencies are installed in a project virtual environment, not as global Python packages.

From the project root, using a Python 3.12 interpreter on your machine:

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

The data directory must be explicit. For a client configuration, use absolute paths for both the Python executable and server script; pass `--data-directory` as two separate arguments. The native app must have already saved a `notebook.json` there. The server opens that file read-only on each call; it does not create a missing notebook or silently replace a damaged one. Stdout is reserved for MCP messages, not human logs.

This directory contains no generated Codex configuration and does not read Codex authentication, conversation files, or settings.

## Tools

| Tool | Input | Output |
| --- | --- | --- |
| `list_note_groups` | None | Group UUIDs, title, host, project, counts, and enabled flags. No instruction text. |
| `read_pinned_notes` | Required `conversation_id` UUID | That group's original instruction objects, counts, and enabled flags. |

Both tools are declared read-only and non-destructive. Returned fields include `global_enabled`, `group_enabled`, and `effective_enabled`. When either switch is off, `read_pinned_notes` returns `status: "paused"` and an empty `instructions` array; `instruction_count` still describes the stored group. The user can continue editing its original text in the native app.

There is no `current` alias or implicit selection. The native UI's selected group never chooses the MCP group. A caller must list groups, select one explicitly, and pass its UUID. That selection also does not prove an authenticated binding to the caller's actual host conversation. The connected MCP client can list metadata for all groups in the data directory, so use a dedicated test directory when appropriate.

The reader accepts the original version-1 notebook shape with missing newer switches, matching the native app's default of enabled. It rejects invalid JSON, unsupported schema versions, invalid IDs, duplicate IDs, and files larger than 16 MiB instead of truncating content. It returns user text as data without rewriting, compressing, or executing it. Pausing cannot remove notes that a client already copied into its earlier context.

## Verification without a model

```sh
PYTHONDONTWRITEBYTECODE=1 development/integrations/codex-mcp/.venv/bin/python \
  -m unittest discover -s development/integrations/codex-mcp/tests -v
```

Reader tests cover global/per-group switches, conversation isolation, explicit UUIDs, old notebook defaults, Unicode preservation, and corrupt-file protection. The protocol test launches a separate stdio server using the SDK's `ClientSession`, performs `initialize`, `list_tools`, and `call_tool`, and checks required arguments, paused reads, structured output, and tool errors. It uses temporary fixture notebooks and never calls an agent or model.

Passing these tests verifies this local MCP transport and reader. A real Codex client connection is a separate integration check.
