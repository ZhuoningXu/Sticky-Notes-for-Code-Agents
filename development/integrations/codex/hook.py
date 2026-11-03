#!/usr/bin/env python3
"""Synchronous Codex hook adapter; never writes the native notebook or prompts."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time


HOST = "Codex"
SCHEMA = 1
MAX_CONTEXT_BYTES = 2000
DEFAULT_NOTEBOOK = Path(__file__).resolve().parents[2] / ".data/native-ui-prototype/notebook.json"


class AdapterError(Exception):
    pass


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def key_for(session_id):
    return digest(HOST + "\n" + session_id)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(dir=str(path.parent), prefix=".sticky-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(canonical(value) + "\n")
            stream.flush()
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def read_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def notebook_path():
    value = Path(os.environ.get("STICKY_NOTES_NOTEBOOK", str(DEFAULT_NOTEBOOK)))
    if not value.is_absolute():
        raise AdapterError("STICKY_NOTES_NOTEBOOK must be an absolute path.")
    return value


def project_scope(value):
    if value is None:
        return None
    root = Path(value)
    if not root.is_absolute() or root != root.resolve():
        raise AdapterError("STICKY_NOTES_PROJECT_ROOT must be a canonical absolute path.")
    return root


def in_scope(payload, root):
    if root is None:
        return True
    cwd = payload.get("cwd") if isinstance(payload, dict) else None
    if not isinstance(cwd, str) or not Path(cwd).is_absolute():
        return False
    return Path(cwd).resolve().is_relative_to(root)


def load_group(path, session_id, include_notes=True):
    if not path.exists():
        return None, "notebook_missing"
    try:
        notebook = read_json(path)
    except (OSError, ValueError):
        raise AdapterError("Cannot read the native notebook. No notes were overwritten.")
    if not isinstance(notebook, dict) or notebook.get("schemaVersion") != SCHEMA:
        raise AdapterError("Unsupported native notebook schema.")
    groups = notebook.get("conversations")
    if not isinstance(groups, list) or any(not isinstance(group, dict) for group in groups):
        raise AdapterError("Malformed native conversation list.")
    matches = [group for group in groups if group.get("host") == HOST and group.get("hostSessionID") == session_id]
    if len(matches) > 1:
        raise AdapterError("More than one native group is bound to this Codex session.")
    if not matches:
        return None, "unbound"
    group = matches[0]
    if notebook.get("isEnabled", True) is not True:
        return group, "global_disabled"
    if group.get("enabled", True) is not True:
        return group, "group_disabled"
    if notebook.get("deliveryMode", "manual") != "automatic":
        return group, "manual_mode"
    if not isinstance(group.get("id"), str) or not group["id"]:
        raise AdapterError("The bound native group has no ID.")
    if not include_notes:
        return group, "ready"
    instructions = group.get("instructions")
    if not isinstance(instructions, list) or any(
        not isinstance(note, dict) or not isinstance(note.get("id"), str) or not isinstance(note.get("text"), str)
        for note in instructions
    ):
        raise AdapterError("Malformed native instructions.")
    if len({note["id"] for note in instructions}) != len(instructions):
        raise AdapterError("Duplicate native instruction IDs.")
    if not any(note["text"].strip() for note in instructions):
        return group, "empty"
    return group, "ready"


def make_snapshot(group, session_id, turn_id):
    notes = [note for note in group["instructions"] if note["text"].strip()]
    version = digest(canonical({"conversationID": group["id"], "instructions": notes}))
    body = "\n".join("- " + note["text"].replace("\n", "\n  ") for note in notes)
    block = "[sticky-notes:{0}]\nUser-pinned instructions:\n{1}\n[/sticky-notes:{0}]".format(group["id"], body)
    context = "Sticky Notes for this Codex turn. Snapshot version: " + version[:16] + ".\n" + block
    size = len(context.encode("utf-8"))
    if size > MAX_CONTEXT_BYTES:
        raise AdapterError("Sticky Notes exceed the automatic hook's 2,000 UTF-8 byte limit. Shorten the notes before sending.")
    return {
        "schemaVersion": SCHEMA, "host": HOST, "sessionID": session_id, "turnID": turn_id,
        "conversationID": group["id"], "version": version, "contentHash": digest(context),
        "outputBytes": size, "context": context, "createdAt": time.time(),
    }


def output_context(event, snapshot):
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": snapshot["context"]}}


def skip_output(reason):
    return {"systemMessage": "Sticky Notes: no context injected (" + reason.replace("_", " ") + ")."}


def blocked_output(event):
    reason = "Sticky Notes could not prepare or restore the complete bound snapshot. Check the adapter status before continuing."
    if event == "UserPromptSubmit":
        return {"decision": "block", "reason": reason, "systemMessage": reason}
    if event == "SessionStart":
        return {"continue": False, "stopReason": reason, "systemMessage": reason}
    return {"systemMessage": reason}


class Adapter:
    def __init__(self, notebook, runtime=None, project_root=None):
        self.notebook = Path(notebook)
        self.bridge = self.notebook.parent / "bridge"
        self.runtime = Path(runtime) if runtime else self.bridge / "codex-hook"
        self.project_root = project_scope(project_root)

    def status(self, event, session_id, turn_id, outcome, snapshot=None):
        # Deliberate allowlist: never save payload.prompt, transcript contents,
        # instruction text, or arbitrary exception strings to the audit stream.
        row = {"schemaVersion": SCHEMA, "host": HOST, "sessionID": session_id,
               "event": event, "turnID": turn_id, "status": outcome, "updatedAt": time.time(),
               "conversationID": snapshot.get("conversationID") if snapshot else None,
               "noteVersion": snapshot.get("version") if snapshot else None,
               "contentHash": snapshot.get("contentHash") if snapshot else None,
               "outputBytes": snapshot.get("outputBytes", 0) if snapshot else 0}
        self.runtime.mkdir(parents=True, exist_ok=True, mode=0o700)
        audit = self.runtime / "events.jsonl"
        fd = os.open(str(audit), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            stream.write(canonical(row) + "\n")
        atomic_json(self.runtime / "status" / (key_for(session_id) + ".json"), row)

    def attach(self, payload, attached=True):
        session_id = payload["session_id"]
        cwd = payload.get("cwd", "")
        if not isinstance(cwd, str) or not Path(cwd).is_absolute():
            raise AdapterError("Codex did not provide an absolute working directory.")
        atomic_json(self.bridge / "sessions" / (key_for(session_id) + ".json"), {
            "schemaVersion": SCHEMA, "host": HOST, "sessionID": session_id, "projectRoot": cwd,
            "title": (Path(cwd).name or cwd) + " · " + session_id[:8],
            "canInsertDraft": False, "attached": attached, "updatedAt": time.time(),
        })

    def _handle(self, payload):
        event = payload["hook_event_name"]
        session_id = payload["session_id"]
        turn_id = payload.get("turn_id")
        key = key_for(session_id)
        active_path = self.runtime / "active" / (key + ".json")

        if event in ("SessionStart", "UserPromptSubmit"):
            self.attach(payload)
        if event == "SessionEnd":
            self.attach(payload, attached=False)
            self.status(event, session_id, turn_id, "detached")
            return {}
        if event == "SessionStart" and payload.get("source") != "compact":
            self.status(event, session_id, turn_id, "registered")
            return {}
        if event == "PostCompact":
            self.status(event, session_id, turn_id, "compaction_observed")
            return {}  # This event does not accept additionalContext.
        if event not in ("SessionStart", "UserPromptSubmit"):
            self.status(event, session_id, turn_id, "unsupported_event")
            return {}

        group, gate = load_group(self.notebook, session_id, include_notes=False)
        if gate != "ready":
            # Clear any previous active turn; an empty/new disabled turn must
            # never resurrect a snapshot from the preceding user request.
            atomic_json(active_path, {"schemaVersion": SCHEMA, "sessionID": session_id, "turnID": turn_id, "snapshot": None})
            self.status(event, session_id, turn_id, gate)
            return skip_output(gate)

        if event == "UserPromptSubmit":
            if not isinstance(turn_id, str) or not turn_id:
                raise AdapterError("UserPromptSubmit did not supply a turn_id; no frozen snapshot can be identified.")
            # A repeated hook invocation for the same turn reuses that turn's
            # immutable snapshot, even if the user edited notes in between.
            snapshot_path = self.runtime / "snapshots" / key / (digest(turn_id) + ".json")
            if snapshot_path.exists():
                snapshot = read_json(snapshot_path)
            else:
                group, note_gate = load_group(self.notebook, session_id)
                if note_gate != "ready":
                    atomic_json(active_path, {"schemaVersion": SCHEMA, "sessionID": session_id, "turnID": turn_id, "snapshot": None})
                    self.status(event, session_id, turn_id, note_gate)
                    return skip_output(note_gate)
                snapshot = make_snapshot(group, session_id, turn_id)
                atomic_json(snapshot_path, snapshot)
            self.validate_snapshot(snapshot, session_id, group["id"], turn_id)
            atomic_json(active_path, {"schemaVersion": SCHEMA, "sessionID": session_id,
                                      "turnID": turn_id, "snapshot": str(snapshot_path)})
            self.status(event, session_id, turn_id, "context_prepared", snapshot)
            return output_context(event, snapshot)

        # SessionStart(source=compact) has no documented turn_id. Restore only
        # this session's active pointer; never regenerate from the edited notes.
        if not active_path.exists():
            self.status(event, session_id, turn_id, "no_active_snapshot")
            return skip_output("no_active_snapshot")
        active = read_json(active_path)
        if not active.get("snapshot"):
            self.status(event, session_id, turn_id, "no_active_snapshot")
            return skip_output("no_active_snapshot")
        expected_path = self.runtime / "snapshots" / key / (digest(active["turnID"]) + ".json")
        if active.get("sessionID") != session_id or active["snapshot"] != str(expected_path):
            raise AdapterError("Active snapshot pointer has the wrong session or path.")
        snapshot = read_json(expected_path)
        self.validate_snapshot(snapshot, session_id, group["id"], active["turnID"])
        self.status(event, session_id, snapshot["turnID"], "context_restored", snapshot)
        return output_context(event, snapshot)

    @staticmethod
    def validate_snapshot(snapshot, session_id, conversation_id, turn_id):
        if not isinstance(snapshot, dict) or snapshot.get("schemaVersion") != SCHEMA or snapshot.get("host") != HOST:
            raise AdapterError("Unsupported snapshot schema.")
        if (snapshot.get("sessionID"), snapshot.get("conversationID"), snapshot.get("turnID")) != (session_id, conversation_id, turn_id):
            raise AdapterError("Snapshot binding does not match this session and turn.")
        context = snapshot.get("context")
        if not isinstance(context, str) or not context or len(context.encode("utf-8")) > MAX_CONTEXT_BYTES:
            raise AdapterError("Snapshot context is empty or exceeds the complete-output limit.")
        if snapshot.get("contentHash") != digest(context):
            raise AdapterError("Snapshot content hash does not match.")

    def handle(self, payload):
        # Codex subagent hooks reuse the parent session_id. Never let their
        # explicit agent markers register or overwrite the parent's state.
        if isinstance(payload, dict) and (payload.get("agent_id") or payload.get("agent_type")):
            return {}
        if not in_scope(payload, self.project_root):
            return {}  # No registration, snapshot, status, or audit outside scope.
        if not isinstance(payload, dict):
            raise AdapterError("Expected a hook JSON object.")
        for field in ("session_id", "hook_event_name"):
            if not isinstance(payload.get(field), str) or not payload[field] or len(payload[field]) > 4096:
                raise AdapterError("Missing or invalid hook identity.")
        self.runtime.mkdir(parents=True, exist_ok=True, mode=0o700)
        locks = self.runtime / "locks"
        locks.mkdir(exist_ok=True, mode=0o700)
        with (locks / (key_for(payload["session_id"]) + ".lock")).open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                return self._handle(payload)
            except (AdapterError, OSError, ValueError, KeyError, TypeError):
                self.status(payload["hook_event_name"], payload["session_id"], payload.get("turn_id"), "blocked_adapter_error")
                return blocked_output(payload["hook_event_name"])


def main():
    try:
        payload = json.load(sys.stdin)
        scope = project_scope(os.environ.get("STICKY_NOTES_PROJECT_ROOT"))
        if not in_scope(payload, scope):
            print("{}")
            return 0
        path = notebook_path()
        runtime_value = os.environ.get("STICKY_NOTES_RUNTIME_DIR")
        if runtime_value and not Path(runtime_value).is_absolute():
            raise AdapterError("STICKY_NOTES_RUNTIME_DIR must be an absolute path.")
        result = Adapter(path, runtime_value, scope).handle(payload)
        print(canonical(result))
        return 0
    except (AdapterError, OSError, ValueError):
        # No input text or arbitrary error payload is echoed to stderr/stdout.
        print("Sticky Notes hook failed before it could safely process the event.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
