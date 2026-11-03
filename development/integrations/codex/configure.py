#!/usr/bin/env python3
"""Print reviewable Codex hook configuration. Never install or trust hooks."""

import argparse
import json
from pathlib import Path
import shlex
import sys


def configuration(python, notebook, runtime=None, project_root=None):
    script = Path(__file__).with_name("hook.py").resolve()
    command = "env STICKY_NOTES_NOTEBOOK=" + shlex.quote(str(Path(notebook).resolve()))
    if runtime:
        command += " STICKY_NOTES_RUNTIME_DIR=" + shlex.quote(str(Path(runtime).resolve()))
    if project_root:
        command += " STICKY_NOTES_PROJECT_ROOT=" + shlex.quote(str(Path(project_root).resolve()))
    command += " " + shlex.quote(python) + " " + shlex.quote(str(script))
    handler = {"type": "command", "command": command, "timeout": 5}
    return {"hooks": {
        "SessionStart": [{"hooks": [{**handler, "additionalContextLimit": 0}]}],
        "UserPromptSubmit": [{"hooks": [{**handler, "additionalContextLimit": 0}]}],
        "PostCompact": [{"hooks": [dict(handler)]}],
        "SessionEnd": [{"hooks": [{**handler, "timeout": 3}]}],
    }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebook", required=True)
    parser.add_argument("--runtime")
    parser.add_argument("--project-root", help="Restrict all hooks to this project root and its subdirectories")
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--format", choices=("json", "toml"), default="json")
    args = parser.parse_args()
    result = configuration(args.python, args.notebook, args.runtime, args.project_root)
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        for event, groups in result["hooks"].items():
            for group in groups:
                print("[[hooks." + event + "]]")
                for handler in group["hooks"]:
                    print("[[hooks." + event + ".hooks]]")
                    for key, value in handler.items():
                        print(key + " = " + json.dumps(value))
                    print()


if __name__ == "__main__":
    main()
