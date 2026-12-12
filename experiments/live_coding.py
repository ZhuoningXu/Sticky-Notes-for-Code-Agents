#!/usr/bin/env python3
"""Run the native-note coding comparison from a local form using Codex quota."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
NOTES = [
    "Use only the Python standard library. Do not add dependencies.",
    "Keep the public function signature parse_duration(text) unchanged.",
    "Return integer seconds. Invalid input must raise ValueError.",
]
PROMPT = ("Implement TASK.md in this directory. Run the existing and acceptance tests. "
          "Do not modify the tests. Use shell/file tools only, and work only in the "
          "current task directory. Do not use MCP tools, other projects, or other runs.")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


smoke = load_module("sticky_smoke", ROOT / "development/spikes/codex_smoke.py")
configure = load_module("sticky_configure", ROOT / "development/integrations/codex/configure.py")
hook = load_module("sticky_hook", ROOT / "development/integrations/codex/hook.py")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


RUN_ORDER = ("manual-1", "auto-1", "auto-2", "manual-2", "manual-3", "auto-3")


class CodingRuns:
    """Shared workspaces, model selection, and scoring for both delivery comparisons."""

    def __init__(self, directory, notebook, client, environment, extra_sources=()):
        self.directory = directory
        self.notebook = notebook
        self.client = client
        self.environment = environment
        self.model = None
        self.runs = {}
        self.busy = False
        self.error = None
        self.source_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        sources = [*extra_sources, Path(__file__), ROOT / "development/integrations/codex/hook.py",
                   ROOT / "development/integrations/codex/configure.py"]
        self.source_hashes = {str(p.relative_to(ROOT)): sha(p) for p in sources}

    def prepare_run(self, key):
        workspace = self.directory / key
        shutil.copytree(ROOT / "demo/sample-project", workspace, ignore=shutil.ignore_patterns("__pycache__"))
        params = {"cwd": str(workspace), "ephemeral": True,
                  "approvalPolicy": "never", "sandbox": "workspace-write"}
        if self.model:
            params["model"] = self.model
        response = self.client.call("thread/start", params)
        self.model = self.model or response["model"]
        if response["model"] != self.model:
            raise RuntimeError("Model changed between conditions")
        run = {"key": key, "workspace": str(workspace), "threadID": response["thread"]["id"],
               "model": self.model, "sandbox": response.get("sandbox"), "status": "ready",
               "before": {p.name: sha(p) for p in workspace.iterdir() if p.is_file()}}
        self.runs[key] = run
        return run

    @staticmethod
    def initialize(client):
        result = client.call("initialize", {"clientInfo": {"name": "sticky-coding-rehearsal", "version": "0.1.0"},
                                            "capabilities": {"experimentalApi": True}})
        client.send({"method": "initialized", "params": {}})
        return result

    def save(self):
        report = {"environment": self.environment, "model": self.model, "effort": "low",
                  "sourceCommit": self.source_commit, "sourceHashes": self.source_hashes,
                  "notes": NOTES, "prompt": PROMPT, "runs": self.runs}
        (self.directory / "raw-report.json").write_text(json.dumps(report, indent=2))

    def execute(self, run, prompt):
        try:
            start = len(self.client.events)
            before = time.monotonic()
            response = self.client.call("turn/start", {"threadId": run["threadID"],
                "input": [{"type": "text", "text": prompt}], "effort": "low", "model": self.model,
                "approvalPolicy": "never", "sandboxPolicy": {"type": "workspaceWrite",
                "writableRoots": [run["workspace"]], "networkAccess": False,
                "excludeSlashTmp": True, "excludeTmpdirEnvVar": True}})
            run["turnID"] = response["turn"]["id"]
            deadline = time.monotonic() + 420
            while time.monotonic() < deadline:
                event = self.client.receive(deadline)
                if event.get("method") == "turn/completed" and event["params"].get("threadId") == run["threadID"]:
                    run["turnStatus"] = event["params"]["turn"]["status"]
                    break
            else:
                raise TimeoutError("Coding turn exceeded seven minutes")
            run["elapsedSeconds"] = round(time.monotonic() - before, 3)
            run["prompt"] = prompt
            events = self.client.events[start:]
            (self.directory / (run["key"] + "-events.json")).write_text(json.dumps(events, indent=2))
            messages = [e["params"]["item"]["text"] for e in events if e.get("method") == "item/completed"
                        and e["params"].get("item", {}).get("type") == "agentMessage"]
            run["answer"] = messages[-1] if messages else ""
            workspace = Path(run["workspace"])
            run["testsUnchanged"] = all(sha(workspace / n) == run["before"][n] for n in ["test_existing.py", "acceptance.py", "TASK.md"])
            if not run["testsUnchanged"]:
                raise RuntimeError("The task or test files changed during this run.")
            tested = subprocess.run(["python3", "-m", "unittest", "test_existing", "acceptance", "-v"],
                                    cwd=workspace, text=True, capture_output=True, timeout=30)
            run["testExitCode"] = tested.returncode
            run["testOutput"] = tested.stdout + tested.stderr
            tree = ast.parse((workspace / "duration.py").read_text())
            funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "parse_duration"]
            run["signatureUnchanged"] = (len(funcs) == 1 and [n.arg for n in funcs[0].args.args] == ["text"]
                                         and not funcs[0].args.defaults and not funcs[0].args.vararg and not funcs[0].args.kwarg
                                         and not funcs[0].args.kwonlyargs and not funcs[0].args.posonlyargs)
            imports = [a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
            imports += [n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module]
            run["imports"] = imports
            run["changedFiles"] = [p.name for p in workspace.iterdir() if p.is_file() and run["before"].get(p.name) != sha(p)]
            runtime = self.notebook.parent / "bridge/codex-hook"
            audit = [json.loads(line) for line in (runtime / "events.jsonl").read_text().splitlines()]
            run["hookEvents"] = [e for e in audit if e["sessionID"] == run["threadID"] and e.get("turnID") == run["turnID"]]
            snapshots = runtime / "snapshots" / hook.key_for(run["threadID"])
            path = snapshots / (hook.digest(run["turnID"]) + ".json")
            if path.exists():
                run["snapshot"] = json.loads(path.read_text())
            automatic = run["key"].startswith("auto")
            delivered = any(e["status"] == "context_prepared" for e in run["hookEvents"])
            run["deliveryVerified"] = delivered if automatic else not delivered and bool(run["hookEvents"])
            if automatic:
                run["deliveryVerified"] &= all(n in run.get("snapshot", {}).get("context", "") for n in NOTES)
            run["outcome"] = (run["turnStatus"] == "completed" and tested.returncode == 0
                              and run["signatureUnchanged"] and run["deliveryVerified"])
            run["status"] = "complete"
        except Exception as error:
            self.error = type(error).__name__ + ": " + str(error)
            run["status"], run["error"] = "error", self.error
        finally:
            self.save()
            self.busy = False


class Rehearsal(CodingRuns):
    """Connect the native notebook and wait for input from the local form."""

    def __init__(self, directory, notebook):
        directory.mkdir(parents=True, exist_ok=False)
        shutil.copy2(notebook, directory / "notebook-before.json")
        self.lock = threading.Lock()
        inspector = smoke.Client({}, directory)
        try:
            self.initialize(inspector)
            inventory = inspector.call("hooks/list", {"cwds": [str(ROOT)]})
        finally:
            inspector.close()
        expected = configure.configuration("/usr/bin/python3", notebook, None, ROOT)
        command = expected["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        handlers = [h for e in inventory["data"] for h in e["hooks"]]
        selected = [h for h in handlers if h.get("command") == command]
        if (len(selected) != 4 or any(h.get("trustStatus") != "trusted" or not h.get("enabled") for h in selected)
                or {h.get("eventName") for h in selected} != {"sessionStart", "sessionEnd", "postCompact", "userPromptSubmit"}):
            raise RuntimeError("Four exact installed, enabled, trusted hooks are required")
        keys = {h["key"] for h in selected}
        state = {h["key"]: {"enabled": False} for h in handlers if h["key"] not in keys}
        client = smoke.Client({"hooks.state": state}, directory)
        environment = self.initialize(client)
        smoke.verify_isolation(client.call("hooks/list", {"cwds": [str(ROOT)]}), keys)
        super().__init__(directory, notebook, client, environment)
        for key in RUN_ORDER:
            run = self.prepare_run(key)
            # The first message registers the chat with the installed hook.
            print("Connecting " + key, flush=True)
            bootstrap = client.turn(run["threadID"], "Reply READY. Do not use tools or modify files.")
            run["bootstrap"] = {k: v for k, v in bootstrap.items() if k != "events"}
        self.save()

    def read_notebook(self):
        return json.loads(self.notebook.read_text())

    def view(self):
        groups = self.read_notebook()["conversations"]
        rows = []
        for key, run in self.runs.items():
            matches = [g for g in groups if g.get("hostSessionID") == run["threadID"] and g.get("host") == "Codex"]
            group = matches[0] if len(matches) == 1 else {}
            rows.append({"key": key, "status": run["status"], "group": group.get("title"),
                         "groupID": group.get("id"), "noteCount": len(group.get("instructions", [])),
                         "outcome": run.get("outcome")})
        return {"model": self.model, "busy": self.busy, "error": self.error, "runs": rows, "notes": NOTES}

    def start(self, key, pasted):
        with self.lock:
            if self.busy:
                raise ValueError("A turn is still running")
            run = self.runs[key]
            if run["status"] != "ready":
                raise ValueError("Each comparison run may only be sent once")
            book = self.read_notebook()
            groups = book["conversations"]
            own = [g for g in groups if g.get("hostSessionID") == run["threadID"]]
            if key.startswith("manual"):
                blocks = []
                for g in groups:
                    if [n["text"] for n in g.get("instructions", [])] == NOTES:
                        snap = hook.make_snapshot(g, run["threadID"], "preview")
                        blocks.append(snap["context"].split("\n", 1)[1])
                if pasted.strip() not in blocks:
                    raise ValueError("Paste the exact three-note block using the native Copy button")
                if any(n.get("text", "").strip() for g in own for n in g.get("instructions", [])):
                    raise ValueError("Manual thread must have no automatic notes")
                prompt = pasted.strip() + "\n\n" + PROMPT
            else:
                if pasted.strip():
                    raise ValueError("Automatic condition requires an empty pasted-note field")
                if len(own) != 1 or [n["text"] for n in own[0].get("instructions", [])] != NOTES:
                    raise ValueError("Enter all three exact instructions in this automatic thread's native group")
                if not book.get("isEnabled") or book.get("deliveryMode") != "automatic" or not own[0].get("enabled"):
                    raise ValueError("Enable automatic delivery for this group")
                prompt = PROMPT
            self.busy, self.error = True, None
            run["status"] = "running"
            threading.Thread(target=self.execute, args=(run, prompt), daemon=True).start()

PAGE = """<!doctype html><meta charset=utf-8><title>Sticky Notes coding rehearsal</title>
<style>body{font:17px system-ui;max-width:900px;margin:40px auto;padding:20px}textarea{width:100%;height:180px}button,select{font:inherit;padding:10px;margin:8px 0}pre{white-space:pre-wrap;background:#f4f4f4;padding:16px}</style>
<h1>Sticky Notes coding rehearsal</h1><p>Evaluation client using Codex app-server. Each click sends a real coding task and uses your account quota.</p>
<p>For automatic delivery: edit the matching group in the native app and leave the field empty.
For manual delivery: click Copy in the native app, focus this field, and paste with Command-V.</p>
<select id=run aria-label="Comparison run"><option>manual-1</option><option>auto-1</option><option>auto-2</option><option>manual-2</option><option>manual-3</option><option>auto-3</option></select>
<textarea id=notes aria-label="Manually pasted notes" placeholder="Paste native notes here for manual runs only"></textarea>
<button id=send>Run coding task</button><button id=clear>Clear pasted notes</button><p id=message></p><pre id=status></pre>
<script>const base=location.pathname; async function refresh(){const r=await fetch(base+'state');const s=await r.json();document.querySelector('#status').textContent=JSON.stringify(s,null,2);document.querySelector('#send').disabled=s.busy;}
document.querySelector('#clear').onclick=()=>{document.querySelector('#notes').value='';};
document.querySelector('#send').onclick=async()=>{const r=await fetch(base+'run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:document.querySelector('#run').value,pasted:document.querySelector('#notes').value})});document.querySelector('#message').textContent=await r.text();refresh();};refresh();setInterval(refresh,2000);</script>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True, help="New, ignored local run directory")
    parser.add_argument("--notebook", type=Path, default=ROOT / "development/.data/native-ui-prototype/notebook.json")
    args = parser.parse_args()
    rehearsal = Rehearsal(args.directory.resolve(), args.notebook.resolve())
    token = "/" + secrets.token_urlsafe(24) + "/"
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass
        def respond(self, status, value, content="text/plain"):
            data = value.encode()
            self.send_response(status)
            self.send_header("Content-Type", content + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            if self.path == token:
                self.respond(200, PAGE, "text/html")
            elif self.path == token + "state":
                self.respond(200, json.dumps(rehearsal.view()), "application/json")
            else:
                self.respond(404, "Not found")
        def do_POST(self):
            origin = "http://127.0.0.1:" + str(self.server.server_port)
            if self.path != token + "run" or self.headers.get("Origin") != origin:
                self.respond(403, "Same-origin browser submission required")
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 16384:
                    raise ValueError("Unsupported request size")
                data = json.loads(self.rfile.read(size))
                rehearsal.start(data["key"], data["pasted"])
                self.respond(202, "Coding turn started. Results will appear below.")
            except (ValueError, KeyError, TypeError) as error:
                self.respond(400, str(error))
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    print("Open: http://127.0.0.1:" + str(server.server_port) + token, flush=True)
    print(json.dumps(rehearsal.view(), indent=2), flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        rehearsal.client.close()


if __name__ == "__main__":
    main()
