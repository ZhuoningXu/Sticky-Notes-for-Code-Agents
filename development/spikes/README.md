# Live integration checks

`codex_smoke.py` exercises the installed Codex app-server using isolated fixture notes. It never edits the desktop composer. Full setup is in [SETUP.md](../../docs/SETUP.md).

## Inspection

```sh
python3 development/spikes/codex_smoke.py --mode inspect --directory "$PWD/development/.runs/codex-smoke"
```

This starts a local app-server and writes `hooks-reviewed.json`, without starting model turns. Review the exact four fixture handlers, executable paths, and scope. `STICKY_NOTES_CODEX` can select the actual Codex executable.

## Live smoke test

```sh
python3 development/spikes/codex_smoke.py --mode smoke --directory "$PWD/development/.runs/codex-smoke" --reviewed-hooks "$PWD/development/.runs/codex-smoke/hooks-reviewed.json"
```

This uses the signed-in Codex account and its configured model. It consumes model quota. Prepare the MCP Python environment first, and keep the run directory inside the checkout so fixture hooks are in scope.

The runner trusts the exact reviewed fixture definitions for this invocation, starts temporary threads, and checks:

1. A code available only through the initial automatic note.
2. A replacement code in the same thread's next turn.
3. No code in a fresh thread when global delivery is off.
4. A code read with the MCP tools while the fixture hook is in Manual mode.

Successful evidence includes source hashes for `hook.py` and `configure.py`. The installer checks those hashes before writing an installation receipt. An old report is not valid evidence for changed hook code.

Reports, stderr, and fixture data stay under ignored `.runs/`. Do not upload raw reports or use the real native notebook as a fixture. The runner does not test real compaction, the desktop draft, Claude, or memory effectiveness on coding tasks.

## Scope

This runner verifies the four Codex fixture paths above. It does not exercise the Claude adapter, native Codex Insert, real compaction, or repository-task memory effectiveness. Use the [demo guide](../../demo/README.md) for user-facing host checks and the [evidence index](../../docs/ENGINEERING_CHECKS.md) for recorded results.
