export const TEST_MARKER = "[Sticky Notes probe: draft insertion test. Do not send.]";

function record(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

export function capabilitySummary(capabilities) {
  const caps = record(capabilities) ? capabilities : {};
  const experimental = record(caps.experimental) ? caps.experimental : {};
  return {
    messageText: record(caps.message) && record(caps.message.text),
    openaiMessage: Object.hasOwn(experimental, "openai/message")
      && record(experimental["openai/message"]),
    serverTools: record(caps.serverTools),
    extensionNames: Object.keys(experimental)
      .filter((name) => /^[A-Za-z0-9_/-]{1,100}$/.test(name)).sort().slice(0, 32),
  };
}

export function normalizedPlatform(platform) {
  if (platform === "desktop" || platform === "web") return platform;
  if (["mobile", "ios", "android", "iOS", "Android"].includes(platform)) return "mobile";
  return "unknown";
}

export function canAppend(capabilities, platform) {
  const summary = capabilitySummary(capabilities);
  const knownPlatform = normalizedPlatform(platform);
  // Only these platforms implement the documented send:false extension.
  return summary.messageText && summary.openaiMessage
    && (knownPlatform === "desktop" || knownPlatform === "web");
}

export function draftOnlyParams() {
  return {
    role: "user",
    content: [{ type: "text", text: TEST_MARKER }],
    _meta: { "openai/message": { target: "active", send: false } },
  };
}

export async function appendTestMarker(app, capabilities, platform, userInitiated) {
  if (userInitiated !== true) throw new Error("A user click is required.");
  if (!canAppend(capabilities, platform)) {
    throw new Error("The host did not advertise the required draft extension.");
  }
  // The host defaults to send:true when this flag is missing.
  return app.sendMessage(draftOnlyParams(), { timeout: 10000 });
}

export function diagnostic(host, capabilities, platform, stage) {
  const summary = capabilitySummary(capabilities);
  const label = (value) => typeof value === "string"
    ? value.replace(/[\r\n\t]/g, " ").slice(0, 128) : "unknown";
  return {
    host_name: label(host?.name),
    host_version: label(host?.version),
    platform: normalizedPlatform(platform),
    message_text: summary.messageText,
    openai_message: summary.openaiMessage,
    server_tools: summary.serverTools,
    extension_names: summary.extensionNames,
    stage,
  };
}
