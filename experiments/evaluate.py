#!/usr/bin/env python3
"""Evaluate fresh note delivery using synthetic fixtures and the actual hook CLI.

No model, host configuration, user notebook, or compaction event is used.
The manual baseline is an idealized copy/paste payload, not a human study.
"""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / 'development/integrations/codex/hook.py'
CASES = Path(__file__).with_name('cases.json')
GROUPS = {'a': 'A9552535-9E93-4AFC-8007-5F12B8FB4D24',
          'b': 'B9552535-9E93-4AFC-8007-5F12B8FB4D24'}
SESSIONS = {'a': 'fixture-session-a', 'b': 'fixture-session-b', 'unbound': 'fixture-unbound'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manual_block(group_id, notes):
    """Independent oracle for the public native Copy format; preserve whitespace."""
    nonempty = [text for text in notes if text.strip()]
    if not nonempty:
        return ''
    return ('[sticky-notes:' + group_id + ']\nUser-pinned instructions:\n'
            + '\n'.join('- ' + text.replace('\n', '\n  ') for text in nonempty)
            + '\n[/sticky-notes:' + group_id + ']')


def hook_block(context):
    """Require the version wrapper and keep the entire body for exact comparison."""
    if context == '':
        return ''
    match = re.fullmatch(r'Sticky Notes for this Codex turn\. Snapshot version: [0-9a-f]{16}\.\n(.*)',
                         context, re.DOTALL)
    return match.group(1) if match else None


def judge(value, expected_block, expected_status, status, returncode, stderr,
          unchanged, ignored=False):
    context = value.get('hookSpecificOutput', {}).get('additionalContext', '')
    block = hook_block(context)
    required_block = expected_status == 'blocked_adapter_error'
    expected_message = (expected_status or '').replace('_', ' ')
    if ignored:
        output_ok = value == {}
    elif required_block:
        output_ok = value.get('decision') == 'block' and bool(value.get('reason'))
    elif expected_block:
        output_ok = value.get('hookSpecificOutput', {}).get('hookEventName') == 'UserPromptSubmit'
    else:
        message = value.get('systemMessage', '')
        output_ok = expected_message in message and 'no context injected' in message
    return {
        'exactContent': block == expected_block,
        'expectedOutcome': bool(output_ok and (required_block or 'decision' not in value)),
        'expectedStatus': status == expected_status,
        'cleanExit': returncode == 0 and stderr == '',
        'notebookUnchanged': unchanged,
    }


def group(session, notes, project):
    return {'id': GROUPS[session], 'host': 'Codex', 'hostSessionID': SESSIONS[session],
            'project': str(project), 'title': 'Synthetic group ' + session, 'enabled': True,
            'instructions': [{'id': 'fixture-note-' + str(i), 'text': text} for i, text in enumerate(notes)]}


def make_case(case, project, guard):
    selected = case.get('session', 'a')
    groups = [group('a', ['ALPHA other-chat sentinel.'], project),
              group('b', ['BETA other-chat sentinel.'], project)]
    target = groups[0 if selected == 'a' else 1]
    notes = case.get('notes', ['Preserve the public API.'])
    target['instructions'] = group(selected, notes, project)['instructions']
    # The visible selection intentionally disagrees with the submitting session.
    book = {'schemaVersion': 1, 'isEnabled': True, 'deliveryMode': 'automatic',
            'conversations': groups, 'selectedConversationID': groups[1 if selected == 'a' else 0]['id']}
    if case.get('history'):
        target['history'] = [{'id': 'fixture-revision', 'savedAt': 0, 'reason': 'Deleted note',
                              'instructions': [{'id': 'old-note', 'text': 'DELETED_HISTORY_SENTINEL'}]}]
    mutation = case.get('mutation')
    if mutation == 'global_off': book['isEnabled'] = False
    if mutation == 'group_off': target['enabled'] = False
    if mutation == 'manual': book['deliveryMode'] = 'manual'
    if mutation == 'duplicate': book['conversations'].append(copy.deepcopy(target))
    if mutation == 'oversized': target['instructions'][0]['text'] = 'x' * 2001
    if mutation == 'unbound': selected = 'unbound'
    expected = '' if guard else manual_block(target['id'], notes)
    status = case['expectedStatus'] if guard else ('context_prepared' if expected else 'empty')
    return book, selected, expected, status


def percentile95(values):
    return sorted(values)[max(0, math.ceil(len(values) * 0.95) - 1)]


def summarize(rows):
    comparisons = [row for row in rows if row['category'] == 'comparison']
    active = [row for row in comparisons if row['expectedBlock']]
    guards = [row for row in rows if row['category'] == 'guard']
    times = [row['elapsedMs'] for row in rows]
    methods = {}
    for name in ['no_reattachment', 'ideal_manual_refresh', 'automatic_hook']:
        matches = sum(row['methods'][name]['exactContent'] for row in active)
        methods[name] = {'exactFreshPayloads': matches, 'eligibleSubmissions': len(active),
                         'rate': matches / len(active) if active else None}
    return {'comparison': methods,
            'emptySubmissions': {'passed': sum(row['passed'] for row in comparisons if not row['expectedBlock']),
                                 'total': len(comparisons) - len(active)},
            'guardCases': {'passed': sum(row['passed'] for row in guards), 'total': len(guards)},
            'hookInvocations': {'passed': sum(row['passed'] for row in rows), 'total': len(rows)},
            'hookProcessMs': {'n': len(times), 'median': round(statistics.median(times), 3),
                              'p95NearestRank': round(percentile95(times), 3),
                              'minimum': round(min(times), 3), 'maximum': round(max(times), 3)},
            'analyticalCopyPasteOperations': {
                'idealManualRefresh': len(active) * 2, 'automaticHook': 0,
                'assumption': 'One Copy and one Paste per nonempty submission; setup, editing, focus, group selection and sending are excluded. Not observed user actions or measured time.'}}


def evaluate(config):
    if config.get('schemaVersion') != 1 or not 1 <= config.get('repeats', 0) <= 100:
        raise ValueError('Expected schemaVersion 1 and repeats between 1 and 100.')
    rows = []
    with tempfile.TemporaryDirectory(prefix='sticky-evaluation-') as temp:
        root = Path(temp).resolve()
        for repeat in range(config['repeats']):
            base = root / str(repeat); project = base / 'project'; project.mkdir(parents=True)
            notebook = base / 'notebook.json'; runtime = base / 'bridge/codex-hook'
            (project / 'src').mkdir()
            env = {**os.environ, 'STICKY_NOTES_NOTEBOOK': str(notebook),
                   'STICKY_NOTES_RUNTIME_DIR': str(runtime), 'STICKY_NOTES_PROJECT_ROOT': str(project)}
            # Reuse sessions within a repeat so changed/deleted notes follow earlier turns.
            for category in ['comparison', 'guards']:
                for case in config[category]:
                    book, selected, expected, wanted_status = make_case(case, project, category == 'guards')
                    notebook.write_text(json.dumps(book), encoding='utf-8')
                    mutation = case.get('mutation')
                    if mutation == 'invalid_json': notebook.write_text('{invalid', encoding='utf-8')
                    if mutation == 'missing_file': notebook.unlink()
                    before = notebook.read_bytes() if notebook.exists() else None
                    # Isolate the status observation from earlier invocations without deleting snapshots.
                    key = hashlib.sha256(('Codex\n' + SESSIONS[selected]).encode()).hexdigest()
                    status_path = runtime / 'status' / (key + '.json')
                    if status_path.exists(): status_path.unlink()
                    payload = {'hook_event_name': 'UserPromptSubmit', 'session_id': SESSIONS[selected],
                               'turn_id': 'fixture-turn-' + case['id'], 'cwd': str(project), 'prompt': config['prompt']}
                    if case.get('cwd') == 'nested': payload['cwd'] = str(project / 'src')
                    if mutation == 'outside': payload['cwd'] = str(base)
                    if mutation == 'subagent': payload['agent_id'] = 'fixture-child'
                    if mutation == 'missing_turn': del payload['turn_id']
                    started = time.perf_counter()
                    completed = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                                               text=True, capture_output=True, env=env,
                                               timeout=config['timeoutSeconds'])
                    elapsed = (time.perf_counter() - started) * 1000
                    value = json.loads(completed.stdout)
                    after = notebook.read_bytes() if notebook.exists() else None
                    actual_status = json.loads(status_path.read_text())['status'] if status_path.exists() else None
                    checks = judge(value, expected, wanted_status, actual_status, completed.returncode,
                                   completed.stderr, before == after, ignored=mutation in ['outside', 'subagent'])
                    context = value.get('hookSpecificOutput', {}).get('additionalContext', '')
                    row = {'case': case['id'], 'repeat': repeat + 1,
                           'category': 'guard' if category == 'guards' else 'comparison',
                           'expectedBlock': expected, 'expectedStatus': wanted_status,
                           'actualStatus': actual_status, 'checks': checks, 'passed': all(checks.values()),
                           'hookOutput': value, 'hookExitCode': completed.returncode,
                           'contextBytes': len(context.encode('utf-8')), 'elapsedMs': round(elapsed, 3)}
                    if category == 'comparison':
                        row['methods'] = {
                            'no_reattachment': {'exactContent': expected == '', 'payload': ''},
                            'ideal_manual_refresh': {'exactContent': True, 'payload': expected},
                            'automatic_hook': {'exactContent': checks['exactContent'], 'payload': context}}
                    rows.append(row)
    return rows


def render(report, methodology_link='../../experiments/README.md'):
    summary = report['summary']; overall = summary['hookInvocations']; guards = summary['guardCases']
    lines = ['# Local engineering evaluation', '',
             'Recorded ' + report['recordedAt'] + '. Synthetic fixtures; no model calls or compaction events.', '',
             '## Fresh note payload comparison', '',
             '| Method | Exact fresh payload / nonempty submissions |', '| --- | --- |']
    for name, value in summary['comparison'].items():
        lines.append('| ' + name + ' | ' + str(value['exactFreshPayloads']) + ' / ' + str(value['eligibleSubmissions']) + ' |')
    lines += ['', 'The manual baseline is an idealized correct copy/paste, not observed UI behavior. Its perfect',
              'score follows from its definition. No reattachment means no **new** notes are appended;',
              'it says nothing about what an agent retains in earlier context. This comparison measures',
              'fresh payload delivery, not coding success, memory, or instruction following.', '',
              '## Automatic hook outcomes', '',
              f"- Exact output/status, clean exit and unchanged notebook: {overall['passed']} / {overall['total']}.",
              f"- Guard/error cases with their expected outcome: {guards['passed']} / {guards['total']}.",
              '- Empty-group checks: {passed} / {total}.'.format(**summary['emptySubmissions']),
              '- Full hook process time (startup and file I/O included): median {median} ms, p95 {p95NearestRank} ms; range {minimum}-{maximum} ms, n={n}.'.format(**summary['hookProcessMs']), '',
              'These are five repetitions of a small designed scenario set, not independent users or',
              'repository tasks. Guard cases include expected blocks and skips, not application failures.',
              'Timing is local subprocess overhead, not model latency or a comparison with human speed.', '',
              '## Per-scenario outcomes', '', '| Scenario | Category | Expected status | Passed / runs |',
              '| --- | --- | --- | --- |']
    for case in dict.fromkeys(row['case'] for row in report['rows']):
        rows = [row for row in report['rows'] if row['case'] == case]
        first = rows[0]
        lines.append(f"| {case} | {first['category']} | {first['expectedStatus'] or 'ignored (no status)'} | {sum(row['passed'] for row in rows)} / {len(rows)} |")
    operations = summary['analyticalCopyPasteOperations']
    lines += ['', '## Workflow operation estimate', '',
              f"For these nonempty submissions, ideal manual refresh requires {operations['idealManualRefresh']} Copy/Paste operations; automatic delivery requires {operations['automaticHook']}.",
              operations['assumption'], '',
              '## Reproduce and inspect', '',
              'Run `python3 experiments/evaluate.py --output development/.runs/evaluation` from the repository root.',
              'Run `python3 experiments/evaluate.py --summarize results/engineering/report.json --output development/.runs/reanalysis` to regenerate analysis from recorded rows.',
              'The [JSON report](report.json) includes every synthetic output, check, runtime version and source hash.',
              'See [methodology](' + methodology_link + ') for assumptions, failure cases and limits.', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=CASES)
    parser.add_argument('--output', type=Path, default=ROOT / 'development/.runs/evaluation')
    parser.add_argument('--summarize', type=Path, help='Regenerate summary from a saved report without executing hooks')
    args = parser.parse_args()
    if args.summarize:
        report = json.loads(args.summarize.read_text())
    else:
        config = json.loads(args.config.read_text())
        report = {'schemaVersion': 1, 'kind': 'synthetic-local-hook-evaluation',
                  'recordedAt': datetime.now(timezone.utc).isoformat(), 'modelCalls': 0, 'modelVersion': None,
                  'compactionEvents': 0, 'config': config,
                  'environment': {'python': platform.python_version(), 'os': platform.system(),
                                  'osVersion': platform.mac_ver()[0] or platform.release(), 'architecture': platform.machine()},
                  'sourceSha256': {str(path.relative_to(ROOT)): sha(path) for path in [HOOK, Path(__file__).resolve()]},
                  'configSha256': sha(args.config), 'rows': evaluate(config)}
    report['summary'] = summarize(report['rows'])
    report['passed'] = all(row['passed'] for row in report['rows'])
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    methodology_link = os.path.relpath(ROOT / 'experiments/README.md', args.output.resolve())
    (args.output / 'README.md').write_text(render(report, methodology_link), encoding='utf-8')
    overall = report['summary']['hookInvocations']
    print(f"{overall['passed']}/{overall['total']} automatic hook cases met expected outcomes. Model calls: 0. Compaction events: 0.")
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
