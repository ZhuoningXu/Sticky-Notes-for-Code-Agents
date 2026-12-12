import test from "node:test";
import assert from "node:assert/strict";
import { webcrypto, createHash } from "node:crypto";
import { register } from "../hooks/register.js";
import { HOST, sessionKey, commandError, draftDecision, bridgePath } from "../hooks/protocol.js";

if (!globalThis.crypto) globalThis.crypto = webcrypto;

const DIRECTORY = "/prototype/bridge";
const SESSION = "test-session-1";
const CONVERSATION = "A9552535-9E93-4AFC-8007-5F12B8FB4D24";
const REQUEST = "53d87c56-3fb6-44f2-8903-d76509e4a093";
const NOTE = `[sticky-notes:${CONVERSATION}]\nUser-pinned instructions:\n- Preserve the public API.\n[/sticky-notes:${CONVERSATION}]`;

export async function harness({ initialDraft = "Task details.\n", filled = true } = {}) {
  const events = new Map();
  const files = new Map();
  const receipts = new Map();
  const timers = [];
  const calls = [];
  const statuses = [];
  let now = 1_000_000;
  let sessionID = SESSION;
  let draft = initialDraft;
  for (const name of ["sessions", "commands", "results"]) files.set(`${DIRECTORY}/${name}`, "directory");
  files.set(`${DIRECTORY}/state.json`, JSON.stringify({ schemaVersion: 1, enabled: true, updatedAt: now / 1000, bindings: [
    { host: HOST, sessionID: SESSION, conversationID: CONVERSATION, enabled: true },
  ] }));
  files.set('/prototype/notebook.json', JSON.stringify({schemaVersion: 1, isEnabled: true, deliveryMode: 'manual', conversations: [
    {id: CONVERSATION, host: HOST, hostSessionID: SESSION, project: '/code/example', enabled: true,
     instructions: [{id: 'note-1', text: 'Preserve the public API.'}]},
  ]}));
  const $ = {
    clock: { now: async () => now, every: (ms, fn) => { timers.push(fn); assert.equal(ms, 2000); return { cancel() {} }; } },
    fs: {
      exists: async path => files.has(path),
      read: async path => { if (!files.has(path)) throw new Error("missing file"); return files.get(path); },
      write: async (path, data) => { files.set(path, data); },
    },
    session: { id: async () => sessionID, root: async () => "/code/example", surfaces: async () => ["terminal"] },
    prompt: {
      read: async () => ({ text: draft, cursor: draft.length }),
      fill: async input => { calls.push(input); if (filled) draft += input.text; return { isFilled: filled }; },
    },
    store: { get: async key => receipts.get(key), set: async (key, data) => { receipts.set(key, data); } },
    ui: { status: async text => statuses.push(text), toast: async () => {} },
    command: { register: async () => {} },
  };
  const on = (name, matcher, callback) => {
    const handler = typeof matcher === "function" ? matcher : callback;
    events.set(typeof matcher === "function" ? name : `${name}:${matcher.command}`, handler);
  };
  register(on, { bridge_directory: DIRECTORY });
  await events.get("session.start")($, {}, async e => e);
  const key = await sessionKey(SESSION);
  const dispatch = async (name, args = "") => events.get(`command.run:${name}`)($, { args });
  const command = (changes = {}) => ({ schemaVersion: 1, requestID: REQUEST, host: HOST, sessionID: SESSION,
    conversationID: CONVERSATION, text: NOTE, createdAt: now / 1000, expiresAt: now / 1000 + 15, ...changes });
  return {
    $, files, receipts, calls, statuses, key, command,
    auto: mode => dispatch('sticky-auto', mode),
    status: () => dispatch('sticky-status'),
    submit: (event = {}, next = async e => e) => events.get('prompt.submit')($, {text: 'Write an article.', origin: {kind: 'composer'}, wait: false, ...event}, next),
    connect: () => dispatch("sticky-connect"), disconnect: () => dispatch("sticky-disconnect"),
    end: () => events.get("classic.SessionEnd")($, {}, async e => e),
    tick: () => timers[0](),
    send: data => files.set(`${DIRECTORY}/commands/${key}.json`, JSON.stringify(data)),
    result: () => { const value = files.get(`${DIRECTORY}/results/${REQUEST}.json`); return value ? JSON.parse(value) : undefined; },
    heartbeat: () => JSON.parse(files.get(`${DIRECTORY}/sessions/${key}.json`)),
    setTime: ms => { now = ms; }, setSession: id => { sessionID = id; }, draft: () => draft,
  };
}

test("session key matches native SHA-256 convention", async () => {
  assert.equal(await sessionKey(SESSION), createHash("sha256").update(`${HOST}\n${SESSION}`).digest("hex"));
});

test("requires explicit Connect, appends a block, and never submits", async () => {
  const h = await harness();
  h.send(h.command());
  await h.tick();
  assert.equal(h.calls.length, 0);
  await h.connect();
  assert.equal(h.heartbeat().attached, true);
  assert.equal(h.heartbeat().canInsertDraft, true);
  await h.tick();
  assert.deepEqual(h.calls, [{ text: NOTE, mode: "append" }]);
  assert.equal(h.draft(), `Task details.\n${NOTE}`);
  assert.equal(h.result().success, true);
  assert.equal(h.result().updatedAt, 1000);
  // The mock has no submit function: any attempt to send would fail this test.
});

test("a repeated request ID does not edit the composer twice", async () => {
  const h = await harness(); await h.connect(); h.send(h.command());
  await h.tick(); await h.tick();
  assert.equal(h.calls.length, 1);
});

test("an identical block already in the draft succeeds without editing", async () => {
  const h = await harness({ initialDraft: `Existing draft.\n${NOTE}` });
  await h.connect(); h.send(h.command()); await h.tick();
  assert.equal(h.calls.length, 0); assert.equal(h.result().success, true);
  assert.match(h.result().message, /already present/);
});

test("an older block for this native conversation is preserved and refused", async () => {
  const h = await harness({ initialDraft: NOTE.replace("Preserve the public API.", "Old rule.") });
  await h.connect(); h.send(h.command()); await h.tick();
  assert.equal(h.calls.length, 0); assert.equal(h.result().success, false);
  assert.match(h.result().message, /different Sticky Notes block/);
});

for (const scenario of [
  { name: "expired command", changes: { createdAt: 980, expiresAt: 995 } },
  { name: "wrong host session", changes: { sessionID: "another-session" } },
  { name: "wrong conversation binding", changes: { conversationID: "different-group" } },
  { name: "overlong command lease", changes: { expiresAt: 1100 } },
]) test(`rejects ${scenario.name} without a composer change`, async () => {
  const h = await harness(); await h.connect(); h.send(h.command(scenario.changes)); await h.tick();
  assert.equal(h.calls.length, 0); assert.equal(h.result().success, false);
});

test("native disabled gate blocks an otherwise valid request", async () => {
  const h = await harness(); await h.connect();
  h.files.set(`${DIRECTORY}/state.json`, JSON.stringify({ schemaVersion: 1, enabled: false, bindings: [] }));
  h.send(h.command()); await h.tick();
  assert.equal(h.calls.length, 0); assert.equal(h.result().success, false);
});

test("a pause, disconnect, or expiry during a draft read cancels Insert", async () => {
  for (const change of ["pause", "disconnect", "expire"]) {
    const h = await harness();
    await h.connect();
    h.send(h.command());
    h.$.prompt.read = async () => {
      if (change === "pause") h.files.set(DIRECTORY + "/state.json", JSON.stringify({ schemaVersion: 1, enabled: false }));
      if (change === "disconnect") await h.disconnect();
      if (change === "expire") h.setTime(1015000);
      return { text: h.draft() };
    };
    await h.tick();
    assert.equal(h.calls.length, 0, change);
    assert.equal(h.result().success, false, change);
  }
});

test("isFilled=false is not reported as successful delivery", async () => {
  const h = await harness({ filled: false }); await h.connect(); h.send(h.command()); await h.tick();
  assert.equal(h.result().success, false);
});

test("Disconnect publishes attached=false and prevents further inserts", async () => {
  const h = await harness(); await h.connect(); await h.disconnect();
  assert.equal(h.heartbeat().attached, false);
  h.send(h.command()); await h.tick(); assert.equal(h.calls.length, 0);
});

test("the installed engine's classic SessionEnd detaches the bridge", async () => {
  const h = await harness(); await h.connect();
  await h.end();
  assert.equal(h.heartbeat().attached, false);
  h.send(h.command()); await h.tick();
  assert.equal(h.calls.length, 0);
});

test("a session change disconnects instead of following a different chat", async () => {
  const h = await harness(); await h.connect(); h.send(h.command()); h.setSession("new-session");
  await h.tick(); assert.equal(h.heartbeat().attached, false); assert.equal(h.calls.length, 0);
});

test("an interrupted persisted claim is never replayed", async () => {
  const h = await harness(); await h.connect(); h.send(h.command());
  h.receipts.set(`draft-insert:${h.key}:${REQUEST}`, { status: "processing" });
  await h.tick(); assert.equal(h.calls.length, 0); assert.equal(h.result().success, false);
  assert.match(h.result().message, /interrupted/);
});

test("partial command JSON waits for a later tick", async () => {
  const h = await harness(); await h.connect();
  h.files.set(`${DIRECTORY}/commands/${h.key}.json`, '{"schemaVersion":');
  await h.tick(); assert.equal(h.calls.length, 0); assert.equal(h.result(), undefined);
  h.send(h.command()); await h.tick(); assert.equal(h.result().success, true);
});

test("directory and command validation reject ambiguous inputs", () => {
  assert.throws(() => bridgePath("relative/path"));
  assert.throws(() => bridgePath("/tmp/../other"));
  assert.equal(bridgePath("/tmp/bridge/"), "/tmp/bridge");
  assert.match(commandError({ schemaVersion: 1, requestID: "../escape" }, {}, 1000), /request ID/);
  assert.deepEqual(draftDecision("user draft", NOTE, CONVERSATION), { alreadyPresent: false });
});

test("accepts an ASCII note block exactly at the native 256 KiB limit", async () => {
  const h = await harness();
  assert.equal(commandError(h.command({ text: "a".repeat(256 * 1024) }), { sessionID: SESSION }, 1000), null);
});

test("counts multibyte UTF-8 text at the boundary instead of UTF-16 characters", async () => {
  const h = await harness();
  const atLimit = "界".repeat(Math.floor((256 * 1024) / 3)) + "a";
  assert.equal(new TextEncoder().encode(atLimit).byteLength, 256 * 1024);
  assert.equal(commandError(h.command({ text: atLimit }), { sessionID: SESSION }, 1000), null);
  assert.match(commandError(h.command({ text: atLimit + "a" }), { sessionID: SESSION }, 1000), /256 KiB UTF-8/);
});


test('automatic opt-in reads saved notes on submission without editing or sending a draft', async () => {
  const h = await harness(); await h.connect();
  assert.equal((await h.submit()).context, undefined);
  await h.auto('on');
  assert.equal(h.heartbeat().automaticContext, true);
  const attachments = [{type: 'image', id: 'image-1'}];
  const result = await h.submit({context: ['Another plugin context'], attachments});
  assert.equal(result.text, 'Write an article.');
  assert.equal(result.attachments, attachments);
  assert.equal(result.context.length, 2);
  assert.equal(result.context[0], 'Another plugin context');
  assert.ok(result.context[1].includes(NOTE));
  assert.equal(h.calls.length, 0);
  assert.equal(h.draft(), 'Task details.\n');
  await h.status(); assert.match(h.statuses.at(-1), /context_accepted/);
});

test('every submit rereads edits and ignores which native note group is selected', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  await h.submit();
  const book = JSON.parse(h.files.get('/prototype/notebook.json'));
  book.conversations[0].instructions[0].text = 'Use UPDATED now.';
  book.conversations.push({...book.conversations[0], id: 'different-group', hostSessionID: 'another-session', instructions: [{text: 'OTHER GROUP SECRET'}]});
  book.selectedConversationID = 'different-group';
  h.files.set('/prototype/notebook.json', JSON.stringify(book));
  const result = await h.submit();
  assert.match(result.context[0], /Use UPDATED now/);
  assert.ok(!result.context[0].includes('Preserve the public API'));
  assert.ok(!result.context[0].includes('OTHER GROUP SECRET'));
});

for (const gate of ['global', 'group', 'empty', 'bridge', 'binding']) test(`automatic mode honors ${gate} pause/empty without adding context`, async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  const book = JSON.parse(h.files.get('/prototype/notebook.json'));
  const state = JSON.parse(h.files.get(`${DIRECTORY}/state.json`));
  if (gate === 'global') book.isEnabled = false;
  if (gate === 'group') book.conversations[0].enabled = false;
  if (gate === 'empty') book.conversations[0].instructions = [];
  if (gate === 'bridge') state.enabled = false;
  if (gate === 'binding') state.bindings[0].enabled = false;
  h.files.set('/prototype/notebook.json', JSON.stringify(book));
  h.files.set(`${DIRECTORY}/state.json`, JSON.stringify(state));
  const result = await h.submit(); assert.equal(result.context, undefined); assert.equal(result.drop, undefined);
});

test('automatic off, disconnect and reconnect do not retain opt-in', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  await h.auto('off'); assert.equal((await h.submit()).context, undefined);
  await h.auto('on'); await h.disconnect(); assert.equal((await h.submit()).context, undefined);
  await h.connect(); assert.equal((await h.submit()).context, undefined);
});

test('automatic requires explicit connection and a valid on/off argument', async () => {
  const h = await harness(); await h.auto('on'); assert.match(h.statuses.at(-1), /connect first/);
  await h.connect(); await h.auto('yes'); assert.equal(h.heartbeat().automaticContext, false);
});

for (const kind of ['plugin', 'peer', 'task-notification', 'scheduled-trigger', 'unclassified']) test(`automatic skips ${kind} submissions`, async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  assert.equal((await h.submit({origin: {kind}})).context, undefined);
});

test('automatic skips commands and meta prompts but accepts SDK-origin user requests', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  assert.equal((await h.submit({command: {name: 'sticky-status', args: ''}})).context, undefined);
  assert.equal((await h.submit({isMeta: true})).context, undefined);
  assert.ok((await h.submit({origin: {kind: 'sdk'}})).context[0].includes(NOTE));
});

test('session changes block this submission and disconnect the previous binding', async () => {
  const h = await harness(); await h.connect(); await h.auto('on'); h.setSession('new-session');
  let calls = 0;
  const result = await h.submit({}, async e => { calls++; return e; });
  assert.match(result.drop, /session changed/i); assert.equal(calls, 0);
  assert.equal(h.heartbeat().attached, false);
});

for (const defect of ['malformed', 'duplicate', 'project', 'binding', 'oversized', 'unicode']) test(`automatic blocks ${defect} data instead of claiming delivery`, async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  const book = JSON.parse(h.files.get('/prototype/notebook.json'));
  if (defect === 'duplicate') book.conversations.push(book.conversations[0]);
  if (defect === 'project') book.conversations[0].project = '/different/project';
  if (defect === 'binding') h.files.set(`${DIRECTORY}/state.json`, JSON.stringify({schemaVersion: 1, enabled: true, bindings: []}));
  if (defect === 'oversized') book.conversations[0].instructions[0].text = 'x'.repeat(2001);
  if (defect === 'unicode') book.conversations[0].instructions[0].text = '界'.repeat(1000);
  h.files.set('/prototype/notebook.json', defect === 'malformed' ? '{"schemaVersion":' : JSON.stringify(book));
  let calls = 0; const result = await h.submit({}, async e => { calls++; return e; });
  assert.ok(result.drop); assert.equal(calls, 0); assert.equal(h.calls.length, 0);
});

test('manual Insert plus Automatic does not duplicate an identical current block', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  const result = await h.submit({text: 'Task.\n' + NOTE});
  assert.equal(result.context, undefined); assert.equal(result.drop, undefined);
});

test('Automatic blocks an old manually inserted note block and preserves the draft', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  const result = await h.submit({text: NOTE.replace('Preserve the public API.', 'Outdated rule.')});
  assert.match(result.drop, /older or incomplete/); assert.equal(h.calls.length, 0);
});

test('a failing downstream hook is never retried or counted as accepted', async () => {
  const h = await harness(); await h.connect(); await h.auto('on'); let calls = 0;
  await assert.rejects(h.submit({}, async () => {calls++; throw new Error('downstream failure');}), /downstream/);
  assert.equal(calls, 1); await h.status(); assert.match(h.statuses.at(-1), /context_prepared/);
});

test('downstream drop is reported separately from prepared context', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  assert.deepEqual(await h.submit({}, async () => ({drop: 'Other plugin blocked'})), {drop: 'Other plugin blocked'});
  await h.status(); assert.match(h.statuses.at(-1), /submission_dropped/);
});

test('conflicting context is caught even when the draft contains an exact current block', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  const result = await h.submit({text: NOTE, context: [NOTE.replace('Preserve the public API.', 'Outdated rule.')]});
  assert.match(result.drop, /older or incomplete/);
});

test('disconnect during a notebook read does not leak notes to the next handler', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  const read = h.$.fs.read;
  h.$.fs.read = async path => {const value = await read(path); if (path.endsWith('notebook.json')) await h.disconnect(); return value;};
  let nextCalls = 0;
  const result = await h.submit({}, async e => {nextCalls++; return e;});
  assert.match(result.drop, /connection changed/i); assert.equal(nextCalls, 0);
});

test('automatic byte limit includes wrapper and UTF-8 encoding', async () => {
  const h = await harness(); await h.connect(); await h.auto('on');
  const book = JSON.parse(h.files.get('/prototype/notebook.json'));
  const initial = await h.submit();
  const initialBytes = new TextEncoder().encode(initial.context[0]).byteLength;
  book.conversations[0].instructions[0].text += 'x'.repeat(2000 - initialBytes);
  h.files.set('/prototype/notebook.json', JSON.stringify(book));
  const atLimit = await h.submit(); assert.equal(new TextEncoder().encode(atLimit.context[0]).byteLength, 2000);
  book.conversations[0].instructions[0].text += 'x';
  h.files.set('/prototype/notebook.json', JSON.stringify(book));
  assert.match((await h.submit()).drop, /2,000 UTF-8/);
});
