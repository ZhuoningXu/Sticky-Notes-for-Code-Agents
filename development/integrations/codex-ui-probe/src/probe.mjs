import { App } from "@modelcontextprotocol/ext-apps";
import {
  TEST_MARKER, appendTestMarker, capabilitySummary, canAppend, diagnostic,
} from "./protocol.mjs";

const el = (id) => document.getElementById(id);
const app = new App({ name: "Sticky Notes UI Probe", version: "0.1.0" }, {});
let connected = false;
let attempted = false;
let inFlight = false;
let stage = "initialized";
let lastResult = "";

el("marker").textContent = TEST_MARKER;

function facts() {
  return {
    host: app.getHostVersion(),
    capabilities: app.getHostCapabilities(),
    platform: app.getHostContext()?.platform,
  };
}

function refresh() {
  const { host, capabilities, platform } = facts();
  const summary = capabilitySummary(capabilities);
  el("host").textContent = connected
    ? `${host?.name ?? "Unknown"} ${host?.version ?? ""}` : "Not connected";
  el("platform").textContent = platform ?? "Unknown";
  el("message").textContent = connected ? String(summary.messageText) : "Unknown";
  el("extension").textContent = connected ? String(summary.openaiMessage) : "Unknown";
  el("extensions").textContent = summary.extensionNames.join(", ") || "None advertised";
  const supported = connected && canAppend(capabilities, platform);
  el("confirm").disabled = !supported || attempted;
  el("append").disabled = !supported || !el("confirm").checked || attempted || inFlight;
  el("save").disabled = !connected || !summary.serverTools || inFlight;
  if (lastResult) el("status").textContent = lastResult;
  else if (connected) el("status").textContent = supported
    ? "Required extension advertised. No draft test has run."
    : "Draft test disabled: required extension is unavailable.";
}

app.onhostcontextchanged = () => refresh();
app.onclose = () => {
  connected = false;
  lastResult = "Host disconnected. Reopen the probe before testing.";
  refresh();
};
app.onerror = () => {
  // Do not print host error text, which could contain conversation data.
  lastResult = "The host bridge reported an error. No automatic retry is made.";
  refresh();
};

el("confirm").addEventListener("change", refresh);
el("append").addEventListener("click", async (event) => {
  if (!event.isTrusted || el("append").disabled || attempted || !connected) return;
  attempted = true;
  inFlight = true;
  stage = "append-requested";
  lastResult = "Requesting one draft-only append…";
  refresh();
  try {
    const { capabilities, platform } = facts();
    const result = await appendTestMarker(app, capabilities, platform, true);
    if (result?.isError) {
      stage = "append-rejected";
      lastResult = "The host rejected the request. Inspect the draft before doing anything else.";
    } else {
      stage = "append-acknowledged";
      lastResult = "Host acknowledged. Inspect the intended draft and confirm no turn started.";
      el("verified").disabled = false;
    }
  } catch {
    stage = "append-uncertain";
    lastResult = "No confirmed result. Check the draft manually; this probe will not retry.";
  } finally {
    inFlight = false;
    refresh();
  }
});

el("verified").addEventListener("click", (event) => {
  if (!event.isTrusted || el("verified").disabled) return;
  stage = "manual-confirmed";
  lastResult = "User confirmed: marker remained in the intended draft and no turn started.";
  el("verified").disabled = true;
  refresh();
});

el("save").addEventListener("click", async (event) => {
  if (!event.isTrusted || el("save").disabled) return;
  inFlight = true;
  el("save-status").textContent = "Saving only the displayed capability summary…";
  refresh();
  try {
    const { host, capabilities, platform } = facts();
    const result = await app.callServerTool({
      name: "record_probe_diagnostic",
      arguments: { report: diagnostic(host, capabilities, platform, stage) },
    }, { timeout: 10000 });
    el("save-status").textContent = result?.isError
      ? "Diagnostic save failed. No conversation content was sent."
      : "Diagnostic summary saved locally.";
  } catch {
    el("save-status").textContent = "Diagnostic save unavailable. No automatic retry is made.";
  } finally {
    inFlight = false;
    refresh();
  }
});

async function connect() {
  try {
    await app.connect();
    connected = true;
    refresh();
  } catch {
    lastResult = "Could not initialize the host bridge. Draft testing is disabled.";
    refresh();
  }
}
void connect();
