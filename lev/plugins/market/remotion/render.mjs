// Kaipai's Remotion renderer (market plugin "remotion"). Remotion itself (https://www.remotion.dev, Remotion
// License: free for individuals and companies of up to 3 people) is installed into the plugin folder on demand;
// this file ships with Kaipai and finds it there.
//
//   node render.mjs --root <plugin folder> --setup   install the pinned packages + the headless browser
//   node render.mjs --root <plugin folder>           render one job; the job is JSON on stdin:
//     {"template": "title" | "/abs/path/My.tsx", "props": {...}, "width", "height", "fps", "frames",
//      "transparent": false, "out": "/abs/out.mp4|.webm|.png", "still": null | frame number, "concurrency": 1}
//   progress goes to stderr ("progress 42"), the last stdout line is {"ok": true, "out": ...} or {"ok": false, "error"}.
//
// Every template (built-in in ./templates, or the agent's own .tsx in the project's .lev/motion/) is bundled
// once and kept in <plugin folder>/.cache/ until its source changes.
//
// Props that are image or 3D model files in the project's media/ ("media/logo.svg", "media/shoe.glb") reach the
// component as data: URLs.
// Every component gets the theme named in props.theme (themes.json next to this file; default its "default") as
// __theme: {name, dark, bg, surface, ink, accent, font …}, so built-in, library and the agent's own templates share
// one look.
// A component whose source mentions __glyphs also gets the outlines of every character in its string props,
// taken from a Chinese-capable font on this computer (for 3D text): __glyphs = {char: {d: SVG path, a: advance}}
// in em units with y pointing up, __font = {name, missing: [chars the font has no glyph for]}.

import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import fs from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const VERSION = "4.0.549";
const PACKAGES = {
  remotion: VERSION,
  "@remotion/bundler": VERSION,
  "@remotion/renderer": VERSION,
  "@remotion/three": VERSION,
  react: "19.3.1",
  "react-dom": "19.3.1",
  three: "0.187.0",
  "@react-three/fiber": "9.8.2",
  fontkit: "2.0.4",
};
// WebGL (three.js) needs a GL backend: the GPU through ANGLE on a Mac or a Windows PC; software (SwiftShader) on
// Linux, where Kaipai mostly runs on servers without a GPU. KAIPAI_GL overrides it (e.g. "angle-egl" on a Linux PC).
const GL = process.env.KAIPAI_GL || (process.platform === "linux" ? "swangle" : "angle");
const MAX_IMAGE = 5 * 1024 * 1024;
const MAX_MODEL = 20 * 1024 * 1024; // .glb: the props are handed to every browser tab, so keep them modest
// how long the browser may take to start and to load a frame: a busy machine needs more than Remotion's 30 s
const TIMEOUT = 120000;

const args = process.argv.slice(2);
const rootAt = args.indexOf("--root");
const ROOT = path.resolve(rootAt >= 0 ? args[rootAt + 1] : process.cwd());
const PROJECT = process.cwd(); // 开拍 starts a render in the project folder
// Remotion keeps its headless browser in <current folder>/.remotion: always the plugin folder, never the project
process.chdir(ROOT);

function say(line) {
  process.stdout.write(JSON.stringify(line) + "\n");
}

function writePackages() {
  fs.writeFileSync(
    path.join(ROOT, "package.json"),
    JSON.stringify({ private: true, description: "Remotion for Kaipai (installed by the plugin market)", dependencies: PACKAGES }, null, 2),
  );
}

function npmInstall(stdio) {
  const r = spawnSync("npm", ["install", "--no-audit", "--no-fund", "--loglevel=error"], {
    cwd: ROOT,
    stdio,
    shell: process.platform === "win32",
  });
  if (r.status !== 0) throw new Error(`npm install failed (${r.status ?? r.error})`);
}

// an install made by an older Kaipai lacks the packages added since (e.g. the 3D ones): add them once
function ensurePackages() {
  let have = {};
  try {
    have = JSON.parse(fs.readFileSync(path.join(ROOT, "package.json"), "utf8")).dependencies || {};
  } catch {}
  const missing = Object.keys(PACKAGES).filter(
    (k) => have[k] !== PACKAGES[k] || !fs.existsSync(path.join(ROOT, "node_modules", k, "package.json")),
  );
  if (!missing.length) return;
  process.stderr.write(`Installing ${missing.join(", ")} for Remotion …\n`);
  writePackages();
  npmInstall(["ignore", 2, 2]); // npm's output goes to stderr: stdout is for the result line
}

function setup() {
  writePackages();
  console.log(`Installing Remotion ${VERSION} with its 3D packages (about 260 MB) …`);
  npmInstall("inherit");
  const req = createRequire(path.join(ROOT, "package.json"));
  const { ensureBrowser } = req("@remotion/renderer");
  console.log("Getting the headless browser Remotion renders with …");
  return ensureBrowser({ logLevel: "info" }).then(() => {
    console.log("Remotion is ready.");
    console.log("Remotion License: free for individuals and companies of up to 3 people; larger companies need a company license (https://www.remotion.dev/license).");
  });
}

function sha(...parts) {
  const h = createHash("sha256");
  for (const p of parts) h.update(String(p)).update("\0");
  return h.digest("hex").slice(0, 16);
}

async function bundleFor(templateFile) {
  const { bundle } = createRequire(path.join(ROOT, "package.json"))("@remotion/bundler");
  const dir = path.join(HERE, "templates");
  const common = fs.readdirSync(dir).filter((f) => f.startsWith("common")).sort()
    .map((f) => fs.readFileSync(path.join(dir, f), "utf8"));
  const key = sha(VERSION, ...Object.values(PACKAGES), templateFile, fs.readFileSync(templateFile, "utf8"), ...common);
  const cache = path.join(ROOT, ".cache");
  const outDir = path.join(cache, `bundle-${key}`);
  if (fs.existsSync(path.join(outDir, "index.html"))) return outDir;
  fs.mkdirSync(cache, { recursive: true });
  const entry = path.join(cache, `entry-${key}.tsx`);
  fs.writeFileSync(
    entry,
    `import React from "react";
import { Composition, registerRoot } from "remotion";
import Template from ${JSON.stringify(templateFile.split(path.sep).join("/"))};
const Root = () => (
  <Composition id="motion" component={Template as any} width={1920} height={1080} fps={30} durationInFrames={90}
    calculateMetadata={({ props }: any) => ({ width: props.__w, height: props.__h, fps: props.__fps, durationInFrames: props.__frames })} />
);
registerRoot(Root);
`,
  );
  const tmpOut = `${outDir}.tmp-${process.pid}`;
  await bundle({
    entryPoint: entry,
    outDir: tmpOut,
    // templates live outside the plugin folder: let them find remotion / react in it
    webpackOverride: (c) => ({
      ...c,
      resolve: { ...c.resolve, modules: [path.join(ROOT, "node_modules"), "node_modules"] },
    }),
  });
  fs.rmSync(outDir, { recursive: true, force: true });
  fs.renameSync(tmpOut, outDir);
  // keep the cache small: drop bundles not used for 30 days
  for (const name of fs.readdirSync(cache)) {
    const p = path.join(cache, name);
    try {
      if (Date.now() - fs.statSync(p).mtimeMs > 30 * 86400e3) fs.rmSync(p, { recursive: true, force: true });
    } catch {}
  }
  return outDir;
}

// the theme for props.theme: its tokens and its name
function theme(name) {
  const all = JSON.parse(fs.readFileSync(path.join(HERE, "themes.json"), "utf8"));
  const want = typeof name === "string" && name.trim() ? name.trim().toLowerCase() : all.default;
  const th = all.themes[want];
  if (!th) throw new Error(`No theme "${name}"; the themes are ${Object.keys(all.themes).join(", ")}`);
  return { name: want, ...th.tokens };
}

const IMAGE = /^media\/.+\.(svg|png|jpe?g|webp|gif|glb)$/i;
const MIME = {
  svg: "image/svg+xml", png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp", gif: "image/gif",
  glb: "model/gltf-binary",
};

// image and model files from the project's media/ go into the props as data: URLs (the browser can't read the project)
function inlineImages(props) {
  const out = {};
  const media = path.resolve(PROJECT, "media") + path.sep;
  for (const [k, v] of Object.entries(props)) {
    if (typeof v !== "string" || !IMAGE.test(v.trim())) {
      out[k] = v;
      continue;
    }
    const file = path.resolve(PROJECT, v.trim());
    const st = file.startsWith(media) ? fs.statSync(file, { throwIfNoEntry: false }) : null;
    if (!st?.isFile()) throw new Error(`props.${k}: there is no file ${v.trim()} in the project`);
    const model = /\.glb$/i.test(file);
    if (st.size > (model ? MAX_MODEL : MAX_IMAGE)) {
      throw new Error(`props.${k}: ${v.trim()} is ${(st.size / 1048576).toFixed(1)} MB; ` +
                      (model ? "3D models for motion must be at most 20 MB" : "images for motion must be at most 5 MB"));
    }
    out[k] = `data:${MIME[path.extname(file).slice(1).toLowerCase()]};base64,${fs.readFileSync(file).toString("base64")}`;
  }
  return out;
}

function fcMatch(pattern) {
  const r = spawnSync("fc-match", ["-f", "%{file}|%{index}", pattern], { encoding: "utf8" });
  const [file, index] = (r.stdout || "").split("|");
  return file ? { file, index: Number(index) || 0 } : null;
}

// fonts with Chinese, English and digits that are already on the computer, best first
function fontCandidates(serif) {
  if (process.platform === "linux") {
    const names = serif ? ["Noto Serif CJK SC", "Source Han Serif SC", "serif:lang=zh-cn"] : ["Noto Sans CJK SC", "Source Han Sans SC", "sans-serif:lang=zh-cn"];
    return names.map((n) => () => fcMatch(`${n}:style=Bold`));
  }
  const files = process.platform === "darwin"
    ? [...(serif ? ["/System/Library/Fonts/Supplemental/Songti.ttc", "/Library/Fonts/Songti.ttc"] : []),
       "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc"]
    : [...(serif ? ["simsun.ttc"] : []), "msyhbd.ttc", "msyh.ttc", "simhei.ttf"]
        .map((f) => path.join(process.env.WINDIR || "C:\\Windows", "Fonts", f));
  return files.map((file) => () => ({ file, index: null }));
}

function openFont(fontkit, { file, index }) {
  const f = fontkit.openSync(file);
  if (!f.fonts) return f;
  if (index !== null && f.fonts[index]) return f.fonts[index];
  for (const re of [/SC-(Semibold|Bold|Medium)/, /GB-W6/, /SC|GB/, /YaHei/i]) {
    const hit = f.fonts.find((x) => re.test(x.postscriptName || ""));
    if (hit) return hit;
  }
  return f.fonts[0];
}

// outlines of every character in the string props, for components that extrude text in 3D
function glyphs(props) {
  const chars = new Set();
  const walk = (v) => {
    if (typeof v === "string" && !v.startsWith("data:")) for (const ch of v) chars.add(ch);
    else if (Array.isArray(v)) v.forEach(walk);
  };
  for (const [k, v] of Object.entries(props)) if (!k.startsWith("__")) walk(v);
  const fontkit = createRequire(path.join(ROOT, "package.json"))("fontkit");
  let font = null;
  for (const find of fontCandidates(props.font === "serif")) {
    try {
      const c = find();
      if (c && fs.existsSync(c.file)) font = openFont(fontkit, c);
    } catch {}
    if (font) break;
  }
  if (!font) throw new Error("No font with Chinese characters was found on this computer for 3D text");
  const s = 1 / font.unitsPerEm;
  const out = {};
  const missing = [];
  for (const ch of chars) {
    const cp = ch.codePointAt(0);
    if (/\s/.test(ch)) {
      out[ch] = { d: "", a: ch === " " ? 0.3 : 1 };
    } else if (!font.hasGlyphForCodePoint(cp)) {
      missing.push(ch);
    } else {
      const g = font.glyphForCodePoint(cp);
      const d = g.path.toSVG().replace(/-?\d*\.?\d+(e-?\d+)?/g, (n) => String(Math.round(Number(n) * s * 1e4) / 1e4));
      out[ch] = { d, a: Math.round(g.advanceWidth * s * 1e4) / 1e4 };
    }
  }
  return { __glyphs: out, __font: { name: font.fullName || font.postscriptName || "", missing } };
}

async function render(job) {
  ensurePackages();
  const req = createRequire(path.join(ROOT, "package.json"));
  const { selectComposition, renderMedia, renderStill } = req("@remotion/renderer");
  const t = String(job.template || "");
  const templateFile = /^[a-z0-9-]+$/.test(t) ? path.join(HERE, "templates", `${t}.tsx`) : path.resolve(t);
  if (!fs.existsSync(templateFile)) throw new Error(`No template ${t}`);
  const props = inlineImages(job.props || {});
  const look = theme(job.props?.theme); // before bundling: a wrong name fails at once
  const wantsGlyphs = fs.readFileSync(templateFile, "utf8").includes("__glyphs");
  const serveUrl = await bundleFor(templateFile);
  fs.utimesSync(serveUrl, new Date(), new Date());
  const inputProps = {
    ...props,
    ...(wantsGlyphs ? glyphs(job.props || {}) : {}),
    __w: job.width,
    __h: job.height,
    __fps: job.fps || 30,
    __frames: Math.max(1, job.frames | 0),
    __transparent: !!job.transparent,
    __theme: look,
  };
  const chromiumOptions = { gl: GL };
  const composition = await selectComposition({
    serveUrl, id: "motion", inputProps, chromiumOptions, timeoutInMilliseconds: TIMEOUT, logLevel: "error",
  });
  if (job.still !== undefined && job.still !== null) {
    await renderStill({
      serveUrl, composition, inputProps, chromiumOptions, timeoutInMilliseconds: TIMEOUT, output: job.out,
      imageFormat: "png", logLevel: "error",
      frame: Math.min(Math.max(0, job.still | 0), composition.durationInFrames - 1),
    });
    return;
  }
  let shown = -1;
  await renderMedia({
    serveUrl,
    composition,
    inputProps,
    chromiumOptions,
    timeoutInMilliseconds: TIMEOUT,
    outputLocation: job.out,
    codec: job.transparent ? "vp9" : "h264",
    imageFormat: job.transparent ? "png" : "jpeg",
    pixelFormat: job.transparent ? "yuva420p" : "yuv420p",
    muted: true,
    concurrency: Math.max(1, Math.min(job.concurrency || 1, os.cpus().length)),
    logLevel: "error",
    onProgress: ({ progress }) => {
      const p = Math.floor(progress * 100);
      if (p >= shown + 10) {
        shown = p;
        process.stderr.write(`progress ${p}\n`);
      }
    },
  });
}

try {
  if (args.includes("--setup")) {
    await setup();
  } else {
    const job = JSON.parse(fs.readFileSync(0, "utf8"));
    await render(job);
    say({ ok: true, out: job.out });
  }
} catch (e) {
  if (args.includes("--setup")) {
    console.error(String(e?.stack || e));
    process.exit(1);
  }
  say({ ok: false, error: String(e?.message || e).slice(0, 2000) });
  process.exit(1);
}
