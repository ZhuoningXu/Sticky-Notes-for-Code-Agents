# Live integration checks

`codex_smoke.py` exercises the installed Codex app-server using isolated fixture notes. Full setup is in [SETUP.md](../../docs/SETUP.md).

## Inspection

```sh
python3 development/spikes/codex_smoke.py --mode inspect --directory "$PWD/development/.runs/codex-smoke"
```

The inspection step writes `hooks-reviewed.json`. Check the four test hooks, executable paths, and project directory. To choose a specific Codex executable, set `STICKY_NOTES_CODEX`.

## Live smoke test

```sh
python3 development/spikes/codex_smoke.py --mode smoke --directory "$PWD/development/.runs/codex-smoke" --reviewed-hooks "$PWD/development/.runs/codex-smoke/hooks-reviewed.json"
```

This uses the signed-in Codex account and its configured model. It consumes model quota. Prepare the MCP Python environment first, and keep the run directory inside the checkout so fixture hooks are in scope.

The runner starts temporary chats with the reviewed hooks and checks four replies.

1. A code available only through the initial automatic note.
2. A replacement code in the same thread's next turn.
3. No code in a fresh thread when global delivery is off.
4. A code read with the MCP tools while the fixture hook is in Manual mode.

The installer checks the four answers and the verification time in the local smoke report. Rerun the smoke test after changing the adapter.

Local files stay under `development/.runs/`. To share the replies, use the [export command](../../experiments/README.md#codex-integration-checks).

[Sample results](../../results/live-smoke/README.md) · [Demo guide](../../demo/README.md)
