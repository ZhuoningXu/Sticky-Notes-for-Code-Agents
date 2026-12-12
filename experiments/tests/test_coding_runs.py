from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import unittest
from unittest.mock import Mock, patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1]), *sys.path]):
    from live_coding import CodingRuns, RUN_ORDER


class CodingRunTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.client = Mock()
        self.client.call.side_effect = [
            {"model": "fixture", "thread": {"id": key}} for key in RUN_ORDER
        ]
        with patch("live_coding.subprocess.check_output", return_value="test-revision"):
            self.runs = CodingRuns(self.root, self.root / "notebook.json", self.client, {})

    def test_trials_use_separate_copies_and_the_same_model(self):
        trials = [self.runs.prepare_run(key) for key in RUN_ORDER]
        self.assertEqual(len({r["workspace"] for r in trials}), 6)
        self.assertEqual(len({r["threadID"] for r in trials}), 6)
        self.assertTrue(all(r["before"] == trials[0]["before"] for r in trials))
        self.assertNotIn("model", self.client.call.call_args_list[0].args[1])
        for call in self.client.call.call_args_list[1:]:
            self.assertEqual(call.args[1]["model"], "fixture")
        self.runs.save()
        saved = json.loads((self.root / "raw-report.json").read_text())
        self.assertEqual(list(saved["runs"]), list(RUN_ORDER))

    def test_model_change_stops_the_comparison(self):
        self.client.call.side_effect = [
            {"model": "first", "thread": {"id": "one"}},
            {"model": "second", "thread": {"id": "two"}},
        ]
        self.runs.prepare_run("manual-1")
        with self.assertRaisesRegex(RuntimeError, "Model changed"):
            self.runs.prepare_run("auto-1")
        self.assertNotIn("auto-1", self.runs.runs)
