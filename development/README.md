# Development guide

Start with the [product README](../README.md) for features and [SETUP.md](../docs/SETUP.md) for a fresh installation. This directory contains the source and experimental adapters, not preconfigured user data.

## Components

| Directory | Responsibility |
| --- | --- |
| `macos/` | SwiftUI/AppKit editor, JSON persistence, group selection, local bridge, title lookup, message following. |
| `integrations/codex/` | Submission/compaction hooks, reviewed installation, explicit session registration, metadata-only titles. |
| `integrations/codex-mcp/` | Read-only stdio MCP service with a pinned Python environment. |
| `integrations/claude-code/` | Experimental explicit connection and draft append through the Mods API. |
| `integrations/codex-ui-probe/` | Experimental MCP App capability display and user-triggered draft marker. |
| `spikes/` | Opt-in live Codex smoke runner; separate from local tests. |

The native app is the notebook's only writer. A shared SQLite service is not implemented. See [architecture](docs/integration_design.md) before changing session identity or delivery timing.

## Local checks

Run from the repository root. The core suite requires macOS, Swift tools 5.9+, and Python 3:

```sh
bash scripts/check.sh --core
```

This runs hook/title/setup and evaluation/export/isolation tests, builds the native app, runs Swift self-checks, compares native/Python payloads, and exercises the local demo with temporary fixture data. It does not register hooks or invoke a model.

Run `python3 experiments/evaluate.py --output development/.runs/evaluation` from the repository root for the separate 95-invocation engineering evaluation. Methods, baselines, data and shared results are in the [evaluation guide](../experiments/README.md). Costs and tested versions are in [resources](../docs/RESOURCES.md).

For all adapters, prepare Python 3.12 and Node.js 20+ with npm:

```sh
python3.12 -m venv development/integrations/codex-mcp/.venv
development/integrations/codex-mcp/.venv/bin/python -m pip install -r development/integrations/codex-mcp/requirements.txt
npm --prefix development/integrations/codex-ui-probe ci --ignore-scripts
bash scripts/check.sh --all
```

The full suite adds real local MCP stdio handshakes, Claude's mocked draft runtime, and the UI probe build and tests. These are not live Codex/Claude UI tests. A failed or skipped suite must not be counted as passed. The script exits on failure and does not install dependencies automatically.

Individual commands:

```sh
python3 -m unittest discover -s development/integrations/codex/tests -v
development/integrations/codex-mcp/.venv/bin/python -m unittest discover -s development/integrations/codex-mcp/tests -v
node --test development/integrations/claude-code/tests/*.test.js
npm --prefix development/integrations/codex-ui-probe run build
npm --prefix development/integrations/codex-ui-probe test
development/integrations/codex-mcp/.venv/bin/python -m unittest discover -s development/integrations/codex-ui-probe/tests -v
```

Run native self-checks after building:

```sh
development/.cache/native-prototype/build/debug/StickyNotesPrototype --self-check --data-directory "$PWD/development/.runs/native-checks"
```

## Live verification

The opt-in [smoke runner](spikes/README.md) uses an existing Codex login and model quota. Review exact hooks before running it. The installation guide documents inspect → smoke → dry run → apply. Do not run a live check merely to regenerate a test count.

Historical integration results and their limits are recorded in [verification status](docs/codex_integration.md). Raw reports contain local paths/identifiers and stay in ignored `.runs/`; they are not bundled proof for a fresh installation.

## Local files

```text
development/.data/native-ui-prototype/
  notebook.json                 User notes and settings
  bridge/
    state.json                  Native draft bridge gates and bindings
    sessions/                   Adapter registrations
    commands/                   Pending draft requests
    results/                    Draft acknowledgements
    codex-hook/                 Receipt, audits, status, locks, snapshots

development/.runs/             Tests, live reports, install/config backups
development/.cache/            Build and package caches
```

Only local tests use temporary fixtures. Do not edit a running user's notebook from a second process. Do not commit notes, snapshots, logs, installation receipts, user configuration, or authentication files.

## Contribution scope

Keep code and maintained documentation in English; the UI supports English and Chinese. Preserve existing data and bindings when updating the schema. Keep host integration claims separate from local protocol test results.

The current engineering milestone includes Connection setup, explicit external repository
scope, delivery details, live byte counts, edit recovery and the [demo walkthrough](../demo/README.md).

The [Claude Desktop walkthrough](../demo/CLAUDE_RECORDING.md) has passed a real
desktop rehearsal with coding, tests and note controls. Remaining work includes
fresh-machine installation, recording/presenting the workflow and the separate
Codex UI checklist. Real compaction experiments are deferred. Automatic Claude
injection, sidebar following, AI organization and the larger repository-task study
remain future work.
The pre-submit sidebar-follow workflow remains unsolved; submission polling is not UI selection.
