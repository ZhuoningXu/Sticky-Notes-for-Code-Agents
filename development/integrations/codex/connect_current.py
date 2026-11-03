#!/usr/bin/env python3
"""Explicitly bind the Codex chat running this tool to a native note group.

Uses the invoking tool's CODEX_THREAD_ID, never a most-recent-session lookup.
This registration does not simulate a hook invocation or submit any context.
The native app remains the only writer of notebook.json.
"""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time


def main():
    root = Path(__file__).resolve().parents[3]
    directory = root / "development/.data/native-ui-prototype"
    session_id = os.environ.get("CODEX_THREAD_ID")
    if not session_id or len(session_id) > 4096:
        raise RuntimeError("Run this command as a tool inside the intended Codex chat; CODEX_THREAD_ID is required.")
    receipt = json.loads((directory / "bridge/codex-hook/installation.json").read_text())
    if receipt.get("projectRoot") != str(root) or receipt.get("smokePassed") is not True:
        raise RuntimeError("Install and verify this project's Codex hooks first.")
    if Path.cwd().resolve() != root:
        raise RuntimeError("Run from this project's root directory.")
    key = hashlib.sha256(("Codex\n" + session_id).encode()).hexdigest()
    target = directory / "bridge/sessions" / (key + ".json")
    target.parent.mkdir(parents=True, exist_ok=True)
    registration = {"schemaVersion": 1, "host": "Codex", "sessionID": session_id,
                    "projectRoot": str(root), "title": root.name + " · " + session_id[:8],
                    "canInsertDraft": False, "attached": True, "updatedAt": time.time(),
                    "source": "explicit-current-codex-tool-binding"}
    fd, temporary = tempfile.mkstemp(dir=target.parent, prefix=".register-")
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(registration, stream)
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)
    print("Registered this exact Codex chat for the native app: " + session_id)
    print("No model context was injected and no message was sent. Select the matching note group.")


if __name__ == "__main__":
    main()
