"""Protect evaluation conclusions against false positive scoring."""
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location('evaluation', Path(__file__).parents[1] / 'evaluate.py')
evaluation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evaluation)


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.expected = evaluation.manual_block('A', ['New requirement.', 'Keep the API.'])
        self.prefix = 'Sticky Notes for this Codex turn. Snapshot version: 0123456789abcdef.\n'

    def result(self, body):
        return {'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': self.prefix + body}}

    def score(self, value, **overrides):
        arguments = dict(expected_block=self.expected, expected_status='context_prepared',
                         status='context_prepared', returncode=0, stderr='', unchanged=True)
        arguments.update(overrides)
        return evaluation.judge(value, **arguments)

    def test_exact_body_and_wrapper_required(self):
        self.assertTrue(all(self.score(self.result(self.expected)).values()))
        self.assertFalse(self.score({'hookSpecificOutput': {'additionalContext': self.expected}})['exactContent'])

    def test_stale_partial_and_other_group_payloads_fail(self):
        for body in [evaluation.manual_block('A', ['Old requirement.', 'Keep the API.']),
                     evaluation.manual_block('A', ['New requirement.']),
                     evaluation.manual_block('B', ['New requirement.', 'Keep the API.']),
                     self.expected + '\nDELETED_HISTORY_SENTINEL']:
            with self.subTest(body=body):
                self.assertFalse(self.score(self.result(body))['exactContent'])

    def test_output_requires_matching_event_and_status(self):
        value = self.result(self.expected)
        value['hookSpecificOutput']['hookEventName'] = 'SessionStart'
        self.assertFalse(self.score(value)['expectedOutcome'])
        self.assertFalse(self.score(self.result(self.expected), status='empty')['expectedStatus'])

    def test_execution_errors_and_notebook_mutation_fail(self):
        for overrides in [{'returncode': 2}, {'stderr': 'unexpected warning'}, {'unchanged': False}]:
            self.assertFalse(all(self.score(self.result(self.expected), **overrides).values()))

    def test_expected_block_is_not_silent_skip(self):
        kwargs = dict(expected_block='', expected_status='blocked_adapter_error', status='blocked_adapter_error')
        value = {'decision': 'block', 'reason': 'Shorten notes.'}
        self.assertTrue(all(self.score(value, **kwargs).values()))
        self.assertFalse(all(self.score({}, **kwargs).values()))

    def test_pause_must_not_deliver_content(self):
        kwargs = dict(expected_block='', expected_status='group_disabled', status='group_disabled')
        value = {'systemMessage': 'Sticky Notes: no context injected (group disabled).'}
        self.assertTrue(all(self.score(value, **kwargs).values()))
        value.update(self.result(self.expected))
        self.assertFalse(all(self.score(value, **kwargs).values()))

    def test_ignored_event_requires_empty_output_and_no_status(self):
        kwargs = dict(expected_block='', expected_status=None, status=None, ignored=True)
        self.assertTrue(all(self.score({}, **kwargs).values()))
        self.assertFalse(all(self.score({'systemMessage': 'ignored'}, **kwargs).values()))
        self.assertFalse(all(self.score({}, **{**kwargs, 'status': 'registered'}).values()))

    def test_multiline_unicode_and_empty_notes_are_preserved(self):
        block = evaluation.manual_block('A', [' \t', '中文\n  café 📝'])
        self.assertEqual(block, '[sticky-notes:A]\nUser-pinned instructions:\n- 中文\n    café 📝\n[/sticky-notes:A]')
        self.assertEqual(evaluation.manual_block('A', [' \n']), '')

    def test_empty_rows_do_not_inflate_nonempty_delivery_rate(self):
        methods = {name: {'exactContent': name != 'no_reattachment'}
                   for name in ['no_reattachment', 'ideal_manual_refresh', 'automatic_hook']}
        rows = [{'category': 'comparison', 'expectedBlock': 'text', 'passed': True,
                 'elapsedMs': 10, 'methods': methods},
                {'category': 'comparison', 'expectedBlock': '', 'passed': True, 'elapsedMs': 20,
                 'methods': {name: {'exactContent': True} for name in methods}},
                {'category': 'guard', 'expectedBlock': '', 'passed': False, 'elapsedMs': 30}]
        summary = evaluation.summarize(rows)
        self.assertEqual(summary['comparison']['no_reattachment'],
                         {'exactFreshPayloads': 0, 'eligibleSubmissions': 1, 'rate': 0})
        self.assertEqual(summary['guardCases'], {'passed': 0, 'total': 1})
        self.assertEqual(summary['hookInvocations'], {'passed': 2, 'total': 3})
        self.assertEqual(summary['analyticalCopyPasteOperations']['idealManualRefresh'], 2)


if __name__ == '__main__': unittest.main()
