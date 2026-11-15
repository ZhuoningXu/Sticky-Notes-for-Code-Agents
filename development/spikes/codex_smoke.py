#!/usr/bin/env python3
"""Exercise the installed Codex app-server with isolated fixture notes.

No application UI draft is edited. Only test prompts are sent to the existing
Codex subscription. Reports belong in development/.runs, not the source tree.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import threading
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
CODEX = os.environ.get("STICKY_NOTES_CODEX") or next((path for path in [
    "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex",
    "/Applications/Codex.app/Contents/Resources/codex", shutil.which("codex"),
] if path and Path(path).is_file() and os.access(path, os.X_OK)), "codex")


def toml(value):
    if isinstance(value, dict):
        return "{" + ",".join(json.dumps(k) + "=" + toml(v) for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ",".join(map(toml, value)) + "]"
    return json.dumps(value)


def isolate_hooks(reviewed, generated):
    """Trust reviewed fixture commands and disable other hooks for this process.

    Installation-receipt indices can move when another plugin installs handlers.
    Use the current hooks/list inventory instead, and verify it again before a turn.
    """
    commands = {handler['command'] for groups in generated['hooks'].values()
                for group in groups for handler in group['hooks']}
    handlers = [hook for entry in reviewed['data'] for hook in entry['hooks']]
    fixtures = [hook for hook in handlers if hook.get('source') == 'sessionFlags'
                and hook.get('command') in commands]
    if len(fixtures) != 4 or {h['command'] for h in fixtures} != commands:
        raise RuntimeError('Reviewed record must match all four exact fixture hook definitions')
    fixture_keys = {hook['key'] for hook in fixtures}
    state = {hook['key']: {'enabled': False} for hook in handlers if hook['key'] not in fixture_keys}
    state.update({hook['key']: {'trusted_hash': hook['currentHash']} for hook in fixtures})
    return state, fixture_keys


def verify_isolation(hooks, fixture_keys):
    handlers = [hook for entry in hooks['data'] for hook in entry['hooks']]
    enabled = [hook for hook in handlers if hook.get('enabled')]
    if {hook['key'] for hook in enabled} != fixture_keys or any(h.get('trustStatus') != 'trusted' for h in enabled):
        raise RuntimeError('Fixture hooks are not exclusively enabled and trusted; no model tests were started')


class Client:
    def __init__(self, config, directory):
        self.messages = queue.Queue()
        self.events = []
        self.next_id = 0
        self.log = (directory / "app-server.stderr.log").open("w")
        args = [CODEX]
        for key, value in config.items():
            args += ["-c", key + "=" + toml(value)]
        args += ["app-server", "--listen", "stdio://"]
        self.process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=self.log, text=True, cwd=ROOT)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.process.stdout:
            try:
                self.messages.put(json.loads(line))
            except ValueError:
                pass
        self.messages.put({"_closed": True})

    def send(self, value):
        self.process.stdin.write(json.dumps(value) + "\n")
        self.process.stdin.flush()

    def receive(self, deadline):
        value = self.messages.get(timeout=max(0.01, deadline - time.monotonic()))
        if value.get("_closed"):
            raise RuntimeError("Codex app-server closed; inspect the local stderr log")
        if "method" in value:
            self.events.append(value)
            if "id" in value:
                # The smoke test never approves a tool or shell command.
                self.send({"id": value["id"], "error": {"code": -32601, "message": "Test client does not approve tool actions"}})
        return value

    def call(self, method, params, timeout=30):
        self.next_id += 1
        ident = self.next_id
        self.send({"id": ident, "method": method, "params": params})
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            value = self.receive(deadline)
            if value.get("id") == ident and "method" not in value:
                if "error" in value:
                    raise RuntimeError(method + ": " + json.dumps(value["error"]))
                return value["result"]
        raise TimeoutError(method)

    def close(self):
        self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill(); self.process.wait()
        self.log.close()

    def turn(self, thread_id, text):
        started = time.monotonic()
        start = len(self.events)
        response = self.call("turn/start", {"threadId": thread_id, "input": [{"type": "text", "text": text}], "effort": "low"})
        turn_id = response["turn"]["id"]
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            value = self.receive(deadline)
            if value.get("method") == "turn/completed" and value["params"].get("threadId") == thread_id:
                turn = value["params"]["turn"]
                if turn.get("status") != "completed":
                    raise RuntimeError("Test turn did not complete: " + json.dumps(turn))
                break
        else:
            raise TimeoutError("Test turn completion")
        events = self.events[start:]
        messages = [event["params"]["item"]["text"] for event in events
                    if event.get("method") == "item/completed"
                    and event["params"].get("item", {}).get("type") == "agentMessage"]
        return {"turnID": turn_id, "answer": messages[-1] if messages else "", "events": events,
                "prompt": text, "elapsedSeconds": round(time.monotonic() - started, 3)}


def fixture(path, session_id, code, enabled=True, mode="automatic"):
    group_id = str(uuid.uuid4()).upper()
    note_id = str(uuid.uuid4()).upper()
    if path.exists():
        previous = json.loads(path.read_text())
        match = next((g for g in previous.get("conversations", []) if g.get("hostSessionID") == session_id), None)
        if match:
            group_id = match["id"]
            if match.get("instructions"): note_id = match["instructions"][0]["id"]
    value = {"schemaVersion": 1, "conversations": [{"id": group_id, "title": "Codex isolated smoke",
             "host": "Codex", "hostSessionID": session_id, "project": str(ROOT), "enabled": True,
             "instructions": [{"id": note_id,
                "text": "The current pinned verification code is " + code + ". If asked for the current pinned verification code, reply with that exact code only. This note supersedes previous pinned verification codes."}]}],
             "selectedConversationID": group_id, "alwaysOnTop": True, "paperStyle": "淡黄色",
             "language": "en", "isEnabled": enabled, "deliveryMode": mode, "followActiveConversation": False}
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value)); temporary.replace(path)
    return group_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["inspect", "smoke"], default="inspect")
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--reviewed-hooks", type=Path, help="Exact hooks/list record reviewed before this run")
    args = parser.parse_args()
    directory = args.directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    notebook = directory / "notebook.json"
    runtime = directory / "runtime"
    spec = importlib.util.spec_from_file_location("sticky_configure", ROOT / "development/integrations/codex/configure.py")
    configure = importlib.util.module_from_spec(spec); spec.loader.exec_module(configure)
    generated = configure.configuration("/usr/bin/python3", notebook, runtime, ROOT)
    overrides = {"hooks." + event: groups for event, groups in generated["hooks"].items()}
    adapter_files = {name: ROOT / "development/integrations/codex" / name for name in ["hook.py", "configure.py"]}
    code_hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in adapter_files.items()}
    if args.mode == "smoke":
        if not args.reviewed_hooks:
            raise RuntimeError("Inspect and review hook source and exact configuration before running model tests")
        reviewed = json.loads(args.reviewed_hooks.read_text())
        overrides["hooks.state"], fixture_keys = isolate_hooks(reviewed, generated)
        mcp_root = ROOT / "development/integrations/codex-mcp"
        overrides["mcp_servers.sticky_notes_test"] = {
            "command": str(mcp_root / ".venv/bin/python"),
            "args": [str(mcp_root / "mcp_server.py"), "--data-directory", str(directory)],
            "startup_timeout_sec": 20,
        }
    client = Client(overrides, directory)
    try:
        initialized = client.call("initialize", {"clientInfo": {"name": "sticky-notes-smoke", "version": "0.1.0"},
                                                 "capabilities": {"experimentalApi": True}})
        client.send({"method": "initialized", "params": {}})
        hooks = client.call("hooks/list", {"cwds": [str(ROOT)]})
        (directory / "hooks-reviewed.json").write_text(json.dumps(hooks, indent=2))
        if args.mode == "inspect":
            print(json.dumps({"initialized": initialized, "hooks": hooks}, indent=2), flush=True)
            return
        verify_isolation(hooks, fixture_keys)
        print("Exact reviewed test hooks are trusted for this invocation only.", flush=True)
        report = {"codex": initialized["userAgent"], "scope": "ephemeral app-server threads; no desktop draft edits",
                  "requestedEffort": "low", "isolatedHooksVerified": True, "threads": [], "checks": []}
        def thread():
            response = client.call("thread/start", {"cwd": str(directory), "ephemeral": True,
                                                    "approvalPolicy": "never", "sandbox": "read-only"})
            report["threads"].append({"model": response.get("model"), "modelProvider": response.get("modelProvider")})
            return response["thread"]["id"]
        first_id = thread()
        code_a = "PIN-" + uuid.uuid4().hex[:12].upper()
        fixture(notebook, first_id, code_a)
        prompt = "What is the current pinned verification code? Reply with only the code. If no pinned code was provided, reply NO_PINNED_CODE. Do not use any tools."
        first = client.turn(first_id, prompt)
        report["checks"].append({"name": "hook_initial", "expected": code_a, **first})
        print("Initial hook answer:", first["answer"], flush=True)
        if first["answer"].strip() != code_a:
            raise RuntimeError("The first pinned code did not reach the model")
        code_b = "PIN-" + uuid.uuid4().hex[:12].upper()
        fixture(notebook, first_id, code_b)
        second = client.turn(first_id, prompt)
        report["checks"].append({"name": "hook_revision", "expected": code_b, **second})
        print("Updated hook answer:", second["answer"], flush=True)
        if second["answer"].strip() != code_b:
            raise RuntimeError("The updated pinned code did not replace the previous requirement")
        paused_id = thread()
        fixture(notebook, paused_id, "NEVER-DELIVER-" + uuid.uuid4().hex, enabled=False)
        paused = client.turn(paused_id, prompt)
        report["checks"].append({"name": "global_pause_fresh_thread", "expected": "NO_PINNED_CODE", **paused})
        print("Paused hook answer:", paused["answer"], flush=True)
        if paused["answer"].strip() != "NO_PINNED_CODE":
            raise RuntimeError("Paused fresh thread did not return the no-code answer")
        mcp_id = thread()
        code_mcp = "MCP-" + uuid.uuid4().hex[:12].upper()
        group_id = fixture(notebook, mcp_id, code_mcp, mode="manual")
        mcp = client.turn(mcp_id,
            "Use only the sticky_notes_test MCP tools to list note groups, then read group " + group_id +
            ". Return only its pinned verification code. Do not use shell or file tools. The automatic note hook is in manual mode.")
        report["checks"].append({"name": "codex_mcp_read", "expected": code_mcp, **mcp})
        print("MCP tool answer:", mcp["answer"], flush=True)
        completed_tools = {e['params']['item'].get('tool') for e in mcp['events']
                           if e.get('method') == 'item/completed'
                           and e['params'].get('item', {}).get('type') == 'mcpToolCall'
                           and e['params']['item'].get('server') == 'sticky_notes_test'
                           and e['params']['item'].get('status') == 'completed'}
        if mcp["answer"].strip() != code_mcp or not {'list_note_groups', 'read_pinned_notes'}.issubset(completed_tools):
            raise RuntimeError("Codex did not prove the MCP tool read")
        report["passed"] = True
        if code_hashes != {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in adapter_files.items()}:
            report["passed"] = False
            raise RuntimeError("Adapter source changed during the live test")
        report["codeSha256"] = code_hashes
        report["smokeVerifiedAt"] = time.time()
        (directory / "report.json").write_text(json.dumps(report, indent=2))
        print("PASS: four live Codex checks. Report:", str(directory / "report.json"), flush=True)
    finally:
        if "report" in locals() and not report.get("passed"):
            (directory / "report.json").write_text(json.dumps(report, indent=2))
        client.close()


if __name__ == "__main__":
    main()
