import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location("sticky_codex_hook", Path(__file__).parents[1] / "hook.py")
hook = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(hook)


class HookTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.path = self.root / "notebook.json"
        self.adapter = hook.Adapter(self.path)
        self.group = {"id": "A9552535-9E93-4AFC-8007-5F12B8FB4D24", "host": "Codex", "hostSessionID": "session-1",
                      "project": str(self.root), "title": "Fixture", "enabled": True,
                      "instructions": [{"id": "note-1", "text": "Preserve the public API."}]}
        self.book = {"schemaVersion": 1, "isEnabled": True, "deliveryMode": "automatic",
                     "conversations": [self.group], "selectedConversationID": "unrelated-local-group"}
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.book), encoding="utf-8")

    def event(self, name="UserPromptSubmit", **extra):
        return {"hook_event_name": name, "session_id": "session-1", "cwd": str(self.root),
                "turn_id": "turn-1", "prompt": "PRIVATE PROMPT DO NOT SAVE", **extra}

    def context(self, result):
        return result.get("hookSpecificOutput", {}).get("additionalContext", "")

    def test_submit_prepares_context_and_never_writes_notebook(self):
        original = self.path.read_bytes()
        result = self.adapter.handle(self.event())
        self.assertIn("Preserve the public API.", self.context(result))
        self.assertEqual(result["hookSpecificOutput"]["hookEventName"], "UserPromptSubmit")
        self.assertEqual(self.path.read_bytes(), original)
        audit = (self.adapter.runtime / "events.jsonl").read_text()
        self.assertNotIn("PRIVATE PROMPT", audit)
        self.assertNotIn("Preserve the public API", audit)

    def test_exact_host_and_session_binding_ignores_ui_selection(self):
        self.group["hostSessionID"] = "another-session"
        self.book["selectedConversationID"] = self.group["id"]
        self.save()
        self.assertFalse(self.context(self.adapter.handle(self.event())))
        self.group["hostSessionID"] = "session-1"
        self.group["host"] = "Claude Code"
        self.save()
        self.assertFalse(self.context(self.adapter.handle(self.event())))

    def test_global_group_and_manual_switches_prevent_injection(self):
        for location, key, value in [(self.book, "isEnabled", False), (self.group, "enabled", False),
                                     (self.book, "deliveryMode", "manual")]:
            old = location[key]
            location[key] = value
            self.save()
            with self.subTest(key=key):
                result = self.adapter.handle(self.event())
                self.assertFalse(self.context(result))
                self.assertIn("no context injected", result["systemMessage"])
            location[key] = old

    def test_compaction_restores_exact_snapshot_after_edits_and_deletion(self):
        original = self.context(self.adapter.handle(self.event()))
        self.group["instructions"][0]["text"] = "New pending instruction."
        self.save()
        compact = self.event("SessionStart", source="compact")
        compact.pop("turn_id")  # SessionStart does not promise turn_id.
        self.assertEqual(self.context(self.adapter.handle(compact)), original)
        self.group["instructions"] = []
        self.save()
        self.assertEqual(self.context(self.adapter.handle(compact)), original)

    def test_next_user_turn_activates_updated_notes(self):
        first = self.context(self.adapter.handle(self.event()))
        self.group["instructions"][0]["text"] = "New instruction."
        self.save()
        # Duplicate invocation of one turn remains immutable.
        self.assertEqual(self.context(self.adapter.handle(self.event())), first)
        second = self.context(self.adapter.handle(self.event(turn_id="turn-2")))
        self.assertIn("New instruction.", second)
        self.assertNotIn("Preserve the public API", second)

    def test_empty_new_turn_does_not_restore_previous_turn(self):
        self.adapter.handle(self.event())
        self.group["instructions"] = []
        self.save()
        self.assertFalse(self.context(self.adapter.handle(self.event(turn_id="turn-2"))))
        self.group["instructions"] = [{"id": "note-2", "text": "Pending note."}]
        self.save()
        self.assertFalse(self.context(self.adapter.handle(self.event("SessionStart", source="compact"))))

    def test_start_registers_false_draft_capability_and_end_detaches(self):
        self.assertEqual(self.adapter.handle(self.event("SessionStart", source="startup")), {})
        path = self.adapter.bridge / "sessions" / (hook.key_for("session-1") + ".json")
        record = json.loads(path.read_text())
        self.assertTrue(record["attached"])
        self.assertFalse(record["canInsertDraft"])
        self.assertEqual(record["host"], "Codex")
        self.adapter.handle(self.event("SessionEnd"))
        self.assertFalse(json.loads(path.read_text())["attached"])

    def test_postcompact_audits_without_unsupported_context(self):
        self.adapter.handle(self.event())
        self.assertEqual(self.adapter.handle(self.event("PostCompact", trigger="auto")), {})

    def test_compact_without_snapshot_never_generates_one_from_current_notes(self):
        result = self.adapter.handle(self.event("SessionStart", source="compact"))
        self.assertFalse(self.context(result))
        self.assertIn("no active snapshot", result["systemMessage"])

    def test_duplicate_binding_and_oversize_block_prompt(self):
        self.book["conversations"].append(dict(self.group))
        self.save()
        self.assertEqual(self.adapter.handle(self.event())["decision"], "block")
        self.book["conversations"].pop()
        self.group["instructions"][0]["text"] = "界" * 2000
        self.save()
        self.assertEqual(self.adapter.handle(self.event())["decision"], "block")

    def test_truncated_snapshot_blocks_restore_instead_of_loading_latest(self):
        self.adapter.handle(self.event())
        path = next((self.adapter.runtime / "snapshots" / hook.key_for("session-1")).glob("*.json"))
        value = json.loads(path.read_text())
        value["context"] = value["context"][:-1]
        path.write_text(json.dumps(value))
        result = self.adapter.handle(self.event("SessionStart", source="compact"))
        self.assertFalse(result["continue"])
        self.assertFalse(self.context(result))

    def test_cli_uses_explicit_fixture_environment_and_json_stdout(self):
        env = dict(os.environ, STICKY_NOTES_NOTEBOOK=str(self.path), STICKY_NOTES_RUNTIME_DIR=str(self.root / "isolated-runtime"))
        process = subprocess.run([sys.executable, str(Path(hook.__file__))], input=json.dumps(self.event()),
                                 text=True, capture_output=True, env=env, check=True)
        self.assertTrue(self.context(json.loads(process.stdout)))
        self.assertEqual(process.stderr, "")
        self.assertTrue((self.root / "isolated-runtime/events.jsonl").exists())

    def test_missing_turn_identity_blocks_bound_prompt(self):
        payload = self.event()
        del payload["turn_id"]
        self.assertEqual(self.adapter.handle(payload)["decision"], "block")

    def test_project_scope_does_not_register_or_audit_outside_root(self):
        scope = self.root / "allowed-project"
        scoped = hook.Adapter(self.path, self.root / "scoped-runtime", scope)
        self.assertEqual(scoped.handle(self.event(cwd=str(self.root / "allowed-project-other"))), {})
        self.assertFalse(scoped.runtime.exists())
        self.assertFalse(scoped.bridge.exists())
        # Root and nested working directories are both eligible.
        self.assertTrue(self.context(scoped.handle(self.event(cwd=str(scope / "src")))))

    def test_cli_scope_noop_precedes_notebook_or_runtime_access(self):
        env = dict(os.environ, STICKY_NOTES_PROJECT_ROOT=str(self.root / "allowed"),
                   STICKY_NOTES_NOTEBOOK="invalid-relative-path", STICKY_NOTES_RUNTIME_DIR="invalid-relative-runtime")
        process = subprocess.run([sys.executable, str(Path(hook.__file__))], input=json.dumps(self.event()),
                                 text=True, capture_output=True, env=env, check=True)
        self.assertEqual(json.loads(process.stdout), {})
        self.assertEqual(process.stderr, "")
        self.assertFalse(self.adapter.runtime.exists())

    def test_subagent_markers_leave_parent_snapshot_and_bridge_untouched(self):
        self.adapter.handle(self.event())
        before = {str(path): path.read_bytes() for path in self.adapter.bridge.rglob("*") if path.is_file()}
        for marker in ({"agent_id": "child-agent-1"}, {"agent_type": "explorer"}):
            with self.subTest(marker=marker):
                self.assertEqual(self.adapter.handle(self.event(turn_id="child-turn", **marker)), {})
                after = {str(path): path.read_bytes() for path in self.adapter.bridge.rglob("*") if path.is_file()}
                self.assertEqual(after, before)
                unused = hook.Adapter(self.path, self.root / "unused-child-runtime")
                self.assertEqual(unused.handle(self.event(**marker)), {})
                self.assertFalse(unused.runtime.exists())


if __name__ == "__main__":
    unittest.main()
