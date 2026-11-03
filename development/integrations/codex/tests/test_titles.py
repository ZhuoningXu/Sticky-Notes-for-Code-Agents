import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import time
import unittest
import uuid

SPEC = importlib.util.spec_from_file_location("read_titles", Path(__file__).parents[1] / "read_titles.py")
titles = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(titles)


class TitleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.bridge = self.root / "bridge"
        (self.bridge / "sessions").mkdir(parents=True)
        self.session = str(uuid.uuid4())

    def register(self, **overrides):
        value = {"schemaVersion": 1, "host": "Codex", "sessionID": self.session,
                 "projectRoot": str(self.root), "attached": True, "updatedAt": time.time() - 86400}
        value.update(overrides)
        key = hashlib.sha256(("Codex\n" + self.session).encode()).hexdigest()
        (self.bridge / "sessions" / (key + ".json")).write_text(json.dumps(value))

    def test_idle_registration_is_not_confused_with_live_draft_connection(self):
        self.register()
        self.assertEqual(titles.registrations(self.bridge, self.root), {self.session: str(self.root)})

    def test_cross_project_and_detached_registration_are_rejected(self):
        for override in [{"projectRoot": str(self.root) + "-sibling"}, {"attached": False},
                         {"host": "Claude Code"}, {"updatedAt": time.time() + 600}]:
            self.register(**override)
            self.assertEqual(titles.registrations(self.bridge, self.root), {})

    def test_filename_identity_must_match(self):
        self.register()
        path = next((self.bridge / "sessions").iterdir())
        path.rename(path.with_name("wrong.json"))
        self.assertEqual(titles.registrations(self.bridge, self.root), {})

    def test_ended_session_can_have_a_title_without_becoming_active(self):
        self.register(attached=False)
        self.assertEqual(titles.registrations(self.bridge, self.root), {})
        self.assertEqual(titles.registrations(self.bridge, self.root, include_ended=True),
                         {self.session: str(self.root)})

    def client(self, **override):
        thread = {"id": self.session, "cwd": str(self.root), "name": "查看项目要求 (2)"}
        thread.update(override)
        class Fake:
            def call(inner, method, params, deadline):
                self.assertEqual(method, "thread/read")
                self.assertEqual(params, {"threadId": self.session, "includeTurns": False})
                return {"thread": thread}
        return Fake()

    def test_only_exact_host_title_is_returned_without_history(self):
        result = titles.read_titles(self.client(), {self.session: str(self.root)}, self.root, time.monotonic() + 2)
        self.assertEqual(result, [{"sessionID": self.session, "projectRoot": str(self.root), "title": "查看项目要求 (2)"}])

    def test_wrong_identity_wrong_project_and_missing_title_are_not_guessed(self):
        for override in [{"id": str(uuid.uuid4())}, {"cwd": "/elsewhere"}, {"name": None},
                         {"name": ""}, {"name": "x" * 5000}]:
            self.assertEqual(titles.read_titles(self.client(**override), {self.session: str(self.root)},
                                               self.root, time.monotonic() + 2), [])


if __name__ == "__main__":
    unittest.main()
