#!/usr/bin/env python3
"""Review, append, and trust only this project's four exact Codex hooks."""

import argparse
import copy
from datetime import datetime, timezone
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shlex
import stat
import sys
import tempfile
import uuid


HERE = Path(__file__).resolve().parent
SOURCE_ROOT = HERE.parents[2]
EVENT_NAMES = {"SessionStart": "sessionStart", "UserPromptSubmit": "userPromptSubmit",
               "PostCompact": "postCompact", "SessionEnd": "sessionEnd"}
REQUIRED_CHECKS = {"hook_initial", "hook_revision", "global_pause_fresh_thread", "codex_mcp_read"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_optional(path):
    if path.is_symlink():
        raise RuntimeError("Refusing to replace a symlink: " + str(path))
    return path.read_bytes() if path.exists() else None


def file_sha(data):
    return None if data is None else sha(data)


def write_private(path, data):
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def replace_unchanged(path, original, replacement):
    """Atomic replacement with a final source-hash check, under installer lock."""
    fd, temporary = tempfile.mkstemp(prefix=".sticky-hooks-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(replacement)
            stream.flush()
            os.fsync(stream.fileno())
        if file_sha(read_optional(path)) != file_sha(original):
            raise RuntimeError("hooks.json changed after review; nothing was replaced. Run dry-run again.")
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def own_command(command):
    if not isinstance(command, str):
        return False
    path = str(HERE / "hook.py")
    try:
        return path in shlex.split(command)
    except ValueError:
        return path in command


def merge_hooks(original, generated, replace_existing=False):
    existing = json.loads(original) if original is not None else {}
    if not isinstance(existing, dict) or not isinstance(existing.get("hooks", {}), dict):
        raise RuntimeError("Existing hooks.json is not a supported object; it was not changed.")
    merged = copy.deepcopy(existing)
    events = merged.setdefault("hooks", {})
    if replace_existing:
        # Replace only complete groups owned by this checkout. Never discard a
        # mixed group or another plugin's handlers during a repository change.
        for event, groups in events.items():
            if not isinstance(groups, list):
                raise RuntimeError("Existing hook event is not a list: " + event)
            retained = []
            for group in groups:
                if not isinstance(group, dict) or not isinstance(group.get("hooks", []), list):
                    raise RuntimeError("Malformed matcher group; nothing was changed.")
                handlers = group.get("hooks", [])
                own = [h for h in handlers if isinstance(h, dict) and own_command(h.get("command"))]
                if own and (len(own) != len(handlers) or set(group) != {"hooks"}):
                    raise RuntimeError("Sticky Notes shares a matcher group; review it manually before replacement.")
                if not own: retained.append(group)
            events[event] = retained
    found = {}
    for event, groups in events.items():
        if not isinstance(groups, list):
            raise RuntimeError("Existing hook event is not a list: " + event)
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get("hooks", []), list):
                raise RuntimeError("Malformed existing matcher group: " + event)
            for handler in group.get("hooks", []):
                if not isinstance(handler, dict):
                    raise RuntimeError("Malformed existing handler: " + event)
                if not own_command(handler.get("command")):
                    continue
                expected = generated["hooks"].get(event)
                if expected is None or group != expected[0]:
                    raise RuntimeError("An existing Sticky Notes hook differs from the reviewed definition for " + event + ". Review it manually; the installer will not update it silently.")
                found[event] = found.get(event, 0) + 1
                if found[event] != 1:
                    raise RuntimeError("Duplicate Sticky Notes handlers already exist for " + event)
    added = []
    for event, groups in generated["hooks"].items():
        if not found.get(event):
            events.setdefault(event, []).extend(copy.deepcopy(groups))
            added.append(event)
    return merged, added


def verify_smoke(path):
    if path is None:
        return None
    path = path.resolve()
    data = path.read_bytes()
    report = json.loads(data)
    if report.get("passed") is not True:
        raise RuntimeError("Smoke report does not record passed=true.")
    checks = report.get("checks", [])
    names = [check.get("name") for check in checks if isinstance(check, dict)]
    for name in REQUIRED_CHECKS:
        matches = [check for check in checks if check.get("name") == name]
        if len(matches) != 1 or not isinstance(matches[0].get("expected"), str) or matches[0].get("answer", "").strip() != matches[0]["expected"]:
            raise RuntimeError("Smoke report does not verify " + name)
    hashes = report.get("codeSha256", {})
    for filename in ("hook.py", "configure.py"):
        if hashes.get(filename) != sha((HERE / filename).read_bytes()):
            raise RuntimeError("Smoke code hash is missing or changed: " + filename)
    verified_at = report.get("smokeVerifiedAt")
    if not isinstance(verified_at, (int, float)) or verified_at <= 0:
        raise RuntimeError("Smoke report needs its recorded verification time.")
    return {"path": str(path), "reportSha256": sha(data), "codeSha256": hashes,
            "smokeVerifiedAt": verified_at, "checks": sorted(REQUIRED_CHECKS)}


def matching_handlers(response, generated, hooks_path):
    expected = {EVENT_NAMES[event]: groups[0]["hooks"][0] for event, groups in generated["hooks"].items()}
    matches = {}
    for entry in response.get("data", []):
        if entry.get("errors"):
            raise RuntimeError("hooks/list reported errors; review them before trusting hooks.")
        for handler in entry.get("hooks", []):
            if not own_command(handler.get("command")):
                continue
            event = handler.get("eventName")
            target = expected.get(event)
            if target is None or handler.get("source") != "user" or Path(handler.get("sourcePath", "")) != hooks_path:
                raise RuntimeError("Unexpected source or event for a Sticky Notes handler; no trust was written.")
            if handler.get("isManaged") is not False or handler.get("handlerType") != "command":
                raise RuntimeError("Refusing to trust a managed or non-command handler.")
            if handler.get("command") != target["command"] or handler.get("timeoutSec") != target["timeout"] or handler.get("async", False):
                raise RuntimeError("Live hook definition differs from the reviewed exact command.")
            if handler.get("matcher") is not None or handler.get("statusMessage") is not None or handler.get("enabled") is not True:
                raise RuntimeError("Live handler has unexpected matching, status, or disabled settings.")
            if handler.get("additionalContextLimit") != target.get("additionalContextLimit"):
                raise RuntimeError("Live context limit differs from the reviewed handler.")
            if not isinstance(handler.get("key"), str) or not isinstance(handler.get("currentHash"), str) or not handler["currentHash"]:
                raise RuntimeError("Codex did not supply an exact hook key/currentHash.")
            if event in matches:
                raise RuntimeError("Duplicate live Sticky Notes event; no trust was written.")
            matches[event] = handler
    if set(matches) != set(expected):
        raise RuntimeError("hooks/list did not return exactly the four installed Sticky Notes handlers.")
    return list(matches.values())


def user_layer(response, config_path):
    layers = [layer for layer in response.get("layers") or []
              if layer.get("name", {}).get("type") == "user"
              and layer["name"].get("file") == str(config_path)
              and not layer["name"].get("profile")]
    if len(layers) != 1 or not layers[0].get("version"):
        raise RuntimeError("Cannot identify the exact user config version for a compare-and-write.")
    return layers[0]


def trust_exact(root, backup_dir, generated, hooks_path, config_path, hooks_sha):
    smoke = load_module("sticky_install_client", SOURCE_ROOT / "development/spikes/codex_smoke.py")
    client = smoke.Client({}, backup_dir)
    try:
        client.call("initialize", {"clientInfo": {"name": "sticky-notes-installer", "version": "0.1.0"},
                                    "capabilities": {"experimentalApi": True}})
        client.send({"method": "initialized", "params": {}})
        listed = client.call("hooks/list", {"cwds": [str(root)]})
        handlers = matching_handlers(listed, generated, hooks_path)
        before = client.call("config/read", {"includeLayers": True, "cwd": str(root)})
        layer = user_layer(before, config_path)
        old_state = layer.get("config", {}).get("hooks", {}).get("state", {})
        edits = [{"keyPath": "hooks.state." + json.dumps(handler["key"]) + ".trusted_hash",
                  "value": handler["currentHash"], "mergeStrategy": "upsert"} for handler in handlers]
        review = {"handlers": handlers, "edits": edits, "expectedVersion": layer["version"]}
        write_private(backup_dir / "exact-trust-plan.json", json_bytes(review))
        if file_sha(read_optional(hooks_path)) != hooks_sha:
            raise RuntimeError("hooks.json changed before trust; no trust was written.")
        # Only these four leaf values are written through Codex's normal API.
        response = client.call("config/batchWrite", {"edits": edits, "filePath": str(config_path),
                               "expectedVersion": layer["version"], "reloadUserConfig": True})
        if response.get("status") != "ok":
            raise RuntimeError("Codex reported overridden trust settings; installation is not verified.")
        after = client.call("config/read", {"includeLayers": True, "cwd": str(root)})
        new_state = user_layer(after, config_path).get("config", {}).get("hooks", {}).get("state", {})
        our_keys = {handler["key"] for handler in handlers}
        for key, value in old_state.items():
            if key not in our_keys and new_state.get(key) != value:
                raise RuntimeError("An unrelated hook trust entry changed; inspect the config backup.")
        verified = matching_handlers(client.call("hooks/list", {"cwds": [str(root)]}), generated, hooks_path)
        if any(handler.get("trustStatus") != "trusted" for handler in verified):
            raise RuntimeError("Codex did not verify all four exact handlers as trusted.")
        if {h["key"]: h["currentHash"] for h in handlers} != {h["key"]: h["currentHash"] for h in verified}:
            raise RuntimeError("Hook hashes changed during verification.")
        if file_sha(read_optional(hooks_path)) != hooks_sha:
            raise RuntimeError("hooks.json changed during verification; no installation receipt will be written.")
        return [{"eventName": h["eventName"], "key": h["key"], "currentHash": h["currentHash"], "trustStatus": h["trustStatus"]} for h in verified]
    finally:
        client.close()


def run(args):
    root = args.project_root.resolve()
    if not root.is_dir():
        raise RuntimeError("Project root must be an existing directory.")
    notebook = (args.notebook or SOURCE_ROOT / "development/.data/native-ui-prototype/notebook.json").resolve()
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).resolve()
    hooks_path = codex_home / "hooks.json"
    config_path = codex_home / "config.toml"
    original = read_optional(hooks_path)
    configure = load_module("sticky_install_configuration", HERE / "configure.py")
    generated = configure.configuration("/usr/bin/python3", notebook, None, root)
    merged, added = merge_hooks(original, generated, args.replace_existing)
    replacement = json_bytes(merged) if added else original
    evidence = verify_smoke(args.smoke_report)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    backup_dir = SOURCE_ROOT / "development/.runs/codex-install" / stamp
    plan = {"mode": "apply" if args.apply else "dry-run", "projectRoot": str(root), "notebook": str(notebook),
            "hooksFile": str(hooks_path), "originalSHA256": file_sha(original),
            "resultSHA256": file_sha(replacement), "backupDirectory": str(backup_dir),
            "replaceExisting": args.replace_existing,
            "addedEvents": added, "existingIdenticalEvents": [event for event in generated["hooks"] if event not in added],
            "reviewedHooks": generated, "smokeEvidence": evidence,
            "willWriteInstallationReceipt": evidence is not None,
            "trustProcedure": "hooks/list exact command/source/hash, then config/batchWrite only four trusted_hash leaves"}
    print(json.dumps(plan, indent=2, ensure_ascii=False), flush=True)
    if not args.apply:
        return

    codex_home.mkdir(parents=True, exist_ok=True)
    lock_path = codex_home / ".sticky-notes-install.lock"
    lock_fd = os.open(str(lock_path), os.O_RDWR | os.O_CREAT, 0o600)
    with os.fdopen(lock_fd, "r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if file_sha(read_optional(hooks_path)) != file_sha(original):
            raise RuntimeError("hooks.json changed after plan creation; run dry-run again.")
        backup_dir.mkdir(parents=True, exist_ok=False, mode=0o700)
        write_private(backup_dir / "plan.json", json_bytes(plan))
        if original is not None:
            write_private(backup_dir / "hooks.json.before", original)
        else:
            write_private(backup_dir / "hooks.json.missing", b"The target file did not exist before installation.\n")
        config_before = read_optional(config_path)
        if config_before is not None:
            write_private(backup_dir / "config.toml.before", config_before)
        if added:
            replace_unchanged(hooks_path, original, replacement)
        installed_sha = file_sha(read_optional(hooks_path))
        trusted = trust_exact(root, backup_dir, generated, hooks_path, config_path, installed_sha)
        # Re-validate evidence and code after installation; never stamp a stale
        # or unrelated model test as acceptance of the current code.
        if evidence is not None:
            if verify_smoke(args.smoke_report) != evidence:
                raise RuntimeError("Smoke evidence changed during installation; no receipt was written.")
            receipt = {"schemaVersion": 1, "host": "Codex", "projectRoot": str(root), "notebook": str(notebook),
                       "installedAt": datetime.now(timezone.utc).timestamp(), "hooksFile": str(hooks_path),
                       "hookScript": str(HERE / "hook.py"),
                       "hooksSHA256": installed_sha, "backupDirectory": str(backup_dir),
                       "codeSha256": evidence["codeSha256"], "smokeReport": evidence["path"],
                       "smokeReportSha256": evidence["reportSha256"], "smokeVerifiedAt": evidence["smokeVerifiedAt"],
                       "smokePassed": True, "trustedHooks": trusted}
            marker = notebook.parent / "bridge/codex-hook/installation.json"
            marker.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            previous = read_optional(marker)
            if previous is not None:
                write_private(backup_dir / "installation.json.before", previous)
            replace_unchanged(marker, previous, json_bytes(receipt))
            print("Verified installation receipt: " + str(marker), flush=True)
        else:
            print("Hooks installed and exact hashes trusted; no smoke report supplied, so no installation receipt was written.", flush=True)
        print("Backup: " + str(backup_dir), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--notebook", type=Path)
    parser.add_argument("--smoke-report", type=Path)
    parser.add_argument("--replace-existing", action="store_true",
                        help="Explicitly replace this checkout's old handlers when changing repository/notebook scope")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Print the plan only (default)")
    mode.add_argument("--apply", action="store_true", help="Append hooks and persist trust for their exact reviewed hashes")
    try:
        run(parser.parse_args())
    except (OSError, ValueError, RuntimeError) as error:
        print("Sticky Notes installation stopped: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
