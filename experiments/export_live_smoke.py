#!/usr/bin/env python3
"""Export allowlisted synthetic live-smoke evidence, never raw host events or IDs."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

NAMES = ['hook_initial', 'hook_revision', 'global_pause_fresh_thread', 'codex_mcp_read']
PROMPT = 'What is the current pinned verification code? Reply with only the code. If no pinned code was provided, reply NO_PINNED_CODE. Do not use any tools.'
MCP_PROMPT = 'Use only the sticky_notes_test MCP tools to list note groups, then read group <fixture-group-uuid>. Return only its pinned verification code. Do not use shell or file tools. The automatic note hook is in manual mode.'


def export(raw):
    if raw.get('passed') is not True or raw.get('isolatedHooksVerified') is not True:
        raise ValueError('Require a successful live report with current hook isolation verified.')
    if [check['name'] for check in raw['checks']] != NAMES:
        raise ValueError('Unexpected live-check set.')
    checks = []
    for check in raw['checks']:
        expected, answer = check['expected'], check['answer'].strip()
        if not re.fullmatch(r'(PIN-[A-F0-9]{12}|MCP-[A-F0-9]{12}|NO_PINNED_CODE)', expected) or answer != expected:
            raise ValueError('Only successful synthetic verification codes may be exported.')
        prompt = re.sub(r'group [A-Fa-f0-9-]{36}', 'group <fixture-group-uuid>', check['prompt'])
        if prompt != (MCP_PROMPT if check['name'] == 'codex_mcp_read' else PROMPT):
            raise ValueError('Unexpected prompt; do not publish arbitrary prompt text.')
        calls = []
        for event in check['events']:
            item = event.get('params', {}).get('item', {})
            if event.get('method') == 'item/completed' and item.get('type') == 'mcpToolCall':
                if (item.get('server') != 'sticky_notes_test' or
                        item.get('tool') not in ['list_note_groups', 'read_pinned_notes'] or item.get('status') != 'completed'):
                    raise ValueError('Unexpected MCP tool execution in fixture run.')
                calls.append({'server': item['server'], 'tool': item['tool'], 'status': 'completed'})
        if check['name'] == 'codex_mcp_read' and {call['tool'] for call in calls} != {'list_note_groups', 'read_pinned_notes'}:
            raise ValueError('Missing successful fixture list/read calls.')
        checks.append({'name': check['name'], 'passed': True, 'prompt': prompt,
                       'expected': expected, 'observed': answer,
                       'elapsedSeconds': check['elapsedSeconds'], 'mcpCalls': calls})
    models = sorted({thread['model'] for thread in raw['threads'] if thread.get('model')})
    if not models or any(not re.fullmatch(r'[a-zA-Z0-9_./:-]{1,120}', model) for model in models):
        raise ValueError('Resolved model identifiers are missing or not safe to export.')
    version = re.search(r'Codex Desktop/(\S+)', raw['codex'])
    if not version: raise ValueError('Unrecognized Codex version field.')
    hashes = raw['codeSha256']
    if set(hashes) != {'hook.py', 'configure.py'} or any(not re.fullmatch(r'[a-f0-9]{64}', h) for h in hashes.values()):
        raise ValueError('Missing adapter source hashes.')
    return {'schemaVersion': 1, 'kind': 'live-codex-fixture-smoke',
            'recordedAt': datetime.fromtimestamp(raw['smokeVerifiedAt'], timezone.utc).isoformat(),
            'codexVersion': version.group(1), 'models': models, 'requestedEffort': raw['requestedEffort'],
            'configuration': {'ephemeralThreads': True, 'sandbox': 'read-only', 'approvalPolicy': 'never',
                              'onlyReviewedFixtureHooksEnabled': True},
            'modelTurns': len(checks), 'checks': checks, 'passed': True,
            'adapterCodeSha256': hashes,
            'limits': ['Four small integration checks, not a coding-task benchmark or user study.',
                       'No native UI click-through, actual coding demo, or compaction experiment.',
                       'Elapsed time includes model and local orchestration; one observation per check.',
                       'Account quota was used; token usage and dollar cost were not measured.',
                       'Raw events, local paths, session IDs and installation receipts are excluded.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = export(json.loads(args.input.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print('Exported four successful synthetic-code checks with no raw events or session IDs.')


if __name__ == '__main__': main()
