#!/usr/bin/env python3
"""Compare the real Swift preview with the unchanged Python injection payload."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import uuid

spec = importlib.util.spec_from_file_location('hook', Path(__file__).parents[1] / 'hook.py')
hook = importlib.util.module_from_spec(spec); spec.loader.exec_module(hook)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--executable', type=Path, required=True)
    args = parser.parse_args()
    groups = []
    for text in ['Keep the API.', '中文与 emoji 📝', 'one\n  two\nthree', '', ' \t\n', '\x1c\u0085', '\u200b', 'quote " / \\ end']:
        groups.append({'id': str(uuid.uuid4()).upper(), 'host': 'Codex', 'title': 'Fixture', 'project': '/fixture',
                       'instructions': [{'id': str(uuid.uuid4()).upper(), 'text': text}]})
    overhead = hook.make_snapshot(groups[0], 'session', 'turn')['outputBytes'] - len(groups[0]['instructions'][0]['text'])
    for length in [2000 - overhead, 2001 - overhead]:
        groups.append({**groups[0], 'id': str(uuid.uuid4()).upper(),
                       'instructions': [{'id': str(uuid.uuid4()).upper(), 'text': 'a' * length}]})
    with tempfile.TemporaryDirectory() as tmp:
        book = {'schemaVersion': 1, 'conversations': groups, 'alwaysOnTop': False, 'paperStyle': '淡黄色'}
        Path(tmp, 'notebook.json').write_text(json.dumps(book), encoding='utf-8')
        output = subprocess.check_output([str(args.executable.resolve()), '--data-directory', tmp, '--describe-notebook'], text=True)
        native = {v['id']: v for v in json.loads(output)}
        for group in groups:
            row = native[group['id']]
            if not group['instructions'][0]['text'].strip():
                assert row['bytes'] == 0 and row['preview'] == ''
                continue
            try:
                snapshot = hook.make_snapshot(group, 'session', 'turn')
            except hook.AdapterError:
                assert row['bytes'] > 2000
            else:
                assert row['bytes'] == snapshot['outputBytes']
                expected = row['preview'].replace('Snapshot version: 0000000000000000.',
                                                  'Snapshot version: ' + snapshot['version'][:16] + '.', 1)
                assert expected == snapshot['context']
    print('PASS: 10 Swift/Python payload comparisons, including Unicode, whitespace and the 2,000-byte boundary.')


if __name__ == '__main__': main()
