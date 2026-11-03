import { build } from "esbuild";
import { readFile, mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";

const root = path.dirname(fileURLToPath(import.meta.url));
const result = await build({
  entryPoints: [path.join(root, "src/probe.mjs")],
  bundle: true,
  write: false,
  platform: "browser",
  format: "iife",
  target: "es2022",
  minify: true,
  legalComments: "eof",
});
const template = await readFile(path.join(root, "src/probe.html"), "utf8");
const script = result.outputFiles[0].text.replace(/<\/script/gi, "<\\/script");
const html = template.replace("/*__PROBE_BUNDLE__*/", () => script);
await mkdir(path.join(root, "dist"), { recursive: true });
await writeFile(path.join(root, "dist/probe.html"), html);
console.log(`Built ${path.join(root, "dist/probe.html")} (${Buffer.byteLength(html)} bytes)`);
