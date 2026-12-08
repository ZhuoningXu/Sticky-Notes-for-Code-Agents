import {
  HOST, SCHEMA_VERSION, HEARTBEAT_SECONDS, bridgePath, sessionKey,
  validRequestID, commandError, bindingError, draftDecision, makeResult,
  notebookPath, automaticContext,
} from "./protocol.js";

// All I/O uses Claude's documented mods API. No Node imports, HTTP server,
// clipboard, key simulation, host-private files, or model calls are used.
const seconds = async $ => (await $.clock.now()) / 1000;
const readJSON = async ($, path) => JSON.parse(await $.fs.read(path));
const writeJSON = async ($, path, data) => $.fs.write(path, JSON.stringify(data) + "\n");

async function identity($) {
  const sessionID = await $.session.id();
  const projectRoot = await $.session.root();
  const key = await sessionKey(sessionID);
  const folder = projectRoot.split("/").filter(Boolean).at(-1) || projectRoot;
  return { sessionID, projectRoot, key, title: `${folder} · ${sessionID.slice(0, 8)}` };
}

async function publish($, connection, isAttached) {
  await writeJSON($, `${connection.directory}/sessions/${connection.key}.json`, {
    schemaVersion: SCHEMA_VERSION, host: HOST, sessionID: connection.sessionID,
    projectRoot: connection.projectRoot, title: connection.title,
    canInsertDraft: isAttached && connection.canInsertDraft, attached: isAttached, updatedAt: await seconds($),
    automaticContext: isAttached && connection.automatic === true,
  });
}

async function disconnect($, connectionState, reason) {
  const old = connectionState.attached;
  connectionState.attached = null;
  connectionState.generation += 1;
  if (old) await publish($, old, false);
  if (reason) await $.ui.status(reason);
}

async function deliverResult($, connection, result) {
  await writeJSON($, `${connection.directory}/results/${result.requestID}.json`, result);
}

async function processCommand($, connectionState, connection, mine) {
  const commandPath = `${connection.directory}/commands/${connection.key}.json`;
  if (!(await $.fs.exists(commandPath))) return;
  let command;
  try {
    command = await readJSON($, commandPath);
  } catch {
    // A native writer may be replacing a file. Retry next tick; never act on
    // partial JSON and never invent a request ID for a result file.
    return;
  }
  if (!validRequestID(command?.requestID)) return;
  const receiptKey = `draft-insert:${connection.key}:${command.requestID}`;
  const previous = await $.store.get(receiptKey);
  if (previous) {
    const result = previous.result || makeResult(command, false,
      "An earlier attempt was interrupted. Check the draft before requesting another Insert.", await seconds($));
    await deliverResult($, connection, result);
    return;
  }

  async function finish(success, message) {
    const result = makeResult(command, success, message, await seconds($));
    await $.store.set(receiptKey, { status: "done", result });
    await deliverResult($, connection, result);
  }

  let error = commandError(command, connection, await seconds($));
  if (error) { await finish(false, error); return; }
  let state;
  try { state = await readJSON($, `${connection.directory}/state.json`); }
  catch { await finish(false, "Cannot read native bridge state. Try Insert again."); return; }
  error = bindingError(state, command);
  if (error) { await finish(false, error); return; }
  if (!connectionState.attached || mine !== connectionState.generation || connectionState.attached.sessionID !== connection.sessionID ||
      await $.session.id() !== connection.sessionID) {
    await finish(false, "The session disconnected or changed. Connect it again first.");
    return;
  }

  // Persist a claim before any composer change. A crash after this point
  // leaves an uncertain result, not an automatic replay that duplicates text.
  await $.store.set(receiptKey, { status: "processing" });
  try {
    // This draft stays inside the adapter. It is never exported or saved.
    const draft = await $.prompt.read();
    const decision = draftDecision(draft.text, command.text, command.conversationID);
    if (decision.error) { await finish(false, decision.error); return; }
    if (decision.alreadyPresent) { await finish(true, "This note block is already present in the draft. Nothing was sent."); return; }
    if (!connectionState.attached || mine !== connectionState.generation || await $.session.id() !== connection.sessionID ||
        await seconds($) >= command.expiresAt) {
      await finish(false, "The Insert request is no longer attached to a live session or has expired.");
      return;
    }
    // Recheck the native gate just before editing. Selecting another local
    // note group never implicitly redirects this request to another session.
    const latestState = await readJSON($, `${connection.directory}/state.json`);
    error = bindingError(latestState, command);
    if (error) { await finish(false, error); return; }
    if (!connectionState.attached || mine !== connectionState.generation || await $.session.id() !== connection.sessionID ||
        await seconds($) >= command.expiresAt) {
      await finish(false, "The session changed or the Insert request expired while checking its binding.");
      return;
    }
    const result = await $.prompt.fill({ text: command.text, mode: "append" });
    await finish(result.isFilled === true, result.isFilled === true
      ? "Notes appended to the bound session's draft. Nothing was sent."
      : "No composer accepted the text. Close dialogs and try Insert again.");
  } catch (error) {
    await finish(false, `Insert could not be confirmed: ${String(error)}. Check the draft before retrying.`);
  }
}

async function tick($, connectionState) {
  if (connectionState.polling || !connectionState.attached) return;
  connectionState.polling = true;
  const connection = connectionState.attached;
  const mine = connectionState.generation;
  try {
    const current = await identity($);
    if (current.sessionID !== connection.sessionID || current.projectRoot !== connection.projectRoot) {
      await disconnect($, connectionState, "Sticky Notes disconnected: this session or project changed. Run /sticky-connect again.");
      return;
    }
    await publish($, connection, true);
    await processCommand($, connectionState, connection, mine);
    connectionState.lastError = "";
  } catch (error) {
    const message = String(error);
    if (connectionState.lastError !== message) await $.ui.status(`Sticky Notes bridge error: ${message}`);
    connectionState.lastError = message;
    // A failed heartbeat becomes stale in the native app after 10 seconds.
  } finally {
    connectionState.polling = false;
  }
}

async function prepareAutomatic($, connectionState, event) {
  const connection = connectionState.attached;
  if (!connection?.automatic || event.command || event.isMeta ||
      !['composer', 'bridge', 'sdk'].includes(event.origin?.kind)) return { status: 'skip' };
  const generation = connectionState.generation;
  const current = await identity($);
  if (current.sessionID !== connection.sessionID || current.projectRoot !== connection.projectRoot) {
    await disconnect($, connectionState, 'Sticky Notes disconnected: session changed. Run /sticky-connect again.');
    throw new Error('The session changed. Reconnect before using Automatic.');
  }
  const raw = await $.fs.read(notebookPath(connection.directory));
  if (raw.length > 10 * 1024 * 1024) throw new Error('Notebook is too large for automatic delivery.');
  const book = JSON.parse(raw);
  const state = await readJSON($, `${connection.directory}/state.json`);
  const prepared = automaticContext(book, state, connection, event);
  // No cached note block: each submission reads a fresh saved version.
  const latest = await identity($);
  if (connectionState.attached !== connection || generation !== connectionState.generation ||
      latest.sessionID !== connection.sessionID || latest.projectRoot !== connection.projectRoot) {
    throw new Error('The connection changed while preparing notes. Try again after connecting.');
  }
  if (!connection.automatic) return { status: 'skip' };
  return prepared;
}

async function noteAutomaticStatus($, connectionState, record) {
  connectionState.lastAutomatic = record;
  // This is evidence about the adapter, never a claim of model compliance.
  try { await $.ui.status(`Sticky Notes Automatic: ${record.status}${record.noteCount ? ` · ${record.noteCount} notes · ${record.bytes} bytes` : ''}`); }
  catch { /* Display errors must not resubmit or drop an accepted prompt. */ }
}

export function register(on, options = {}) {
  const connectionState = { attached: null, polling: false, generation: 0, lastError: "", lastAutomatic: null };
  on("session.start", async ($, e, next) => {
    $.clock.every(HEARTBEAT_SECONDS * 1000, () => tick($, connectionState));
    // Commands are explicit user actions and may run without a model turn.
    for (const spec of [
      { name: "sticky-connect", description: "Connect this session to the native Sticky Notes app", argumentHint: "[absolute bridge directory]", immediate: true },
      { name: "sticky-disconnect", description: "Disconnect this session from Sticky Notes", immediate: true },
      { name: "sticky-status", description: "Show this session's explicit Sticky Notes connection", immediate: true },
      { name: "sticky-auto", description: "Enable or disable notes on each submitted prompt", argumentHint: "on|off", immediate: true },
    ]) await $.command.register(spec);
    return next(e);
  });

  on("command.run", { command: "sticky-connect" }, async ($, e) => {
    try {
      const directory = bridgePath((e.args || "").trim() || options.bridge_directory);
      for (const subdir of ["sessions", "commands", "results"]) {
        if (!(await $.fs.exists(`${directory}/${subdir}`))) throw new Error("Open the native app first; its bridge directories are missing.");
      }
      const surfaces = await $.session.surfaces();
      if (connectionState.attached) await disconnect($, connectionState);
      const connection = { ...await identity($), directory, automatic: false,
        canInsertDraft: surfaces.some(surface => ["terminal", "desktop", "vscode"].includes(surface)) };
      await publish($, connection, true);
      connectionState.attached = connection;
      connectionState.generation += 1;
      connectionState.lastAutomatic = null;
      await $.ui.toast("Sticky Notes connected. Select this session in the native app.");
      await $.ui.status(`Sticky Notes connected: ${connection.title}`);
    } catch (error) {
      await $.ui.status(`Sticky Notes could not connect: ${String(error)}`);
    }
    return {};
  });

  on("command.run", { command: "sticky-auto" }, async ($, e) => {
    try {
      const mode = (e.args || '').trim().toLowerCase();
      if (!['on', 'off'].includes(mode)) throw new Error('Use /sticky-auto on or /sticky-auto off.');
      const connection = connectionState.attached;
      if (!connection) throw new Error('Run /sticky-connect first.');
      const current = await identity($);
      if (current.sessionID !== connection.sessionID || current.projectRoot !== connection.projectRoot) throw new Error('Session changed; reconnect first.');
      if (mode === 'on' && !(await $.fs.exists(notebookPath(connection.directory)))) throw new Error('Open the native app; its saved notebook is missing.');
      connection.automatic = mode === 'on';
      connectionState.generation += 1;
      await publish($, connection, true);
      await $.ui.status(mode === 'on'
        ? 'Sticky Notes Automatic ON. Saved notes will accompany your next message; no Insert is needed. Global and group switches still apply.'
        : 'Sticky Notes Automatic OFF. Use Insert for future messages. Earlier messages are unchanged.');
    } catch (error) { await $.ui.status(`Sticky Notes: ${String(error)}`); }
    return {};
  });

  on('prompt.submit', async ($, e, next) => {
    let prepared;
    try { prepared = await prepareAutomatic($, connectionState, e); }
    catch (error) {
      await noteAutomaticStatus($, connectionState, { status: 'blocked' });
      return { drop: `Sticky Notes: ${String(error)} No prompt was sent. Use /sticky-auto off to send without automatic notes.` };
    }
    if (prepared.status === 'skip') return next(e);
    if (prepared.status !== 'ready') {
      await noteAutomaticStatus($, connectionState, prepared);
      return next(e);
    }
    await noteAutomaticStatus($, connectionState, { ...prepared, context: undefined, status: 'context_prepared' });
    // Call next exactly once, preserving text, origin, attachments and other hooks' context.
    const result = await next({ ...e, context: [...(e.context || []), prepared.context] });
    await noteAutomaticStatus($, connectionState, {
      conversationID: prepared.conversationID, bytes: prepared.bytes, noteCount: prepared.noteCount,
      status: result?.drop ? 'submission_dropped' : result?.context?.includes(prepared.context) ? 'context_accepted' : 'acceptance_unconfirmed',
    });
    return result;
  });

  on("command.run", { command: "sticky-disconnect" }, async $ => {
    try { await disconnect($, connectionState, "Sticky Notes disconnected."); }
    catch (error) { await $.ui.status(`Disconnected locally; final heartbeat failed: ${String(error)}`); }
    return {};
  });

  on("command.run", { command: "sticky-status" }, async $ => {
    const current = await identity($);
    await $.ui.status(connectionState.attached
      ? `Sticky Notes attached to ${connectionState.attached.sessionID} at ${connectionState.attached.directory}. Automatic ${connectionState.attached.automatic ? 'ON' : 'OFF'}. Last automatic delivery: ${connectionState.lastAutomatic?.status || 'not run'}. This is an explicit binding, not UI focus detection.`
      : `Sticky Notes not connected. Session: ${current.sessionID}; project: ${current.projectRoot}.`);
    return {};
  });

  // The installed 2.1.273 engine exposes the classic lifecycle event. The newer
  // session.end event is rejected by that engine before the plugin can load.
  on("classic.SessionEnd", async ($, e, next) => {
    try { await disconnect($, connectionState); }
    catch { /* The native app also expires abandoned heartbeats. */ }
    return next(e);
  });
}
