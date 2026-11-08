#!/usr/bin/env python3
"""Explicitly bind the Codex chat running this tool to a native note group.

Uses the invoking tool's CODEX_THREAD_ID, never a most-recent-session lookup.
This registration does not simulate a hook invocation or submit any context.
The native app remains the only writer of notebook.json.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import uuid
import sys


def register(directory, session_id, cwd):
    directory = Path(directory).resolve()
    cwd = Path(cwd).resolve()
    if not session_id or len(session_id) > 4096:
        raise RuntimeError("Run this command as a tool inside the intended Codex chat; CODEX_THREAD_ID is required.")
    try:
        uuid.UUID(session_id)
    except (ValueError, AttributeError):
        raise RuntimeError("CODEX_THREAD_ID is not a valid chat UUID.")
    receipt = json.loads((directory / "bridge/codex-hook/installation.json").read_text())
    root = Path(receipt.get("projectRoot", ""))
    if (receipt.get("schemaVersion") != 1 or receipt.get("smokePassed") is not True
            or not root.is_absolute() or root.resolve() != root
            or Path(receipt.get("notebook", "")).resolve() != directory / "notebook.json"):
        raise RuntimeError("Install and verify hooks for this notebook first.")
    if not cwd.is_relative_to(root):
        raise RuntimeError("This chat's working directory is outside the configured repository.")
    key = hashlib.sha256(("Codex\n" + session_id).encode()).hexdigest()
    target = directory / "bridge/sessions" / (key + ".json")
    target.parent.mkdir(parents=True, exist_ok=True)
    registration = {"schemaVersion": 1, "host": "Codex", "sessionID": session_id,
                    "projectRoot": str(cwd), "title": cwd.name + " · " + session_id[:8],
                    "canInsertDraft": False, "attached": True, "updatedAt": time.time(),
                    "source": "explicit-current-codex-tool-binding"}
    fd, temporary = tempfile.mkstemp(dir=target.parent, prefix=".register-")
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(registration, stream)
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)
    return session_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-directory", type=Path,
                        default=Path(__file__).resolve().parents[3] / "development/.data/native-ui-prototype")
    args = parser.parse_args()
    session_id = register(args.data_directory, os.environ.get("CODEX_THREAD_ID"), Path.cwd())
    print("Registered this exact Codex chat for the native app: " + session_id)
    print("No model context was injected and no message was sent. Select the matching note group.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, TypeError, AttributeError) as error:
        print("Sticky Notes connection stopped: " + str(error), file=sys.stderr)
        sys.exit(1)
