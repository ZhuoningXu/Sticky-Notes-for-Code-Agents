#!/usr/bin/env python3
"""Exercise the real hook subprocess with disposable synthetic events; no model."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / 'development/integrations/codex/hook.py'


def run():
    results = []
    with tempfile.TemporaryDirectory(prefix='sticky-engineering-') as temp:
        root = Path(temp).resolve(); project = root / 'work'; project.mkdir()
        path = root / 'notes/notebook.json'; path.parent.mkdir()
        session_a, session_b = str(uuid.uuid4()), str(uuid.uuid4())
        def group(session, text):
            return {'id': str(uuid.uuid4()).upper(), 'title': 'Disposable fixture', 'host': 'Codex',
                    'hostSessionID': session, 'project': str(project), 'enabled': True,
                    'instructions': [{'id': str(uuid.uuid4()).upper(), 'text': text}]}
        a, b = group(session_a, 'ALPHA requirement'), group(session_b, 'BETA requirement')
        book = {'schemaVersion': 1, 'conversations': [a, b], 'selectedConversationID': b['id'],
                'alwaysOnTop': False, 'paperStyle': '淡黄色', 'isEnabled': True, 'deliveryMode': 'automatic'}
        env = {**os.environ, 'STICKY_NOTES_NOTEBOOK': str(path), 'STICKY_NOTES_PROJECT_ROOT': str(project),
               'STICKY_NOTES_RUNTIME_DIR': str(path.parent / 'bridge/codex-hook')}

        def invoke(name, predicate, session=session_a, cwd=project):
            path.write_text(json.dumps(book), encoding='utf-8')
            before = path.read_bytes()
            payload = {'hook_event_name': 'UserPromptSubmit', 'session_id': session,
                       'turn_id': str(uuid.uuid4()), 'cwd': str(cwd), 'prompt': 'Synthetic demo event'}
            started = time.perf_counter()
            result = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), env=env,
                                    capture_output=True, text=True, timeout=10)
            elapsed = time.perf_counter() - started
            value = json.loads(result.stdout)
            context = value.get('hookSpecificOutput', {}).get('additionalContext', '')
            passed = predicate(value, context) and before == path.read_bytes()
            results.append({'name': name, 'passed': passed, 'seconds': round(elapsed, 4), 'hookExitCode': result.returncode})
            if not passed: raise AssertionError('Local demo check failed: ' + name)

        invoke('initial_delivery', lambda v, c: 'ALPHA' in c and 'BETA' not in c)
        a['instructions'][0]['text'] = 'UPDATED requirement'
        invoke('edited_notes_on_next_submit', lambda v, c: 'UPDATED' in c and 'ALPHA' not in c)
        invoke('separate_chat_isolation', lambda v, c: 'BETA' in c and 'UPDATED' not in c, session=session_b)
        book['isEnabled'] = False
        invoke('global_pause', lambda v, c: not c and 'global disabled' in v.get('systemMessage', ''))
        book['isEnabled'] = True; a['enabled'] = False
        invoke('group_pause', lambda v, c: not c and 'group disabled' in v.get('systemMessage', ''))
        a['enabled'] = True; book['deliveryMode'] = 'manual'
        invoke('manual_mode', lambda v, c: not c and 'manual mode' in v.get('systemMessage', ''))
        book['deliveryMode'] = 'automatic'
        a['instructions'] = []
        invoke('deleted_notes', lambda v, c: not c and 'empty' in v.get('systemMessage', ''))
        a['instructions'] = [{'id': str(uuid.uuid4()).upper(), 'text': 'x' * 2500}]
        invoke('oversize_reports_block', lambda v, c: not c and v.get('decision') == 'block')
        invoke('outside_repository_ignored', lambda v, c: v == {} and not c, cwd=root)
    return {'schemaVersion': 1, 'kind': 'local-hook-subprocess-smoke', 'passed': True,
            'modelCalls': 0, 'compactionExperiment': False, 'checks': results,
            'limits': 'Synthetic host events validate local integration only, not live host compatibility or model compliance.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    report = run()
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + '\n')
    print('PASS: 9 local hook workflow checks. No model calls or compaction experiment.')
    print(report['limits'])


if __name__ == '__main__': main()
