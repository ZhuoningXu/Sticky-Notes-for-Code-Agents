#!/usr/bin/env python3
"""Compare explicit prompt notes with automatic hooks in isolated coding runs.

This is a programmatic delivery-path pilot, NOT a human Copy/Paste timing study.
The notebook is a disposable fixture, not the running native app's notebook.
Inspect the generated hooks first; --run sends real Codex turns and uses quota.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import time
import uuid
from live_coding import ROOT, NOTES, PROMPT, Rehearsal, configure, hook, sha, smoke


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    directory = args.directory.resolve()
    if not directory.is_relative_to(ROOT / "development/.runs"):
        raise ValueError("Use a disposable directory under development/.runs")
    directory.mkdir(parents=True, exist_ok=True)
    notebook = directory / "notebook.json"
    generated = configure.configuration("/usr/bin/python3", notebook, None, ROOT)
    overrides = {"hooks." + event: groups for event, groups in generated["hooks"].items()}
    reviewed_path = directory / "hooks-reviewed.json"
    if args.run:
        overrides["hooks.state"], keys = smoke.isolate_hooks(json.loads(reviewed_path.read_text()), generated)
    client = smoke.Client(overrides, directory)
    try:
        environment = Rehearsal.initialize(client)
        inventory = client.call("hooks/list", {"cwds": [str(ROOT)]})
        if not args.run:
            reviewed_path.write_text(json.dumps(inventory, indent=2))
            print(json.dumps(generated, indent=2))
            print("Review these exact fixture commands and hook.py, then repeat with --run.")
            return
        smoke.verify_isolation(inventory, keys)
        if (directory / "raw-report.json").exists():
            raise ValueError("Refusing to overwrite a previous comparison")
        # Use the same collector as the native rehearsal; only note preparation
        # and prompt submission are programmatic in this separate fixture pilot.
        experiment = Rehearsal.__new__(Rehearsal)
        experiment.directory, experiment.notebook, experiment.client = directory, notebook, client
        experiment.environment, experiment.model = environment, None
        experiment.source_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        paths = [Path(__file__), ROOT / "experiments/live_coding.py", ROOT / "development/integrations/codex/hook.py",
                 ROOT / "development/integrations/codex/configure.py"]
        experiment.source_hashes = {str(p.relative_to(ROOT)): sha(p) for p in paths}
        experiment.runs, experiment.error, experiment.busy = {}, None, False
        for key in ["manual-1", "auto-1", "auto-2", "manual-2", "manual-3", "auto-3"]:
            workspace = directory / key
            shutil.copytree(ROOT / "demo/sample-project", workspace, ignore=shutil.ignore_patterns("__pycache__"))
            params = {"cwd": str(workspace), "ephemeral": True, "approvalPolicy": "never", "sandbox": "workspace-write"}
            if experiment.model:
                params["model"] = experiment.model
            response = client.call("thread/start", params)
            experiment.model = experiment.model or response["model"]
            if response["model"] != experiment.model:
                raise RuntimeError("Model changed between conditions")
            session_id = response["thread"]["id"]
            automatic = key.startswith("auto")
            group = {"id": str(uuid.uuid4()).upper(), "title": key, "host": "Codex", "hostSessionID": session_id,
                     "project": str(workspace), "enabled": True,
                     "instructions": [{"id": str(uuid.uuid4()).upper(), "text": text} for text in NOTES]}
            book = {"schemaVersion": 1, "isEnabled": True, "deliveryMode": "automatic" if automatic else "manual",
                    "conversations": [group]}
            notebook.write_text(json.dumps(book))
            block = hook.make_snapshot(group, session_id, "preview")["context"].split("\n", 1)[1]
            prompt = PROMPT if automatic else block + "\n\n" + PROMPT
            run = {"key": key, "workspace": str(workspace), "threadID": session_id, "model": response["model"],
                   "sandbox": response.get("sandbox"), "status": "running",
                   "notePreparation": "isolated fixture", "submission": "app-server API",
                   "baselineInput": "programmatic note block; no UI paste" if not automatic else "installed hook code",
                   "before": {p.name: sha(p) for p in workspace.iterdir() if p.is_file()}}
            experiment.runs[key] = run
            print("Running " + key + " with " + experiment.model, flush=True)
            experiment.execute(run, prompt)
            print(json.dumps({k: run.get(k) for k in ["key", "status", "outcome", "elapsedSeconds", "error"]}), flush=True)
            if run["status"] == "error":
                break
        experiment.save()
        print("Saved " + str(directory / "raw-report.json"), flush=True)
    finally:
        client.close()


if __name__ == "__main__":
    main()
