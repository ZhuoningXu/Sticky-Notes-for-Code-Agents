"""Compare the two adapters with the Swift Copy format in a temporary notebook."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

CLAUDE = """
import {readFileSync} from 'node:fs';
import {automaticContext} from './development/integrations/claude-code/hooks/protocol.js';
const {book, state, connection, task} = JSON.parse(readFileSync(0, 'utf8'));
const result = automaticContext(book, state, connection, {text: task});
if (result.status !== 'ready') throw Error(result.status);
process.stdout.write(result.context);
"""


def delivered(root, notebook, book, task, turn):
    session = book['conversations'][0]['hostSessionID']
    if book['conversations'][0]['host'] == 'Claude Code':
        bindings = [dict(host=g['host'], sessionID=g['hostSessionID'],
                         conversationID=g['id'], enabled=True) for g in book['conversations']]
        payload = dict(book=book, task=task, state=dict(schemaVersion=1, enabled=True, bindings=bindings),
                       connection=dict(sessionID=session, projectRoot=str(notebook.parent)))
        return subprocess.check_output(['node', '--input-type=module', '-e', CLAUDE], cwd=root,
                                       text=True, input=json.dumps(payload))
    event = dict(hook_event_name='UserPromptSubmit', session_id=session, turn_id=turn,
                 prompt=task, cwd=str(notebook.parent))
    env = dict(os.environ, STICKY_NOTES_NOTEBOOK=str(notebook),
               STICKY_NOTES_RUNTIME_DIR=str(notebook.parent / 'bridge/codex-hook'),
               STICKY_NOTES_PROJECT_ROOT=str(notebook.parent))
    raw = subprocess.check_output([sys.executable, root / 'development/integrations/codex/hook.py'],
                                  text=True, input=json.dumps(event), env=env)
    return json.loads(raw)['hookSpecificOutput']['additionalContext']


def compare_notes(root, work):
    guide = (root / 'demo/README.md').read_text()
    example = guide.split('### 2. Add four separate notes')[1].split('### 4.')[0]
    *notes, task = re.findall(r'```text\n(.*?)\n```', example, re.S)
    if len(notes) != 4 or 'STICKY-DEMO-OK' not in notes[-1]:
        raise ValueError('Expected the four writing notes from demo/README.md.')
    edited = notes[:3] + [notes[-1].replace('STICKY-DEMO-OK', 'STICKY-DEMO-UPDATED')]
    swift = root / 'development/.cache/native-prototype/build/debug/StickyNotesPrototype'
    if not swift.is_file():
        sys.exit('Build the editor first with bash development/macos/build.sh')
    path = work / 'notebook.json'
    for host in ['Codex', 'Claude Code']:
        groups = [dict(id=str(uuid4()).upper(), title=s, host=host, hostSessionID=s,
                       project=str(work), enabled=True, instructions=[]) for s in ('A', 'B')]
        target, other = groups
        other['instructions'] = [dict(id=str(uuid4()), text='B_ONLY')]
        book = dict(schemaVersion=1, isEnabled=True, deliveryMode='automatic', alwaysOnTop=False, paperStyle='\u6de1\u9ec4\u8272',
                    selectedConversationID=other['id'], conversations=groups)
        ids = [str(uuid4()) for _ in notes]
        for turn, items in [('initial', notes), ('edit', edited), ('delete', notes[:3])]:
            target['instructions'] = [dict(id=i, text=s) for i, s in zip(ids, items)]
            path.write_text(json.dumps(book))
            # The Swift preview uses the editor's Copy block with a one-line version header.
            rows = json.loads(subprocess.check_output([swift, '--data-directory', work, '--describe-notebook']))
            copy_block = next(r['preview'] for r in rows if r['id'] == target['id']).split('\n', 1)[1]
            block = delivered(root, path, book, task, turn).split('\n', 1)[1]
            if block != copy_block:
                sys.exit(f'{host} {turn}: the delivered text differs from Copy.')
            if 'B_ONLY' in block or block.splitlines()[2:-1] != ['- ' + text for text in items]:
                sys.exit(f'{host} {turn}: the notes differ from the current list in chat A.')
            print(host, turn, len(items), 'notes match Copy, other session excluded')


if __name__ == '__main__':
    checkout = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as temp:
        compare_notes(checkout, Path(temp).resolve())
