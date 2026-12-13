import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import uuid
from contextlib import redirect_stdout


HERE = Path(__file__).parents[1]
def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    loaded = importlib.util.module_from_spec(spec); spec.loader.exec_module(loaded)
    return loaded

install, configure, doctor, connect = [module(n) for n in ("install", "configure", "doctor", "connect_current")]


class SetupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.project = self.root / "external repo's folder"; self.project.mkdir()
        self.data = self.root / "notes"; self.data.mkdir()
        self.home = self.root / "isolated-home"; self.home.mkdir()
        self.notebook = self.data / "notebook.json"
        self.notebook.write_text(json.dumps({"schemaVersion": 1, "conversations": []}))
        self.generated = configure.configuration("/usr/bin/python3", self.notebook, None, self.project)
        self.receipt = {"schemaVersion": 1, "smokePassed": True, "projectRoot": str(self.project),
                        "notebook": str(self.notebook), "hookScript": str(HERE / "hook.py")}
        self.marker = self.data / "bridge/codex-hook/installation.json"
        self.marker.parent.mkdir(parents=True)
        self.marker.write_text(json.dumps(self.receipt))
        (self.home / "hooks.json").write_text(json.dumps(self.generated))

    def test_doctor_is_read_only_and_matches_external_scope(self):
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        result = doctor.inspect(self.project, self.notebook, self.home)
        self.assertTrue(result['ok'])
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_doctor_rejects_wrong_notebook_scope_and_hook_path(self):
        for change in ({'projectRoot': str(self.root)}, {'notebook': '/wrong/notebook.json'}, {'hookScript': '/wrong/hook.py'}):
            self.marker.write_text(json.dumps({**self.receipt, **change}))
            self.assertFalse(doctor.inspect(self.project, self.notebook, self.home)['ok'])

    def test_doctor_reports_missing_and_duplicate_hooks(self):
        for value in ({'hooks': {}}, {'hooks': {k: v + v for k, v in self.generated['hooks'].items()}}):
            (self.home / 'hooks.json').write_text(json.dumps(value))
            self.assertFalse(doctor.inspect(self.project, self.notebook, self.home)['ok'])

    def test_smoke_report_requires_four_matching_answers(self):
        report = self.root / "smoke.json"
        data = {"passed": True, "smokeVerifiedAt": 1, "checks": [
            {"name": name, "answer": name, "expected": name} for name in install.REQUIRED_CHECKS]}
        report.write_text(json.dumps(data))
        self.assertEqual(install.verify_smoke(report)["checks"], sorted(install.REQUIRED_CHECKS))
        data["checks"][0]["answer"] = "wrong"
        report.write_text(json.dumps(data))
        with self.assertRaisesRegex(RuntimeError, "does not verify"):
            install.verify_smoke(report)

    def test_concurrent_edit_survives_install(self):
        path = self.home / "hooks.json"
        reviewed = path.read_bytes()
        path.write_bytes(b"{}")
        with self.assertRaisesRegex(RuntimeError, "changed after review"):
            install.replace_unchanged(path, reviewed, b"replacement")
        self.assertEqual(path.read_bytes(), b"{}")

    def test_explicit_replacement_preserves_unrelated_hooks(self):
        old = configure.configuration('/usr/bin/python3', self.notebook, None, self.root)
        unrelated = {'matcher': 'safe', 'hooks': [{'type': 'command', 'command': 'other-plugin'}]}
        old['hooks']['UserPromptSubmit'].append(unrelated)
        source = json.dumps(old).encode()
        with self.assertRaises(RuntimeError): install.merge_hooks(source, self.generated)
        merged, added = install.merge_hooks(source, self.generated, True)
        self.assertEqual(len(added), 4)
        self.assertIn(unrelated, merged['hooks']['UserPromptSubmit'])
        for event, groups in self.generated['hooks'].items(): self.assertIn(groups[0], merged['hooks'][event])
        self.assertEqual(source, json.dumps(old).encode())

    def test_replacement_refuses_mixed_group(self):
        old = copy.deepcopy(self.generated)
        old['hooks']['SessionStart'][0]['hooks'].append({'command': 'other-plugin'})
        with self.assertRaises(RuntimeError): install.merge_hooks(json.dumps(old).encode(), self.generated, True)

    def test_idempotent_merge_does_not_duplicate_handlers(self):
        merged, added = install.merge_hooks(json.dumps(self.generated).encode(), self.generated)
        self.assertEqual(merged, self.generated); self.assertEqual(added, [])

    def test_external_dry_run_never_writes_target_repo_or_home(self):
        args = SimpleNamespace(project_root=self.project, notebook=self.notebook, smoke_report=None, apply=False, replace_existing=False)
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        output = io.StringIO()
        with patch.dict(os.environ, {'CODEX_HOME': str(self.home)}), redirect_stdout(output): install.run(args)
        plan = json.loads(output.getvalue())
        self.assertEqual(plan['projectRoot'], str(self.project))
        self.assertTrue(plan['backupDirectory'].startswith(str(install.SOURCE_ROOT / 'development/.runs')))
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_connection_uses_invoking_chat_and_custom_notebook(self):
        session = str(uuid.uuid4()); child = self.project / 'src'; child.mkdir()
        before = self.notebook.read_bytes()
        self.assertEqual(connect.register(self.data, session, child), session)
        record = json.loads(next((self.data / 'bridge/sessions').glob('*.json')).read_text())
        self.assertEqual(record['sessionID'], session); self.assertEqual(record['projectRoot'], str(child))
        self.assertFalse(record['canInsertDraft']); self.assertEqual(before, self.notebook.read_bytes())

    def test_connection_rejects_missing_session_and_sibling_repository(self):
        with self.assertRaises(RuntimeError): connect.register(self.data, None, self.project)
        with self.assertRaises(RuntimeError): connect.register(self.data, str(uuid.uuid4()), self.root)
        self.assertFalse((self.data / 'bridge/sessions').exists())

    def test_connection_rejects_receipt_from_another_notebook(self):
        self.receipt['notebook'] = str(self.root / 'other.json'); self.marker.write_text(json.dumps(self.receipt))
        with self.assertRaises(RuntimeError): connect.register(self.data, str(uuid.uuid4()), self.project)


if __name__ == '__main__': unittest.main()
