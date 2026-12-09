#!/usr/bin/env node
// 开拍 Kaipai 的 npm 启动器（命令行只用英文）。开拍本身在 ../app（deploy/npm/build.py 打的：字节码、网页、依赖清单）。
//   kaipai                    打开开拍（网页，只有本机能访问）；第一次会先准备好运行环境
//   kaipai web [--port N] [--no-browser]
//   kaipai setup              只准备运行环境
//   kaipai update             升级到最新版（kaipai-app 最新 Release 里的 kaipai-npm.tgz）
//   kaipai <别的参数>          交给开拍的命令行 lev，比如 kaipai telemetry、kaipai /setup
// 运行环境放在 ~/lev/runtime/（有 LEV_HOME 就放那里）：
//   bin/uv        没装 uv 就下载一个（用它拿 Python 3.12、装依赖）
//   python/       uv 管的 Python 3.12
//   venv/         开拍的 Python 环境；依赖清单变了才重装（venv/.kaipai-req 记着清单的指纹）
//   ffmpeg/       电脑上没有 ffmpeg 才下载一个静态版
// 开拍代码靠 venv 里的 kaipai.pth 找到 ../app，插件、后台任务用同一个 Python 都能 import lev。
// 网页里点「立即更新」：服务写下 runtime/update.json 后以 75 退出（lev/server/update.py），这里 npm install -g 新包，
// 再用新包在同一个端口重新启动；失败就重启旧的，~/lev/update.log 里写 LEV_UPDATE_FAILED（网页据此报错）。
"use strict";
const { spawnSync, spawn } = require("child_process");
const crypto = require("crypto");
const fs = require("fs");
const os = require("os");
const path = require("path");
const { Readable } = require("stream");
const { pipeline } = require("stream/promises");

const APP = path.resolve(__dirname, "..", "app");
const WIN = process.platform === "win32";
const LEV_HOME = process.env.LEV_HOME || path.join(os.homedir(), "lev");
const RT = path.join(LEV_HOME, "runtime");
const VENV = path.join(RT, "venv");
const PY = WIN ? path.join(VENV, "Scripts", "python.exe") : path.join(VENV, "bin", "python");
const EXE = WIN ? ".exe" : "";
const key = `${process.platform}-${process.arch}`;
const RELEASES = process.env.KAIPAI_RELEASES || "https://github.com/seqi781/kaipai-app/releases";  // KAIPAI_RELEASES: for testing
const RESTART = 75;
const UPDATE_REQ = path.join(RT, "update.json");
const UPDATE_LOG = path.join(LEV_HOME, "update.log");
// where npm put this package: <prefix>/lib/node_modules/kaipai (Windows: <prefix>/node_modules/kaipai)
const PKG = path.resolve(__dirname, "..");
const PREFIX = path.basename(path.dirname(path.dirname(PKG))) === "lib" ? path.resolve(PKG, "../../..") : path.resolve(PKG, "../..");

const UV_TARGETS = {
  "linux-x64": "x86_64-unknown-linux-gnu", "linux-arm64": "aarch64-unknown-linux-gnu",
  "darwin-arm64": "aarch64-apple-darwin", "darwin-x64": "x86_64-apple-darwin", "win32-x64": "x86_64-pc-windows-msvc",
};
// static ffmpeg builds (same as the desktop build, deploy/desktop/build.py); GPL, a separate program
const FF = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/";
const FFMPEG = {
  "linux-x64": [FF + "ffmpeg-n9.1-latest-linux64-gpl-9.1.tar.xz"],
  "linux-arm64": [FF + "ffmpeg-n9.1-latest-linuxarm64-gpl-9.1.tar.xz"],
  "win32-x64": [FF + "ffmpeg-n9.1-latest-win64-gpl-9.1.zip"],
  "darwin-arm64": ["https://ffmpeg.martin-riedl.de/download/macos/arm64/1795207104_9.1/ffmpeg.zip",
                   "https://ffmpeg.martin-riedl.de/download/macos/arm64/1795207104_9.1/ffprobe.zip"],
};

const say = (m) => console.log(`\x1b[1;34m==>\x1b[0m ${m}`);
function die(m) {
  console.error(`\x1b[31m${m}\x1b[0m`);
  process.exit(1);
}
const works = (cmd, args) => {
  try {
    return spawnSync(cmd, args, { stdio: "ignore" }).status === 0;
  } catch {
    return false;
  }
};

async function download(url, file) {
  const res = await fetch(url, { redirect: "follow" });
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  await pipeline(Readable.fromWeb(res.body), fs.createWriteStream(file));
}

function extract(file, dir) {
  fs.mkdirSync(dir, { recursive: true });
  // tar reads .tar.gz / .tar.xz everywhere and .zip on Windows 10+ and macOS (bsdtar); Linux zips aren't used
  const r = spawnSync("tar", ["-xf", file, "-C", dir], { stdio: "inherit" });
  if (r.status !== 0) throw new Error(`could not unpack ${path.basename(file)}`);
}

function find(dir, name) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      const f = find(p, name);
      if (f) return f;
    } else if (e.name === name) return p;
  }
  return null;
}

async function uv() {
  if (works("uv", ["--version"])) return "uv";
  const mine = path.join(RT, "bin", "uv" + EXE);
  if (fs.existsSync(mine)) return mine;
  const target = UV_TARGETS[key];
  if (!target) die(`Kaipai doesn't run on ${key} yet.`);
  say("Downloading uv (it fetches Python and Kaipai's libraries)");
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "kaipai-"));
  try {
    const file = path.join(tmp, `uv.${WIN ? "zip" : "tar.gz"}`);
    await download(`https://github.com/astral-sh/uv/releases/latest/download/uv-${target}.${WIN ? "zip" : "tar.gz"}`, file);
    extract(file, path.join(tmp, "x"));
    const got = find(path.join(tmp, "x"), "uv" + EXE);
    if (!got) throw new Error("uv not found in the download");
    fs.mkdirSync(path.dirname(mine), { recursive: true });
    fs.copyFileSync(got, mine);
    fs.chmodSync(mine, 0o755);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  return mine;
}

async function python() {
  const req = fs.readFileSync(path.join(APP, "requirements.txt"));
  const stamp = path.join(VENV, ".kaipai-req");
  const want = crypto.createHash("sha256").update(req).digest("hex");
  const have = fs.existsSync(stamp) ? fs.readFileSync(stamp, "utf8").trim() : "";
  if (!fs.existsSync(PY) || have !== want) {
    const u = await uv();
    const env = { ...process.env, UV_PYTHON_INSTALL_DIR: path.join(RT, "python") };
    const run = (args) => {
      const r = spawnSync(u, args, { stdio: "inherit", env });
      if (r.status !== 0) die(`Setting up Kaipai failed (uv ${args[0]} ${args[1] || ""}). Run kaipai setup to try again.`);
    };
    if (!fs.existsSync(PY)) {
      say("Getting Python 3.12");
      run(["venv", "--python", "3.12", "--python-preference", "only-managed", VENV]);
    }
    say("Installing Kaipai's libraries (the first time takes a few minutes)");
    run(["pip", "install", "--python", PY, "-r", path.join(APP, "requirements.txt")]);
    fs.writeFileSync(stamp, want + "\n");
  }
  // Kaipai's code lives in this npm package: point the environment at it (again every time: npm may have moved it)
  const r = spawnSync(PY, ["-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"], { encoding: "utf8" });
  if (r.status !== 0) die("Kaipai's Python environment is broken; delete " + VENV + " and run kaipai setup.");
  const pth = path.join(r.stdout.trim(), "kaipai.pth");
  if (!fs.existsSync(pth) || fs.readFileSync(pth, "utf8").trim() !== APP) fs.writeFileSync(pth, APP + "\n");
}

async function ffmpeg() {
  const dir = path.join(RT, "ffmpeg");
  if (fs.existsSync(path.join(dir, "ffprobe" + EXE))) return;
  if (works("ffmpeg", ["-version"]) && works("ffprobe", ["-version"])) return;
  const urls = FFMPEG[key];
  if (!urls) {
    console.log(`No ffmpeg on this computer and no download for ${key}: install ffmpeg yourself (e.g. brew install ffmpeg).`);
    return;
  }
  say("Downloading ffmpeg (about 100 MB)");
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "kaipai-"));
  try {
    for (const [i, url] of urls.entries()) {
      const file = path.join(tmp, `${i}-${path.basename(url)}`);
      await download(url, file);
      extract(file, path.join(tmp, "x"));
    }
    fs.mkdirSync(dir, { recursive: true });
    for (const n of ["ffmpeg", "ffprobe"]) {
      const got = find(path.join(tmp, "x"), n + EXE);
      if (!got) throw new Error(`${n} not found in the download`);
      fs.copyFileSync(got, path.join(dir, n + EXE));
      fs.chmodSync(path.join(dir, n + EXE), 0o755);
    }
    fs.writeFileSync(path.join(dir, "SOURCE.txt"), `FFmpeg (GPL): https://ffmpeg.org/ — downloaded from:\n${urls.join("\n")}\n`);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

async function setup() {
  fs.mkdirSync(RT, { recursive: true });
  await python();
  try {
    await ffmpeg();
  } catch (e) {
    console.log(`Couldn't download ffmpeg (${e.message}); Kaipai needs it for video. Run kaipai setup to try again.`);
  }
}

function pyEnv() {
  const env = { ...process.env, LEV_WEB_DIST: path.join(APP, "web"), KAIPAI_LAUNCHER: "1" };
  const ff = path.join(RT, "ffmpeg");
  if (fs.existsSync(ff)) env.PATH = ff + path.delimiter + (env.PATH || "");
  return env;
}

function run(pyArgs) {
  const child = spawn(PY, ["-P", ...pyArgs], { stdio: "inherit", env: pyEnv() });
  for (const sig of ["SIGINT", "SIGTERM"]) process.on(sig, () => child.kill(sig));
  child.on("exit", (code, signal) => process.exit(code ?? (signal ? 1 : 0)));
}

// npm install -g FILE-OR-URL into the same place this copy lives; true if it worked
function npmInstall(spec, log) {
  const args = ["install", "-g", "--prefix", PREFIX, spec];
  log(`npm ${args.join(" ")}`);
  const r = spawnSync("npm", args, { stdio: ["ignore", "pipe", "pipe"], encoding: "utf8", shell: WIN });
  log((r.stdout || "") + (r.stderr || ""));
  return r.status === 0;
}

// the web page, watched: exit code 75 = install the update it asked for, then start again on the same port
function web(args) {
  const child = spawn(PY, ["-P", "-m", "lev.desktop", ...args], { stdio: "inherit", env: pyEnv() });
  const stop = (sig) => child.kill(sig);
  process.on("SIGINT", stop);
  process.on("SIGTERM", stop);
  child.on("exit", (code, signal) => {
    if (code !== RESTART) return process.exit(code ?? (signal ? 1 : 0));
    process.off("SIGINT", stop);
    process.off("SIGTERM", stop);
    let req = {};
    try {
      req = JSON.parse(fs.readFileSync(UPDATE_REQ, "utf8"));
    } catch {}
    fs.rmSync(UPDATE_REQ, { force: true });
    fs.writeFileSync(UPDATE_LOG, `${new Date().toISOString()} updating to ${req.version || "?"}\n`);
    const log = (m) => fs.appendFileSync(UPDATE_LOG, m.endsWith("\n") ? m : m + "\n");
    const port = req.port ? ["--port", String(req.port)] : [];
    const again = ["web", ...port, "--no-browser"];
    say(`Updating Kaipai to ${req.version || "the latest version"}`);
    if (req.url && npmInstall(req.url, log)) {
      log("updated; starting the new version");
      // the new package's launcher: prepares anything new (libraries) and starts it
      const next = spawn(process.execPath, [path.join(PKG, "bin", "kaipai.js"), ...again], { stdio: "inherit" });
      next.on("exit", (c) => process.exit(c ?? 0));
    } else {
      log("LEV_UPDATE_FAILED");
      console.error("Update failed (see " + UPDATE_LOG + "); starting the current version again.");
      web(again.slice(1));
    }
  });
}

async function update() {
  const res = await fetch(`${RELEASES}/latest/download/kaipai-npm.json`, { redirect: "follow" });
  if (!res.ok) die(`Couldn't check for a new version (HTTP ${res.status}).`);
  const { version } = await res.json();
  const mine = JSON.parse(fs.readFileSync(path.join(PKG, "package.json"), "utf8")).version;
  if (version === mine) return console.log(`Kaipai ${mine} is the latest version.`);
  say(`Updating Kaipai ${mine} → ${version}`);
  if (!npmInstall(`${RELEASES}/download/v${version}/kaipai-npm.tgz`, (m) => process.stdout.write(m.endsWith("\n") ? m : m + "\n")))
    die("Update failed.");
  // prepare the new version's libraries now, with the new launcher
  const r = spawnSync(process.execPath, [path.join(PKG, "bin", "kaipai.js"), "setup"], { stdio: "inherit" });
  process.exit(r.status ?? 1);
}

async function main() {
  const args = process.argv.slice(2);
  if (args[0] === "update" && args.length === 1) return update();
  try {
    await setup();
  } catch (e) {
    die(`Setting up Kaipai failed: ${e.message}`);
  }
  if (args[0] === "setup" && args.length === 1) {
    console.log("Kaipai is ready; run kaipai to open it.");
  } else if (args.length === 0 || args[0] === "web") {
    web(args.slice(1));
  } else {
    run(["-c", "from lev.desktop import cli; cli()", ...args]);
  }
}

main();
