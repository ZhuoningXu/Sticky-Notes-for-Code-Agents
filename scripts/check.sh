#!/bin/bash
# Local fixture checks only. No model calls or host configuration changes.
set -euo pipefail
TASK_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$TASK_ROOT"
MODE="${1:---core}"
if [[ "$#" -gt 1 || ( "$MODE" != "--core" && "$MODE" != "--all" ) ]]; then
  printf 'Usage: bash scripts/check.sh [--core|--all]\n' >&2
  exit 2
fi
export PYTHONDONTWRITEBYTECODE=1
MCP_PYTHON="$TASK_ROOT/development/integrations/codex-mcp/.venv/bin/python"
if [[ "$MODE" == "--all" ]]; then
  if [[ ! -x "$MCP_PYTHON" || ! -d development/integrations/codex-ui-probe/node_modules ]]; then
    printf 'Prepare the MCP virtual environment and run npm ci in codex-ui-probe first; see development/README.md.\n' >&2
    exit 2
  fi
  command -v node >/dev/null
  command -v npm >/dev/null
fi
python3 -m unittest discover -s development/integrations/codex/tests -v
python3 -m unittest discover -s experiments/tests -v
bash development/macos/build.sh
development/.cache/native-prototype/build/debug/StickyNotesPrototype --self-check \
  --data-directory "$TASK_ROOT/development/.runs/native-checks"
python3 development/integrations/codex/tests/check_native_payload.py \
  --executable development/.cache/native-prototype/build/debug/StickyNotesPrototype
python3 demo/smoke.py
python3 -m unittest discover -s demo/sample-project -p test_existing.py -v
if [[ "$MODE" == "--all" ]]; then
  "$MCP_PYTHON" -m unittest discover -s development/integrations/codex-mcp/tests -v
  node --test development/integrations/claude-code/tests/*.test.js
  npm --prefix development/integrations/codex-ui-probe run build
  npm --prefix development/integrations/codex-ui-probe test
  "$MCP_PYTHON" -m unittest discover -s development/integrations/codex-ui-probe/tests -v
fi
printf 'Local checks passed (%s). No live-model checks were run.\n' "$MODE"
