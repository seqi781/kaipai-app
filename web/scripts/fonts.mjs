#!/usr/bin/env node
// Builds the web fonts into public/fonts/ (committed, so deploys need no network):
// - ZCOOL QingKe HuangYou (display headings): only the characters used in src/
// - Barlow Condensed 500/700 (numbers, timecode): Latin subset
// Both are SIL Open Font License 1.1 (github.com/google/fonts). After changing UI text: npm run fonts
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import subsetFont from "subset-font";

const web = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const cacheDir = path.join(web, ".cache/fonts");
const outDir = path.join(web, "public/fonts");
const SRC = "https://github.com/google/fonts/raw/main/ofl";
const FONTS = {
  zcool: `${SRC}/zcoolqingkehuangyou/ZCOOLQingKeHuangYou-Regular.ttf`,
  barlow500: `${SRC}/barlowcondensed/BarlowCondensed-Medium.ttf`,
  barlow700: `${SRC}/barlowcondensed/BarlowCondensed-Bold.ttf`,
};

async function fetchFont(url) {
  const file = path.join(cacheDir, path.basename(url));
  if (!fs.existsSync(file)) {
    fs.mkdirSync(cacheDir, { recursive: true });
    const res = await fetch(url);
    if (!res.ok) throw new Error(`download failed: ${url} (HTTP ${res.status})`);
    fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
  }
  return fs.readFileSync(file);
}

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if ([".tsx", ".ts", ".json"].includes(path.extname(e.name))) out.push(p);
  }
  return out;
}

const ascii = Array.from({ length: 95 }, (_, i) => String.fromCharCode(32 + i)).join("");
const texts = [ascii, "，。、：；！？“”‘’（）《》「」·—…↓→开拍"];
for (const f of walk(path.join(web, "src"))) texts.push(fs.readFileSync(f, "utf8"));
const chars = [...new Set(texts.join(""))].filter((c) => /[　-〿㐀-鿿＀-￯ -⁯ -~]/.test(c)).join("");

fs.mkdirSync(outDir, { recursive: true });
const zcool = await subsetFont(await fetchFont(FONTS.zcool), chars, { targetFormat: "woff2" });
fs.writeFileSync(path.join(outDir, "zcool-qingke.woff2"), zcool);
const latin = ascii + "’“”–—…·×−:";
for (const w of ["500", "700"]) {
  const buf = await subsetFont(await fetchFont(FONTS[`barlow${w}`]), latin, { targetFormat: "woff2" });
  fs.writeFileSync(path.join(outDir, `barlow-condensed-${w}-latin.woff2`), buf);
}
console.log(`display font: ${[...chars].length} chars, ${(zcool.length / 1024).toFixed(0)} KB; number font: 2 weights`);
