// usage: node scripts/bridge-stills.mjs <outPrefix> <frame,frame,...> [scale] [--entry <file>] [--comp <id>] [--tmp <dir>] [--gl <mode>] [--browser <exe>]
// Bundles the project once and writes one JPEG per frame as <outPrefix><frame>.jpg (GPU via ANGLE by default).
//   --entry    src/index.ts, or a sandbox entry such as src/sandboxes/<name>/index.tsx
//   --comp     composition id (one Remotion project can hold several shorts)
//   --tmp      folder for the bundle copies of public/ that Remotion writes and never deletes: use a big drive
//   --gl       Chromium GL backend: angle (hardware), swangle (software), ...
//   --browser  Chrome executable; without it Remotion finds an installed Chrome or downloads a headless shell
// Flags work from cmd.exe, PowerShell and bash. The same options read BRIDGE_ENTRY, BRIDGE_COMP, REMOTION_TMP,
// REMOTION_GL and REMOTION_BROWSER; a flag wins over its env var.
import fs from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";

const FLAGS = { "--entry": "BRIDGE_ENTRY", "--comp": "BRIDGE_COMP", "--tmp": "REMOTION_TMP", "--gl": "REMOTION_GL", "--browser": "REMOTION_BROWSER" };
const USAGE = "usage: node scripts/bridge-stills.mjs <outPrefix> <frame,frame,...> [scale] [--entry file] [--comp id] [--tmp dir] [--gl mode] [--browser exe]";
const positional = [], flags = {};
const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i++) {
  if (!Object.hasOwn(FLAGS, argv[i])) { positional.push(argv[i]); continue; }
  if (i + 1 >= argv.length) { console.error(`${argv[i]} needs a value\n${USAGE}`); process.exit(1); }
  flags[FLAGS[argv[i]]] = argv[++i];
}
const opt = (name, d) => flags[name] || process.env[name] || d;
const [prefix, frames, scale = "0.5"] = positional;
if (!prefix || !frames) { console.error(USAGE); process.exit(1); }
const list = frames.split(",").map(Number);
if (list.some((f) => !Number.isInteger(f) || f < 0)) { console.error(`frames must be whole frame numbers: ${frames}`); process.exit(1); }
// every bundle copies public/ into the OS temp folder and never deletes it: keep those copies on a big drive
const tmp = opt("REMOTION_TMP", "");
if (tmp) { fs.mkdirSync(tmp, { recursive: true }); process.env.TEMP = process.env.TMP = process.env.TMPDIR = tmp; }
const browserExecutable = opt("REMOTION_BROWSER", "");
const chromiumOptions = { gl: opt("REMOTION_GL", "angle") };
const serveUrl = await bundle({ entryPoint: path.resolve(opt("BRIDGE_ENTRY", "src/index.ts")), publicDir: path.resolve("public") });
const composition = await selectComposition({ serveUrl, id: opt("BRIDGE_COMP", "BridgeShort"), ...(browserExecutable && { browserExecutable }), chromiumOptions });
const onBrowserLog = (l) => { if (l.type === "error" || l.type === "warning") console.log(`[${l.type}]`, l.text.slice(0, 300)); };
fs.mkdirSync(path.dirname(path.resolve(`${prefix}${list[0]}.jpg`)), { recursive: true });
for (const f of list) {
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, frame: f, output: `${prefix}${f}.jpg`, imageFormat: "jpeg", jpegQuality: 88, scale: Number(scale),
    ...(browserExecutable && { browserExecutable }), chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog });
  console.log("still", f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
