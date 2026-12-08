import { describe, expect, mock, test, tier } from 'claude-code/testing';

tier('user');
describe('Automatic context in the real Mods runtime', () => {
  test('connected opt-in preserves the user message and supplies the current note', async ($, on) => {
    const session = 'runtime-session';
    const group = 'A9552535-9E93-4AFC-8007-5F12B8FB4D24';
    const files = new Map<string, string>();
    for (const dir of ['sessions', 'commands', 'results']) files.set('/prototype/bridge/' + dir, 'directory');
    files.set('/prototype/notebook.json', JSON.stringify({schemaVersion: 1, isEnabled: true, conversations: [
      {id: group, host: 'Claude Code', hostSessionID: session, project: '/work', enabled: true,
       instructions: [{id: 'one', text: 'End with RUNTIME-NOTE-OK.'}]},
    ]}));
    files.set('/prototype/bridge/state.json', JSON.stringify({schemaVersion: 1, enabled: true, bindings: [
      {host: 'Claude Code', sessionID: session, conversationID: group, enabled: true},
    ]}));
    mock.clock(on);
    mock.store(on);
    on('session.start', ($, e) => ({cwd: e.cwd}));
    on('session.id', () => ({value: session}));
    on('session.root', () => ({value: '/work'}));
    on('session.surfaces', () => ({value: ['desktop']}));
    on('command.register', ($, e) => ({value: {command: e.name}}));
    on('ui.toast', () => ({value: undefined}));
    on('ui.status', () => ({value: undefined}));
    on('fs.exists', ($, e) => ({value: files.has(e.path)}));
    on('fs.read', ($, e) => ({value: files.get(e.path) ?? ''}));
    on('fs.write', ($, e) => {files.set(e.path, e.content); return {value: undefined};});
    let draftWrites = 0;
    on('prompt.fill', () => {draftWrites++; return {value: {isFilled: true}};});
    on('prompt.submit', ($, e) => ({text: e.text, context: e.context, origin: e.origin}));
    await $.session.start({surface: 'desktop', isInteractive: true, cwd: '/work'});
    const run = (command: string, args: string) => $.command.run({command, args, origin: {kind: 'composer'}, presentation: {isFullscreen: false, columns: 120}});
    await run('sticky-connect', '/prototype/bridge');
    await run('sticky-auto', 'on');
    const result = await $.prompt.submit({text: 'Write a short article.', origin: {kind: 'composer'}, wait: true});
    expect(result.text).toEqual('Write a short article.');
    expect(result.context?.[0]).toContain('End with RUNTIME-NOTE-OK.');
    expect(draftWrites).toEqual(0);
    await run('sticky-auto', 'off');
    const plain = await $.prompt.submit({text: 'A second task.', origin: {kind: 'composer'}, wait: true});
    expect(plain.context).toEqual(undefined);
  });
});
