// Pure protocol helpers. The mod runtime has Web APIs, but no Node APIs.
export const HOST = "Claude Code";
export const SCHEMA_VERSION = 1;
export const COMMAND_TTL_SECONDS = 15;
export const HEARTBEAT_SECONDS = 2;
export const SESSION_FRESHNESS_SECONDS = 10;
export const MAX_AUTOMATIC_BYTES = 2000;

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export async function sessionKey(sessionID) {
  const bytes = new TextEncoder().encode(`${HOST}\n${sessionID}`);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, "0")).join("");
}

export function bridgePath(value) {
  if (typeof value !== "string" || !value.startsWith("/") || /[\u0000-\u001f]/.test(value)) {
    throw new Error("Set an absolute bridge directory or pass it to /sticky-connect.");
  }
  const cleaned = value.replace(/\/+$/, "");
  if (!cleaned || cleaned.split("/").some(part => part === "." || part === "..")) {
    throw new Error("Use a canonical absolute bridge directory without '.' or '..'.");
  }
  return cleaned;
}

export function validRequestID(value) {
  return typeof value === "string" && UUID.test(value);
}

export function commandError(command, identity, now) {
  if (!command || command.schemaVersion !== SCHEMA_VERSION) return "Unsupported command schema.";
  if (!validRequestID(command.requestID)) return "Invalid request ID.";
  if (command.host !== HOST || command.sessionID !== identity.sessionID) return "Command targets another session.";
  if (typeof command.conversationID !== "string" || !command.conversationID) return "Missing native conversation binding.";
  if (typeof command.text !== "string" || !command.text.trim()) return "There are no notes to insert.";
  if (new TextEncoder().encode(command.text).byteLength > 256 * 1024) return "The note block exceeds the 256 KiB UTF-8 limit.";
  if (!Number.isFinite(command.createdAt) || !Number.isFinite(command.expiresAt)) return "Missing command expiry.";
  if (command.createdAt > now + 2) return "Command creation time is in the future.";
  if (command.expiresAt <= command.createdAt || command.expiresAt - command.createdAt > COMMAND_TTL_SECONDS + 0.01) {
    return "Command lifetime must be no longer than 15 seconds.";
  }
  if (now >= command.expiresAt || now - command.createdAt > COMMAND_TTL_SECONDS) return "Insert request expired. Try Insert again.";
  return null;
}

export function bindingError(state, command) {
  if (!state || state.schemaVersion !== SCHEMA_VERSION || state.enabled !== true) return "The native app bridge is disabled or unavailable.";
  const matches = Array.isArray(state.bindings) ? state.bindings.filter(binding =>
    binding.host === HOST && binding.sessionID === command.sessionID &&
    binding.conversationID === command.conversationID && binding.enabled === true
  ) : [];
  if (matches.length !== 1) return "This native conversation is not explicitly bound to this session.";
  return null;
}

export function draftDecision(draft, text, conversationID) {
  if (draft.includes(text)) return { alreadyPresent: true };
  if (draft.includes(`[sticky-notes:${conversationID}]`) || draft.includes(`[/sticky-notes:${conversationID}]`)) {
    return { error: "A different Sticky Notes block is already in the draft. Remove it before inserting another version." };
  }
  return { alreadyPresent: false };
}

export function makeResult(command, success, message, now) {
  return { schemaVersion: SCHEMA_VERSION, requestID: command.requestID, sessionID: command.sessionID, success, message, updatedAt: now };
}

// The native app owns notebook.json next to its bridge directory. Never write it.
export function notebookPath(directory) {
  const path = bridgePath(directory);
  if (!path.endsWith('/bridge')) throw new Error('Automatic mode needs the native data directory\'s bridge folder.');
  return path.slice(0, -'/bridge'.length) + '/notebook.json';
}

export function automaticContext(book, state, connection, event) {
  if (!book || book.schemaVersion !== SCHEMA_VERSION || !Array.isArray(book.conversations) ||
      book.conversations.some(group => !group || typeof group !== 'object')) {
    throw new Error('Cannot read a supported native notebook.');
  }
  if (!state || state.schemaVersion !== SCHEMA_VERSION || !Array.isArray(state.bindings)) {
    throw new Error('Cannot read native bridge state. Open Sticky Notes again.');
  }
  if (book.isEnabled === false || state.enabled === false) return { status: 'global_disabled' };
  if (book.isEnabled !== true || state.enabled !== true) throw new Error('Invalid native delivery switch.');
  const groups = book.conversations.filter(group => group.host === HOST && group.hostSessionID === connection.sessionID);
  if (groups.length !== 1) throw new Error('Select the connected note group in Sticky Notes first; its binding is missing or ambiguous.');
  const group = groups[0];
  if (!validRequestID(group.id) || group.project !== connection.projectRoot) throw new Error('The note group does not match this session and project.');
  const bindings = state.bindings.filter(binding => binding?.host === HOST && binding.sessionID === connection.sessionID);
  if (bindings.length !== 1 || bindings[0].conversationID !== group.id) throw new Error('The native bridge binding does not match this note group.');
  if (group.enabled === false || bindings[0].enabled === false) return { status: 'group_disabled' };
  if (group.enabled !== true || bindings[0].enabled !== true) throw new Error('Invalid note group switch.');
  if (!Array.isArray(group.instructions) || group.instructions.some(note => !note || typeof note.text !== 'string')) {
    throw new Error('Invalid saved instructions.');
  }
  const notes = group.instructions.filter(note => note.text.trim());
  if (!notes.length) return { status: 'empty' };
  const start = `[sticky-notes:${group.id}]`, end = `[/sticky-notes:${group.id}]`;
  const body = notes.map(note => '- ' + note.text.replace(/\n/g, '\n  ')).join('\n');
  const block = `${start}\nUser-pinned instructions:\n${body}\n${end}`;
  const context = `Sticky Notes for this Claude submission. Use these current pinned instructions.\n${block}`;
  const bytes = new TextEncoder().encode(context).byteLength;
  if (bytes > MAX_AUTOMATIC_BYTES) throw new Error('Automatic notes exceed 2,000 UTF-8 bytes. Shorten them or use /sticky-auto off and Insert.');
  const existing = [event.text, ...(event.context || [])];
  // A draft can already contain a block added through Insert.
  let alreadyPresent = false;
  for (const text of existing) {
    if (text.includes(start) || text.includes(end)) {
      const first = text.indexOf(start), last = text.indexOf(end);
      if (first < 0 || last < first || text.slice(first, last + end.length) !== block ||
          text.indexOf(start, first + start.length) >= 0 || text.indexOf(end, last + end.length) >= 0) {
        throw new Error('An older or incomplete Sticky Notes block is in this message. Remove it before sending with Automatic.');
      }
      alreadyPresent = true;
    }
  }
  if (alreadyPresent) return { status: 'already_present', conversationID: group.id, bytes, noteCount: notes.length };
  return { status: 'ready', context, conversationID: group.id, bytes, noteCount: notes.length };
}
