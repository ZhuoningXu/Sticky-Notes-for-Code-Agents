#!/usr/bin/env python3
"""Read names for registered chats through Codex's public app-server protocol.

No model turns, transcript reads, notebook writes, or desktop UI access.
The native app invokes this helper in the background, at most once a minute.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import queue
import signal
import shutil
import subprocess
import threading
import time
import uuid


def registrations(bridge, project, include_ended=False):
    result = {}
    for path in sorted((bridge / "sessions").glob("*.json")):
        try:
            if path.stat().st_size > 128 * 1024:
                continue
            value = json.loads(path.read_text())
            session = value["sessionID"]
            uuid.UUID(session)
            key = hashlib.sha256(("Codex\n" + session).encode()).hexdigest()
            cwd = Path(value["projectRoot"])
            updated = value["updatedAt"]
            if (value.get("schemaVersion") != 1 or value.get("host") != "Codex"
                    or (value.get("attached") is not True and not (include_ended and value.get("attached") is False))
                    or path.stem != key
                    or not cwd.is_absolute() or not cwd.resolve().is_relative_to(project)
                    or not isinstance(updated, (int, float)) or not math.isfinite(updated)
                    or not 0 < updated <= time.time() + 5):
                continue
            result[session] = str(cwd.resolve())
        except (ValueError, TypeError, KeyError, OSError, AttributeError):
            continue
    return result


class Client:
    def __init__(self, executable, project):
        self.messages = queue.Queue()
        self.next_id = 0
        self.process = subprocess.Popen(
            [str(executable), "app-server", "--listen", "stdio://"], cwd=project,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, encoding="utf-8")
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        try:
            for line in self.process.stdout:
                try:
                    self.messages.put(json.loads(line))
                except ValueError:
                    continue
        finally:
            self.messages.put(None)

    def send(self, value):
        self.process.stdin.write(json.dumps(value) + "\n")
        self.process.stdin.flush()

    def call(self, method, params, deadline):
        # This client cannot request any mutation or start a turn.
        if method not in {"initialize", "thread/read"}:
            raise ValueError("Unsupported metadata method")
        self.next_id += 1
        ident = self.next_id
        self.send({"id": ident, "method": method, "params": params})
        while True:
            if time.monotonic() >= deadline:
                raise TimeoutError("Metadata timeout")
            value = self.messages.get(timeout=max(0.01, deadline - time.monotonic()))
            if value is None:
                raise RuntimeError("Metadata server closed")
            if "method" in value:
                if "id" in value:
                    self.send({"id": value["id"], "error": {"code": -32601,
                              "message": "Metadata client does not perform actions"}})
                continue
            if value.get("id") == ident:
                if "error" in value:
                    raise ValueError("Metadata request failed")
                return value["result"]
            if time.monotonic() >= deadline:
                raise TimeoutError("Metadata timeout")

    def close(self):
        self.process.terminate()
        try:
            self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        for stream in (self.process.stdin, self.process.stdout):
            stream.close()


def read_titles(client, registered, project, deadline):
    result = []
    for session, cwd in registered.items():
        if time.monotonic() >= deadline:
            break
        try:
            thread = client.call("thread/read", {"threadId": session, "includeTurns": False}, deadline)["thread"]
            title = thread.get("name")
            actual_cwd = Path(thread["cwd"])
            if (thread.get("id") != session or not actual_cwd.is_absolute()
                    or str(actual_cwd.resolve()) != cwd
                    or not actual_cwd.resolve().is_relative_to(project)
                    or not isinstance(title, str) or not title.strip() or len(title.encode()) > 4096):
                continue
            # Preserve the exact host title, including Unicode. Never derive a name from message contents.
            result.append({"sessionID": session, "projectRoot": cwd, "title": title})
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--bridge-directory", type=Path, required=True)
    parser.add_argument("--codex", type=Path)
    parser.add_argument("--session-id", action="append")
    args = parser.parse_args()
    project = args.project_root.resolve()
    registered = registrations(args.bridge_directory, project, include_ended=True)
    if args.session_id is not None:
        requested = set(args.session_id)
        registered = {k: v for k, v in registered.items() if k in requested}
    if not registered:
        print(json.dumps({"schemaVersion": 1, "titles": [], "status": "no_registered_chats"}))
        return
    configured = args.codex or os.environ.get("STICKY_NOTES_CODEX")
    candidates = [Path(configured)] if configured else [
        Path("/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"),
        Path("/Applications/Codex.app/Contents/Resources/codex"),
        Path(shutil.which("codex") or "/opt/homebrew/bin/codex"), Path("/usr/local/bin/codex")]
    executable = next((p for p in candidates if p and p.is_file() and os.access(p, os.X_OK)), None)
    if not executable:
        raise RuntimeError("Codex executable not found")
    client = Client(executable, project)
    try:
        deadline = time.monotonic() + 20
        client.call("initialize", {"clientInfo": {"name": "sticky-notes-titles", "version": "0.1.0"}}, deadline)
        client.send({"method": "initialized", "params": {}})
        titles = read_titles(client, registered, project, deadline)
        print(json.dumps({"schemaVersion": 1, "titles": titles, "status": "ok"}, ensure_ascii=False))
    finally:
        client.close()


def stop(*_):
    raise SystemExit(0)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop)
    try:
        main()
    except (OSError, ValueError, RuntimeError, TimeoutError, queue.Empty):
        print(json.dumps({"schemaVersion": 1, "titles": [], "status": "unavailable"}))
        raise SystemExit(1)
