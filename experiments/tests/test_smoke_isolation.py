"""A live-test helper must never accidentally enable another installed hook."""
import copy
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location('live_smoke', Path(__file__).parents[2] / 'development/spikes/codex_smoke.py')
smoke = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(smoke)


class SmokeIsolationTests(unittest.TestCase):
    def setUp(self):
        self.generated = {'hooks': {str(i): [{'hooks': [{'command': 'fixture-command'}]}] for i in range(4)}}
        self.fixtures = [{'key': 'flags:' + str(i), 'source': 'sessionFlags', 'command': 'fixture-command',
                          'currentHash': 'hash' + str(i), 'enabled': True, 'trustStatus': 'trusted'} for i in range(4)]
        self.other = [{'key': 'user:0', 'source': 'user', 'command': 'another-plugin', 'enabled': True},
                      {'key': 'user:1', 'source': 'user', 'command': 'installed-sticky', 'enabled': True}]
        self.reviewed = {'data': [{'hooks': self.other + self.fixtures}]}

    def test_disables_current_inventory_instead_of_old_receipt_positions(self):
        original = copy.deepcopy(self.reviewed)
        state, keys = smoke.isolate_hooks(self.reviewed, self.generated)
        self.assertEqual(state['user:0'], {'enabled': False})
        self.assertEqual(state['user:1'], {'enabled': False})
        self.assertEqual(len(keys), 4)
        self.assertEqual(self.reviewed, original)

    def test_unreviewed_command_or_missing_fixture_refused(self):
        self.fixtures[0]['command'] = 'changed-command'
        with self.assertRaises(RuntimeError): smoke.isolate_hooks(self.reviewed, self.generated)

    def test_newly_added_or_still_enabled_hook_aborts_before_model(self):
        _, keys = smoke.isolate_hooks(self.reviewed, self.generated)
        with self.assertRaises(RuntimeError): smoke.verify_isolation(self.reviewed, keys)
        for hook in self.other: hook['enabled'] = False
        smoke.verify_isolation(self.reviewed, keys)
        self.reviewed['data'][0]['hooks'].append({'key': 'new-plugin', 'enabled': True, 'trustStatus': 'trusted'})
        with self.assertRaises(RuntimeError): smoke.verify_isolation(self.reviewed, keys)

    def test_untrusted_or_disabled_fixture_aborts_before_model(self):
        _, keys = smoke.isolate_hooks(self.reviewed, self.generated)
        for hook in self.other: hook['enabled'] = False
        self.fixtures[0]['trustStatus'] = 'untrusted'
        with self.assertRaises(RuntimeError): smoke.verify_isolation(self.reviewed, keys)
        self.fixtures[0]['trustStatus'] = 'trusted'; self.fixtures[0]['enabled'] = False
        with self.assertRaises(RuntimeError): smoke.verify_isolation(self.reviewed, keys)


if __name__ == '__main__': unittest.main()
