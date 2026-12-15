"""Check the public fields of the smoke report."""
import importlib.util
import json
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location('export_smoke', Path(__file__).parents[1] / 'export_live_smoke.py')
exporter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(exporter)


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.raw = {'passed': True, 'isolatedHooksVerified': True, 'checks': [],
                    'threads': [{'model': 'fixture-model'}], 'requestedEffort': 'low',
                    'codex': 'Codex Desktop/0.0-test (fixture)', 'smokeVerifiedAt': 0,
                    'privatePath': '/fixture/PRIVATE_SENTINEL', 'account': 'PRIVATE_SENTINEL'}
        for name in exporter.NAMES:
            mcp = name == 'codex_mcp_read'
            expected = 'NO_PINNED_CODE' if name == 'global_pause_fresh_thread' else ('MCP-' if mcp else 'PIN-') + 'A' * 12
            events = [{'method': 'ignored', 'params': {'secret': 'PRIVATE_SENTINEL'}}]
            if mcp:
                events += [{'method': 'item/completed', 'params': {'item': {
                    'type': 'mcpToolCall', 'server': 'sticky_notes_test', 'tool': tool, 'status': 'completed',
                    'arguments': {'private': 'PRIVATE_SENTINEL'}}}} for tool in ['list_note_groups', 'read_pinned_notes']]
            self.raw['checks'].append({'name': name, 'expected': expected, 'answer': expected,
                                       'prompt': exporter.MCP_PROMPT if mcp else exporter.PROMPT,
                                       'elapsedSeconds': 1.986, 'events': events, 'turnID': 'PRIVATE_SENTINEL'})

    def test_only_allowlisted_fields_exported(self):
        result = exporter.export(self.raw)
        self.assertEqual(len(result['checks']), 4)
        self.assertEqual(result['checks'][0]['elapsedSeconds'], 2.0)
        self.assertEqual(self.raw['checks'][0]['elapsedSeconds'], 1.986)
        self.assertNotIn('PRIVATE_SENTINEL', json.dumps(result))
        self.assertNotIn('"events":', json.dumps(result))

    def test_failed_or_nonisolated_run_cannot_be_published_as_pass(self):
        for key in ['passed', 'isolatedHooksVerified']:
            self.raw[key] = False
            with self.assertRaises(ValueError): exporter.export(self.raw)
            self.raw[key] = True

    def test_arbitrary_answer_and_prompt_are_refused(self):
        check = self.raw['checks'][0]
        check['answer'] = 'PRIVATE_SENTINEL'
        with self.assertRaises(ValueError): exporter.export(self.raw)
        check['answer'] = check['expected']; check['prompt'] = 'PRIVATE_SENTINEL'
        with self.assertRaises(ValueError): exporter.export(self.raw)

    def test_unrelated_mcp_execution_refused(self):
        self.raw['checks'][-1]['events'][-1]['params']['item']['server'] = 'private_notes'
        with self.assertRaises(ValueError): exporter.export(self.raw)

    def test_missing_model_or_missing_check_refused(self):
        self.raw['threads'] = []
        with self.assertRaises(ValueError): exporter.export(self.raw)
        self.raw['threads'] = [{'model': 'fixture-model'}]; self.raw['checks'].pop()
        with self.assertRaises(ValueError): exporter.export(self.raw)


if __name__ == '__main__': unittest.main()
