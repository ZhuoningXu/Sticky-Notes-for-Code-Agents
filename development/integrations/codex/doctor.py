#!/usr/bin/env python3
"""Read-only local setup checks. No model calls, trust writes or chat discovery."""
import argparse
import hashlib
import importlib.util
import json
import os
import shlex
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path, limit=16 * 1024 * 1024):
    if path.stat().st_size > limit:
        raise ValueError("File exceeds the supported size.")
    return json.loads(path.read_text(encoding="utf-8"))


def inspect(project, notebook, codex_home):
    project, notebook, codex_home = map(lambda p: Path(p).resolve(), (project, notebook, codex_home))
    checks = []
    def check(name, ok, success, failure):
        checks.append({"name": name, "ok": bool(ok), "message": success if ok else failure})
    check("repository", project.is_dir(), "Working repository exists.", "Choose an existing working repository.")
    try:
        book = read(notebook)
        valid = isinstance(book, dict) and book.get("schemaVersion") == 1 and isinstance(book.get("conversations"), list)
    except (OSError, ValueError):
        valid = False
    check("notebook", valid, "Saved notebook is readable.", "Open the native app and save a valid notebook first.")
    try:
        receipt = read(notebook.parent / "bridge/codex-hook/installation.json", 128 * 1024)
        valid_receipt = (receipt.get("schemaVersion") == 1 and receipt.get("smokePassed") is True
                         and receipt.get("projectRoot") == str(project) and receipt.get("notebook") == str(notebook)
                         and receipt.get("hookScript") == str(HERE / "hook.py"))
        hashes = receipt.get("codeSha256", {})
        valid_code = all(hashes.get(name) == hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("hook.py", "configure.py"))
    except (OSError, ValueError, AttributeError, TypeError):
        valid_receipt = valid_code = False
    check("receipt", valid_receipt, "Installation receipt matches this repository and notebook.",
          "Install verified hooks for this repository and notebook; a different scope needs an explicit replacement.")
    check("adapter", valid_code, "Adapter matches recorded smoke-test source hashes.",
          "Matching smoke evidence is missing or adapter code changed; rerun the basic smoke check.")
    spec = importlib.util.spec_from_file_location("sticky_doctor_configure", HERE / "configure.py")
    configure = importlib.util.module_from_spec(spec); spec.loader.exec_module(configure)
    generated = configure.configuration("/usr/bin/python3", notebook, None, project)
    try:
        configured = read(codex_home / "hooks.json", 4 * 1024 * 1024).get("hooks", {})
        # Duplicate definitions would cause multiple invocations and are not healthy.
        exact = all(configured.get(event, []).count(groups[0]) == 1 for event, groups in generated["hooks"].items())
        own_count = sum(str(HERE / 'hook.py') in shlex.split(handler.get('command', ''))
                        for groups in configured.values() for group in groups for handler in group.get('hooks', []))
        exact = exact and own_count == 4
    except (OSError, ValueError, AttributeError, TypeError):
        exact = False
    check("hooks", exact, "All four scoped hook definitions are present exactly once.",
          "Hook definitions are missing, duplicated or different. Review setup before applying changes.")
    return {"schemaVersion": 1, "ok": all(c["ok"] for c in checks), "checks": checks,
            "note": "Local files checked only. Live Codex trust/login and model behavior are not verified by this check."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--notebook", type=Path, required=True)
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    print(json.dumps(inspect(args.project_root, args.notebook, home)))


if __name__ == "__main__":
    main()
