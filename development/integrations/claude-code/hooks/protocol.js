// Pure protocol helpers. The mod runtime has Web APIs, but no Node APIs.
export const HOST = "Claude Code";
export const SCHEMA_VERSION = 1;
export const COMMAND_TTL_SECONDS = 15;
export const HEARTBEAT_SECONDS = 2;
export const SESSION_FRESHNESS_SECONDS = 10;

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
