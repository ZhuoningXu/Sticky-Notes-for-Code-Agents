import json
from pathlib import Path
import sys
import tempfile
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notebook_reader import NotebookError, NotebookReader


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.reader = NotebookReader(self.directory)
        self.a, self.b = str(uuid4()), str(uuid4())
        self.data = {"schemaVersion": 1, "isEnabled": True, "selectedConversationID": self.b,
                     "conversations": [self.group(self.a, "ONLY A"), self.group(self.b, "ONLY B")]}
        self.write()

    def group(self, group_id, text):
        return {"id": group_id, "title": text, "host": "Codex", "project": "/project",
                "enabled": True, "instructions": [{"id": str(uuid4()), "text": text}]}

    def write(self):
        self.reader.path.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")

    def test_explicit_group_isolation_and_metadata_only_listing(self):
        before = self.reader.path.read_bytes()
        listing = self.reader.list_note_groups()
        self.assertNotIn("instructions", listing["groups"][0])
        self.assertEqual(self.reader.read_pinned_notes(self.a)["instructions"][0]["text"], "ONLY A")
        self.assertEqual(self.reader.read_pinned_notes(self.b)["instructions"][0]["text"], "ONLY B")
        self.assertEqual(self.reader.path.read_bytes(), before)

    def test_global_pause_hides_instruction_text(self):
        self.data["isEnabled"] = False
        self.write()
        result = self.reader.read_pinned_notes(self.a)
        self.assertFalse(result["effective_enabled"])
        self.assertEqual(result["instructions"], [])
        self.assertEqual(result["instruction_count"], 1)

    def test_recovery_history_is_never_exposed(self):
        self.data["conversations"][0]["history"] = [{"id": str(uuid4()), "savedAt": 1000,
            "reason": "Delete instruction", "instructions": [{"id": str(uuid4()), "text": "DELETED PRIVATE NOTE"}]}]
        self.write()
        listing = self.reader.list_note_groups()
        notes = self.reader.read_pinned_notes(self.a)
        self.assertNotIn("history", notes)
        self.assertNotIn("DELETED PRIVATE NOTE", json.dumps([listing, notes]))
        self.assertEqual(notes["instructions"][0]["text"], "ONLY A")

    def test_group_pause_does_not_disable_other_group(self):
        self.data["conversations"][0]["enabled"] = False
        self.write()
        self.assertEqual(self.reader.read_pinned_notes(self.a)["instructions"], [])
        self.assertTrue(self.reader.read_pinned_notes(self.b)["effective_enabled"])

    def test_old_notebook_defaults_and_exact_unicode_text(self):
        self.data.pop("isEnabled")
        self.data["conversations"][0].pop("enabled")
        text = "  不新增依赖\n第二行  "
        self.data["conversations"][0]["instructions"][0]["text"] = text
        self.write()
        result = self.reader.read_pinned_notes(self.a.upper())
        self.assertTrue(result["effective_enabled"])
        self.assertEqual(result["instructions"][0]["text"], text)

    def test_invalid_or_unknown_id_does_not_fall_back_to_selected_group(self):
        for value in ("", "current", "../notebook.json", str(uuid4())):
            with self.subTest(value=value), self.assertRaises(NotebookError):
                self.reader.read_pinned_notes(value)

    def test_corruption_and_duplicate_ids_are_rejected_without_writing(self):
        for raw in (b"{broken", b'{"schemaVersion":1,"schemaVersion":1}', b"[]"):
            with self.subTest(raw=raw):
                self.reader.path.write_bytes(raw)
                with self.assertRaises(NotebookError):
                    self.reader.list_note_groups()
                self.assertEqual(self.reader.path.read_bytes(), raw)
        self.data["conversations"][1]["id"] = self.a
        self.write()
        with self.assertRaises(NotebookError):
            self.reader.list_note_groups()


if __name__ == "__main__":
    unittest.main()
