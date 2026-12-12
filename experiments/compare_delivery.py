#!/usr/bin/env python3
"""Compare prompt notes with automatic delivery. Use --run to spend Codex quota."""
import argparse
import json
from pathlib import Path
import uuid
from live_coding import ROOT, NOTES, PROMPT, RUN_ORDER, CodingRuns, configure, hook, smoke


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
        environment = CodingRuns.initialize(client)
        inventory = client.call("hooks/list", {"cwds": [str(ROOT)]})
        if not args.run:
            reviewed_path.write_text(json.dumps(inventory, indent=2))
            print(json.dumps(generated, indent=2))
            print("Review these exact fixture commands and hook.py, then repeat with --run.")
            return
        smoke.verify_isolation(inventory, keys)
        if (directory / "raw-report.json").exists():
            raise ValueError("Refusing to overwrite a previous comparison")
        experiment = CodingRuns(directory, notebook, client, environment, extra_sources=[Path(__file__)])
        for key in RUN_ORDER:
            run = experiment.prepare_run(key)
            session_id = run["threadID"]
            automatic = key.startswith("auto")
            group = {"id": str(uuid.uuid4()).upper(), "title": key, "host": "Codex", "hostSessionID": session_id,
                     "project": run["workspace"], "enabled": True,
                     "instructions": [{"id": str(uuid.uuid4()).upper(), "text": text} for text in NOTES]}
            book = {"schemaVersion": 1, "isEnabled": True, "deliveryMode": "automatic" if automatic else "manual",
                    "conversations": [group]}
            notebook.write_text(json.dumps(book))
            prompt = PROMPT
            if not automatic:
                block = hook.make_snapshot(group, session_id, "preview")["context"].split("\n", 1)[1]
                prompt = block + "\n\n" + PROMPT
            run.update(status="running", notePreparation="isolated fixture", submission="app-server API",
                       baselineInput="installed hook code" if automatic else "programmatic note block")
            print("Running " + key + " with " + experiment.model, flush=True)
            experiment.execute(run, prompt)
            print(json.dumps({k: run.get(k) for k in ["key", "status", "outcome", "elapsedSeconds", "error"]}), flush=True)
            if run["status"] == "error":
                break
        print("Saved " + str(directory / "raw-report.json"), flush=True)
    finally:
        client.close()


if __name__ == "__main__":
    main()
