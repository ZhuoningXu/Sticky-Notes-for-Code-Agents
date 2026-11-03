import test from "node:test";
import assert from "node:assert/strict";
import { App, LATEST_PROTOCOL_VERSION } from "@modelcontextprotocol/ext-apps";
import {
  TEST_MARKER, appendTestMarker, canAppend, diagnostic, draftOnlyParams,
} from "../src/protocol.mjs";

const supported = {
  message: { text: {} },
  serverTools: {},
  experimental: { "openai/message": {} },
};

test("missing, false, and malformed capabilities never permit a draft call", async () => {
  let calls = 0;
  const app = { sendMessage: async () => { calls++; } };
  for (const caps of [undefined, {}, { message: { text: {} } },
    { ...supported, experimental: { "openai/message": false } },
    { ...supported, message: {} }]) {
    assert.equal(canAppend(caps, "desktop"), false);
    await assert.rejects(appendTestMarker(app, caps, "desktop", true));
  }
  assert.equal(calls, 0);
});

test("mobile, unknown platforms, and calls without a user action are rejected", async () => {
  let calls = 0;
  const app = { sendMessage: async () => { calls++; } };
  for (const platform of ["mobile", "unknown", undefined, "", "unexpected"]) {
    assert.equal(canAppend(supported, platform), false);
    await assert.rejects(appendTestMarker(app, supported, platform, true));
  }
  assert.equal(canAppend(supported, "desktop"), true);
  assert.equal(canAppend(supported, "web"), true);
  await assert.rejects(appendTestMarker(app, supported, "desktop", false));
  assert.equal(calls, 0);
});

test("the only message shape explicitly appends a fixed marker without sending", async () => {
  const calls = [];
  const app = { sendMessage: async (...args) => { calls.push(args); return {}; } };
  await appendTestMarker(app, supported, "desktop", true);
  assert.equal(calls.length, 1);
  assert.deepEqual(calls[0][0], {
    role: "user", content: [{ type: "text", text: TEST_MARKER }],
    _meta: { "openai/message": { target: "active", send: false } },
  });
  assert.equal(draftOnlyParams()._meta["openai/message"].send, false);
});

test("diagnostics exclude arbitrary host and capability content", () => {
  const report = diagnostic(
    { name: "Example\nHost", version: "1", conversation: "private" },
    { ...supported, private: "draft text", experimental: {
      "openai/message": { secret: "chat text" }, "bad name": "private",
    } }, "desktop", "initialized",
  );
  assert.equal(report.host_name, "Example Host");
  assert.deepEqual(report.extension_names, ["openai/message"]);
  assert.equal(JSON.stringify(report).includes("private"), false);
  assert.equal(JSON.stringify(report).includes("chat text"), false);
});

test("official App SDK preserves send:false metadata on the actual wire", async () => {
  const sent = [];
  const transport = {
    async start() {},
    async close() { this.onclose?.(); },
    async send(message) {
      sent.push(structuredClone(message));
      if (message.id === undefined) return;
      const result = message.method === "ui/initialize" ? {
        protocolVersion: LATEST_PROTOCOL_VERSION,
        hostInfo: { name: "Test Host", version: "test-only" },
        hostCapabilities: supported,
        hostContext: { platform: "desktop" },
      } : {};
      queueMicrotask(() => this.onmessage?.({ jsonrpc: "2.0", id: message.id, result }));
    },
  };
  const app = new App({ name: "Probe test", version: "test" }, {}, { autoResize: false });
  try {
    await app.connect(transport, { timeout: 1000 });
    assert.equal(sent.some((message) => message.method === "ui/message"), false);
    await appendTestMarker(app, app.getHostCapabilities(), "desktop", true);
    const messages = sent.filter((message) => message.method === "ui/message");
    assert.equal(messages.length, 1);
    assert.equal(messages[0].params._meta["openai/message"].send, false);
    assert.equal(messages[0].params._meta["openai/message"].target, "active");
  } finally {
    await app.close();
  }
});
