import {
  HOST, SCHEMA_VERSION, HEARTBEAT_SECONDS, bridgePath, sessionKey,
  validRequestID, commandError, bindingError, draftDecision, makeResult,
} from "./protocol.js";

// All I/O uses Claude's documented mods API. No Node imports, HTTP server,
// clipboard, key simulation, host-private files, or model calls are used.
export function register(on, options = {}) {
  let attached = null;
  let polling = false;
  let generation = 0;
  let lastError = "";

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
      canInsertDraft: isAttached, attached: isAttached, updatedAt: await seconds($),
    });
  }

  async function disconnect($, reason) {
    const old = attached;
    attached = null;
    generation += 1;
    if (old) await publish($, old, false);
    if (reason) await $.ui.status(reason);
  }

  async function deliverResult($, connection, result) {
    await writeJSON($, `${connection.directory}/results/${result.requestID}.json`, result);
  }

  async function processCommand($, connection, mine) {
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
    if (!attached || mine !== generation || attached.sessionID !== connection.sessionID ||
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
      if (!attached || mine !== generation || await $.session.id() !== connection.sessionID ||
          await seconds($) >= command.expiresAt) {
        await finish(false, "The Insert request is no longer attached to a live session or has expired.");
        return;
      }
      // Recheck the native gate just before editing. Selecting another local
      // note group never implicitly redirects this request to another session.
      const latestState = await readJSON($, `${connection.directory}/state.json`);
      error = bindingError(latestState, command);
      if (error) { await finish(false, error); return; }
      if (!attached || mine !== generation || await $.session.id() !== connection.sessionID ||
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

  async function tick($) {
    if (polling || !attached) return;
    polling = true;
    const connection = attached;
    const mine = generation;
    try {
      const current = await identity($);
      if (current.sessionID !== connection.sessionID || current.projectRoot !== connection.projectRoot) {
        await disconnect($, "Sticky Notes disconnected: this session or project changed. Run /sticky-connect again.");
        return;
      }
      await publish($, connection, true);
      await processCommand($, connection, mine);
      lastError = "";
    } catch (error) {
      const message = String(error);
      if (lastError !== message) await $.ui.status(`Sticky Notes bridge error: ${message}`);
      lastError = message;
      // A failed heartbeat becomes stale in the native app after 10 seconds.
    } finally {
      polling = false;
    }
  }

  on("session.start", async ($, e, next) => {
    $.clock.every(HEARTBEAT_SECONDS * 1000, () => tick($));
    // Commands are explicit user actions and may run without a model turn.
    for (const spec of [
      { name: "sticky-connect", description: "Connect this session to the native Sticky Notes app", argumentHint: "[absolute bridge directory]", immediate: true },
      { name: "sticky-disconnect", description: "Disconnect this session from Sticky Notes", immediate: true },
      { name: "sticky-status", description: "Show this session's explicit Sticky Notes connection", immediate: true },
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
      if (!surfaces.some(surface => ["terminal", "desktop", "vscode"].includes(surface))) {
        throw new Error("This session has no supported interactive composer.");
      }
      if (attached) await disconnect($);
      const connection = { ...await identity($), directory };
      await publish($, connection, true);
      attached = connection;
      generation += 1;
      await $.ui.toast("Sticky Notes connected. Select this session in the native app.");
      await $.ui.status(`Sticky Notes connected: ${connection.title}`);
    } catch (error) {
      await $.ui.status(`Sticky Notes could not connect: ${String(error)}`);
    }
    return {};
  });

  on("command.run", { command: "sticky-disconnect" }, async $ => {
    try { await disconnect($, "Sticky Notes disconnected."); }
    catch (error) { await $.ui.status(`Disconnected locally; final heartbeat failed: ${String(error)}`); }
    return {};
  });

  on("command.run", { command: "sticky-status" }, async $ => {
    const current = await identity($);
    await $.ui.status(attached
      ? `Sticky Notes attached to ${attached.sessionID} at ${attached.directory}. This is an explicit binding, not UI focus detection.`
      : `Sticky Notes not connected. Session: ${current.sessionID}; project: ${current.projectRoot}.`);
    return {};
  });

  on("session.end", async ($, e, next) => {
    try { await disconnect($); }
    catch { /* The native app also expires abandoned heartbeats. */ }
    return next(e);
  });
}
