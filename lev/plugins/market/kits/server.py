"""Whole-video templates (MCP server of the market plugin "kits"; run as a script with 开拍's Python).

Open-source Remotion projects that each make a whole video in one style: stick-figure story shorts, paper-cut
explainers, knowledge videos, launch films, Chinese character breakdowns … kits.json next to this file lists them
(where each comes from, at which commit, its licence, its Remotion project and its own instructions). Most of them
are skills: instructions for an AI plus a Remotion project with the parts. The agent

  1. reads the template's own instructions (kit_guide),
  2. gets a working copy of its Remotion project in the project folder, packages installed (kit_start),
  3. writes the video there (its scenes, timeline, texts: plain files, written with its own file tools),
  4. looks at frames and renders it (kit_still, kit_render): the film lands in output/ and on the project's films.

Templates that take their content as props (kits.json "props") render without a working copy: kit_render with
kit, composition and props.

A template is fetched at its pinned commit the first time it is used, and its packages installed then (a few
minutes, a few hundred MB each); all of them share one headless browser, downloaded when the plugin is installed.

    python server.py --root <plugin folder> [--setup browser|python]

    <plugin>/src/<kit>/            the template at its commit (+ overlays/<kit>/ from here), node_modules inside
    <plugin>/browser/              the shared headless browser
    <plugin>/.venv/                Python for the templates' helper scripts (numpy, scipy, Pillow, fonttools, edge-tts …)
    <project>/.lev/kits/<name>/    a working copy (node_modules linked to the template's, public/media → media/)
"""

import argparse
import asyncio
import base64
import contextlib
import http.server
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
_ap = argparse.ArgumentParser()
_ap.add_argument("--root", required=True)
_ap.add_argument("--setup", choices=["browser", "python"])
ARGS = _ap.parse_args()
ROOT = Path(ARGS.root).resolve()
SRC, BROWSER, VENV = ROOT / "src", ROOT / "browser", ROOT / ".venv"
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REMOTION = "4.0.549"  # only for the browser download; every template renders with its own Remotion
PY_PACKAGES = ["numpy", "scipy", "edge-tts", "Pillow", "fonttools", "brotli", "soundfile"]
KITS: dict = json.loads((HERE / "kits.json").read_text(encoding="utf-8"))["kits"]
NPM = shutil.which("npm") or "npm"
SKIP = {"node_modules", ".git", "out", "renders", "output", "dist", "build", ".remotion", ".next", ".cache",
        "__pycache__", ".venv", "venv"}
MAX_DOC = 12000


def _run(cmd: list, cwd: Path, timeout: int = 1800, env: dict | None = None) -> str:
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                       text=True, timeout=timeout)
    if p.returncode:
        noise = re.compile(r"^(Rendered|Rendering|Bundling|Bundled|Encoded|Encoding|Stitch|Getting|Downloading)\b|━")
        said = "\n".join(x for x in ((p.stderr or "") + "\n" + (p.stdout or "")).splitlines()
                         if x.strip() and not noise.search(x.strip()))
        said = re.sub(r"[A-Za-z0-9+/%=]{200,}", "…", said)  # a data: URL quoted in an error
        raise RuntimeError(f"`{' '.join(map(str, cmd[:4]))}` failed (exit {p.returncode}):\n{said[-3000:]}")
    return p.stdout


def setup(step: str) -> None:
    if step == "browser":
        BROWSER.mkdir(parents=True, exist_ok=True)
        (BROWSER / "package.json").write_text(json.dumps(
            {"private": True, "dependencies": {"@remotion/cli": REMOTION}}), encoding="utf-8")
        print(f"  $ npm install @remotion/cli@{REMOTION}", flush=True)
        _run([NPM, "install", "--no-audit", "--no-fund", "--loglevel=error"], BROWSER)
        print("  $ npx remotion browser ensure", flush=True)
        _run([BROWSER / "node_modules" / ".bin" / "remotion", "browser", "ensure"], BROWSER, timeout=900)
        # keep only the browser: the CLI that downloaded it (~260 MB) isn't needed again
        if (BROWSER / ".remotion").exists():
            shutil.rmtree(BROWSER / ".remotion")
        shutil.move(BROWSER / "node_modules" / ".remotion", BROWSER / ".remotion")
        shutil.rmtree(BROWSER / "node_modules")
        if not _browser():
            raise SystemExit("The headless browser did not download.")
        print(f"  Browser: {_browser()}", flush=True)
    else:
        print(f"  $ python -m venv {VENV}", flush=True)
        _run([sys.executable, "-m", "venv", VENV], ROOT)
        print(f"  $ pip install {' '.join(PY_PACKAGES)}", flush=True)
        _run([PY, "-m", "pip", "install", "-q", *PY_PACKAGES], ROOT)


def _browser() -> str | None:
    base = BROWSER / ".remotion"
    for p in sorted(base.rglob("chrome-headless-shell*")) if base.is_dir() else []:
        if p.is_file() and os.access(p, os.X_OK) and p.suffix in ("", ".exe"):
            return str(p)
    return None


if ARGS.setup:
    ROOT.mkdir(parents=True, exist_ok=True)
    setup(ARGS.setup)
    sys.exit(0)

from lev.tool_errors import PluginServer  # noqa: E402
from mcp.server.mcpserver.exceptions import ToolError  # noqa: E402

from lev import locks, machine, works  # noqa: E402
from lev.projects import LEV_HOME  # noqa: E402

mcp = PluginServer("kits")


def _kit(kit: str) -> dict:
    if kit not in KITS:
        raise ToolError(f"No template {kit!r}. Templates: {', '.join(KITS)} (kit_guide with no kit lists them).")
    return KITS[kit]


def _slug(name: str) -> str:
    s = re.sub(r"[^\w一-鿿-]+", "-", name.strip()).strip("-")[:40]
    if not s:
        raise ToolError("Give the video a short name (letters, digits, Chinese, dashes).")
    return s


class _Lock:
    """One at a time per template while it is fetched or installed (several agents may start it at once)."""

    def __init__(self, kit: str):
        ROOT.mkdir(parents=True, exist_ok=True)
        self.f = open(ROOT / f".{kit}.lock", "a+")

    def __enter__(self):
        locks.lock(self.f)

    def __exit__(self, *_):
        self.f.close()


def _fetch(kit: str) -> Path:
    """The template's folder at its pinned commit (fetched the first time), with our overlay copied on top."""
    info, dest = _kit(kit), SRC / kit
    if (dest / ".kaipai-fetched").exists():
        return dest
    with _Lock(kit):
        if (dest / ".kaipai-fetched").exists():
            return dest
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True)
        _run(["git", "init", "-q"], dest)
        _run(["git", "fetch", "-q", "--depth", "1", f"https://github.com/{info['repo']}.git", info["commit"]],
             dest, timeout=900)
        _run(["git", "-c", "advice.detachedHead=false", "checkout", "-q", "FETCH_HEAD"], dest)
        overlay = HERE / "overlays" / kit
        if overlay.is_dir():
            shutil.copytree(overlay, dest, dirs_exist_ok=True)
        (dest / ".kaipai-fetched").write_text(info["commit"], encoding="utf-8")
    return dest


def _project(kit: str) -> Path:
    """The template's Remotion project, its packages installed (the first time: a few minutes)."""
    proj = _fetch(kit) / KITS[kit].get("project", ".")
    mark = proj / "node_modules" / ".kaipai-installed"
    if mark.exists():
        return proj
    with _Lock(kit):
        if not mark.exists():
            base = [NPM, "install", "--no-audit", "--no-fund", "--loglevel=error"]
            try:
                _run(base, proj, timeout=2400)
            except RuntimeError:  # an old peer-dependency range: install the way npm 6 did
                _run(base + ["--legacy-peer-deps"], proj, timeout=2400)
            mark.write_text(KITS[kit]["commit"], encoding="utf-8")
    return proj


def _pdir(w: Path, kit: str) -> Path:
    """The Remotion project in a working copy: the copy itself, or its kits.json "subdir" (e.g. an episode folder
    whose papercut/ holds the project)."""
    return w / KITS[kit]["subdir"] if KITS[kit].get("subdir") else w


def _sub(v: str, kit: str, work: Path, source: Path | None = None) -> str:
    return (v.replace("{kit}", str((SRC / kit).resolve())).replace("{work}", str(work))
            .replace("{project}", str(_pdir(work, kit))).replace("{source}", str(source or ""))
            .replace("{browser}", _browser() or ""))


def _cmd(cmd: list, kit: str, work: Path, source: Path | None = None) -> list[str]:
    out = [_sub(str(c), kit, work, source) for c in cmd]
    if out[0] == "python":
        out[0] = str(PY if PY.exists() else sys.executable)
    return out


def _env(kit: str, work: Path) -> dict:
    """The template's environment (kits.json "env"), its packages' programs and the plugin's Python first."""
    env = {**os.environ, **{k: _sub(v, kit, work) for k, v in (KITS[kit].get("env") or {}).items()}}
    env["PATH"] = os.pathsep.join([str(_pdir(work, kit) / "node_modules" / ".bin"), str(PY.parent),
                                   env.get("PATH", "")])
    env["PYTHON"] = str(PY if PY.exists() else sys.executable)
    return env


def _work(name: str) -> Path:
    return Path.cwd() / ".lev" / "kits" / _slug(name)


def _copy(src: Path, dst: Path, skip: tuple = (), rel: str = "") -> None:
    """A working copy: real copies (Remotion won't serve linked files, and a script writing through a link would
    change the template itself); only the packages are linked. skip: the template's paths a video doesn't need
    (kits.json "skip", e.g. its website)."""
    for p in src.iterdir():
        r = f"{rel}{p.name}"
        if p.name in SKIP or p.name.startswith(".kaipai") or r in skip:
            continue
        q = dst / p.name
        if p.is_dir() and not p.is_symlink():
            q.mkdir(exist_ok=True)
            _copy(p, q, skip, r + "/")
        elif p.is_file():
            shutil.copy2(p, q)


def _sync_media(w: Path) -> None:
    """The project's media/ as <working copy>/public/media/ (staticFile("media/…")): hard links, copies across
    disks; files added since are added."""
    media, dest = Path.cwd() / "media", w / "public" / "media"
    if dest.is_symlink():
        dest.unlink()
    if not media.is_dir():
        return
    for f in media.rglob("*"):
        if not f.is_file() or any(part.startswith(".") for part in f.relative_to(media).parts):
            continue
        q = dest / f.relative_to(media)
        if q.exists() and q.stat().st_size == f.stat().st_size:
            continue
        q.parent.mkdir(parents=True, exist_ok=True)
        if q.exists():
            q.unlink()
        try:
            os.link(f, q)
        except OSError:
            shutil.copy2(f, q)


def _entry(where: Path, kit: str, entry: str = "") -> list[str]:
    if entry:  # a template with an entry file per video (kit_guide says)
        f = (where / entry).resolve()
        if not f.is_file() or not f.is_relative_to(where.resolve()):
            raise ToolError(f"No entry file {entry!r} in {where.name}.")
        return [entry]
    e = KITS[kit].get("entry")
    if e:
        return [e]
    cfg = next((where / f for f in ("remotion.config.ts", "remotion.config.js") if (where / f).exists()), None)
    if cfg and "setEntryPoint" in cfg.read_text(encoding="utf-8", errors="replace"):
        return []
    for f in ("src/index.ts", "src/index.tsx", "src/index.js", "src/index.jsx", "remotion/index.ts",
              "src/remotion/index.ts"):
        if (where / f).exists():
            return [f]
    return []


def _remotion(where: Path) -> str:
    b = where / "node_modules" / ".bin" / "remotion"
    if not b.exists():
        raise ToolError(f"No Remotion in {where}: start the template again with kit_start.")
    return str(b)


def _flags() -> list[str]:
    exe = _browser()
    if not exe:
        raise ToolError("The plugin's headless browser is missing: reinstall the plugin (kits).")
    total, _ = machine.memory()
    conc = max(1, min(4, (total or 0) // 4000))  # every extra browser tab costs ~1 GB
    # videos in a composition: Remotion keeps decoded frames in a cache of half the free memory by default
    cache = min(512, (total or 4000) // 8) * 1024 * 1024
    return [f"--browser-executable={exe}", f"--concurrency={conc}", "--timeout=300000", "--log=warn",
            f"--offthreadvideo-cache-size-in-bytes={cache}"] + (
        ["--gl=swangle"] if sys.platform.startswith("linux") else [])


def _scale(scale: float) -> list[str]:
    """scale: 0.5 renders at half the size (a quick look at a slow template, e.g. 3D on a computer without a
    graphics card); 1 is the composition's own size."""
    if not 0.1 <= scale <= 1:
        raise ToolError("scale is between 0.1 and 1.")
    return [] if scale == 1 else [f"--scale={scale}"]


def _seat():
    """The machine-wide export queue shared with 开拍's own exports (lev/cut.py export)."""
    LEV_HOME.mkdir(parents=True, exist_ok=True)
    return locks.seat([LEV_HOME / ("render.lock" if i == 0 else f"render-{i}.lock")
                       for i in range(machine.max_exports())])


@contextlib.contextmanager
def _media_props(props: dict, pf: Path, convert: bool):
    """Without a working copy the template can't see the project: props naming a file in the project's media/ or
    output/ reach it as data: URLs, and videos over http from this computer while the command runs (Remotion's
    video loader can't take a long data: URL). Writes the props to pf (as they are when not convert)."""
    files: dict[str, Path] = {}

    class Serve(http.server.BaseHTTPRequestHandler):
        def do_GET(self, body=True):
            f = files.get(self.path.lstrip("/"))
            if not f:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(f.name)[0] or "application/octet-stream")
            self.send_header("Content-Length", str(f.stat().st_size))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            if body:
                with f.open("rb") as fh:
                    shutil.copyfileobj(fh, self.wfile)

        def do_HEAD(self):
            self.do_GET(body=False)

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Serve)
    root = Path.cwd().resolve()

    def conv(v):
        if isinstance(v, dict):
            return {k: conv(x) for k, x in v.items()}
        if isinstance(v, list):
            return [conv(x) for x in v]
        if isinstance(v, str) and re.match(r"^(media|output)/", v):
            f = (root / v).resolve()
            if f.is_file() and f.is_relative_to(root):
                mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
                if mime.startswith("video/"):
                    key = f"{len(files)}/{urllib.parse.quote(f.name)}"
                    files[key] = f
                    return f"http://127.0.0.1:{srv.server_address[1]}/{key}"
                if f.stat().st_size <= 40 * 1024 * 1024:
                    return f"data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}"
        return v

    pf.write_text(json.dumps(conv(props) if convert else props, ensure_ascii=False), encoding="utf-8")
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        yield
    finally:
        srv.shutdown()
        srv.server_close()


def _where(name: str, kit: str) -> tuple[Path, str]:
    """(folder to render in, its template)."""
    if name:
        w = _work(name)
        meta = w / ".kaipai-kit.json"
        if meta.exists():
            k = json.loads(meta.read_text(encoding="utf-8"))["kit"]
            if KITS.get(k, {}).get("remotion") is False:
                raise ToolError(f"{k} isn't a Remotion template: its own scripts draw and render it (kit_run), "
                                "then kit_deliver hands the film over.")
            return _pdir(w, k), k
        if not kit:
            raise ToolError(f"No working copy {name!r} in this project: kit_start it first, or give kit to render "
                            "the template with props only.")
    if not kit:
        raise ToolError("Say which working copy (name) or which template (kit).")
    if _kit(kit).get("remotion") is False:
        raise ToolError(f"{kit} isn't a Remotion template: its own scripts draw and render it (kit_run), then "
                        "kit_deliver hands the film over.")
    if not _kit(kit).get("props"):
        raise ToolError(f"{kit} has no ready-made compositions to fill with props: kit_start it and write the video.")
    return _project(kit), kit


def _compositions(where: Path, kit: str) -> str:
    out = _run([_remotion(where), "compositions", *_entry(where, kit), f"--browser-executable={_browser()}"],
               where, timeout=900)
    tail = out.split("compositions are available:", 1)[-1]
    return "\n".join(line for line in tail.splitlines() if line.strip() and "━" not in line)[-4000:]


def _outline(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if re.match(r"^#{1,3} ", line))


@mcp.tool(structured_output=False)
async def kit_guide(kit: str = "", doc: str = "", section: str = "", offset: int = 0) -> str:
    """Whole-video templates: open-source Remotion projects that each make a whole video in one style, and their
    own instructions. No kit: the list. kit only: what it makes, its documents and the start of its main
    instructions (its SKILL.md); doc: a file of the template by its path (any text file: instructions, references,
    an example scene to copy), section: only that heading's part, offset: read on from there.

    The instructions were written for an AI working in a terminal. Here: kit_start does their "clone / create the
    project / npm install"; you write their files in the working copy kit_start gives you; kit_still and kit_render
    do their `npx remotion still / render` (never run npm, npx or node yourself, and don't write into the
    template's own folder). Where they make voices, music or pictures with other tools, use the matching tools you
    have here (a voice plugin, AI pictures …) and put the files in the project's media/: the working copy sees them
    as public/media/ (staticFile("media/<file>")). kit_run runs a helper script of the template when there is no
    other way."""
    if not kit:
        lines = ["Whole-video templates (kit_guide kit=NAME for one):"]
        for k, v in KITS.items():
            ready = (SRC / k / v.get("project", ".") / "node_modules" / ".kaipai-installed").exists()
            lines.append(f"- {k}: {v['about']} [{v['license']}, {v['repo']}]"
                         + (" (installed)" if ready else " (first use fetches and installs it: a few minutes)")
                         + (" · fills with props: " + ", ".join(v["props"]) if v.get("props") else ""))
        return "\n".join(lines)
    info = _kit(kit)
    base = (await asyncio.to_thread(_fetch, kit)).resolve()
    if not doc:
        main = base / info["docs"][0]
        text = main.read_text(encoding="utf-8", errors="replace")
        more = [d for d in info["docs"][1:]]
        refs = sorted(str(p.relative_to(base)) for d in info.get("doc_dirs", [])
                      for p in (base / d).rglob("*.md") if p.is_file())
        return (f"{kit}: {info['about']}\nFrom https://github.com/{info['repo']} ({info['license']}, by "
                f"{info['author']}), commit {info['commit'][:7]}. "
                + ("Not Remotion: its own scripts render it (kit_run).\n" if info.get("remotion") is False
                   else f"Remotion project: {info.get('project', '.')}.\n")
                + (f"Notes for here: {info['notes']}\n" if info.get("notes") else "")
                + (f"Fill with props (kit_render kit={kit} composition=…): {json.dumps(info['props'], ensure_ascii=False)}\n"
                   if info.get("props") else "")
                + f"\nDocuments: {', '.join(info['docs'] + [r for r in refs if r not in info['docs']])}\n"
                + f"\n=== {info['docs'][0]} (outline) ===\n{_outline(text)}\n\n=== start ===\n{text[:MAX_DOC]}"
                + (f"\n… {len(text) - MAX_DOC} more characters: doc={info['docs'][0]} offset={MAX_DOC}"
                   if len(text) > MAX_DOC else "")
                + (f"\n\nAlso read: {', '.join(more)}" if more else ""))
    f = (base / doc).resolve()
    if not f.is_relative_to(base) or not f.is_file():
        raise ToolError(f"No file {doc!r} in {kit}.")
    if f.stat().st_size > 400_000:
        raise ToolError(f"{doc} is too big to read here ({f.stat().st_size} bytes).")
    text = f.read_text(encoding="utf-8", errors="replace")
    if section:
        lines, out, depth = text.splitlines(), [], 0
        for line in lines:
            m = re.match(r"^(#{1,6}) +(.*)", line)
            if m and depth and len(m.group(1)) <= depth:
                break
            if m and not depth and section.lower() in m.group(2).lower():
                depth = len(m.group(1))
            if depth:
                out.append(line)
        if not out:
            raise ToolError(f"No heading with {section!r} in {doc}. Outline:\n{_outline(text)}")
        text = "\n".join(out)
    part = text[offset:offset + MAX_DOC * 2]
    rest = len(text) - offset - len(part)
    return part + (f"\n… {rest} more characters: offset={offset + len(part)}" if rest > 0 else "")


@mcp.tool(structured_output=False)
async def kit_start(kit: str, name: str, source: str = "", fresh: bool = False) -> str:
    """Start a video with a template: a working copy of its Remotion project in this project
    (.lev/kits/<name>/, the template's packages linked in, the project's media/ as public/media/). The first time a
    template is used it is fetched and its packages installed: a few minutes. Returns the folder and the
    compositions it has (id, size, fps, length): copy the closest example, change it into the video, register it
    the way the template's instructions say. source: the project file a template starts from when its
    instructions begin with one (e.g. the article of a knowledge video; kit_guide says). An existing working copy
    is kept (fresh=true starts over)."""
    info = _kit(kit)
    w = _work(name)
    if w.exists() and not fresh:
        meta = json.loads((w / ".kaipai-kit.json").read_text(encoding="utf-8")) if (w / ".kaipai-kit.json").exists() else {}
        if meta.get("kit") not in (None, kit):
            raise ToolError(f"{name} is a working copy of {meta['kit']}: pick another name.")
    else:
        init = info.get("init") or []
        if any("{source}" in c for cmd in init for c in cmd) and not source:
            raise ToolError(f"{kit} starts from a file: give source (see kit_guide kit={kit}).")
        src_file = (Path.cwd() / source).resolve() if source else None
        if src_file and (not src_file.is_file() or not src_file.is_relative_to(Path.cwd().resolve())):
            raise ToolError(f"No file {source!r} in this project.")
        proj = await asyncio.to_thread(_project, kit)
        if w.exists():
            shutil.rmtree(w)
        w.parent.mkdir(parents=True, exist_ok=True)
        pd = _pdir(w, kit)
        if info.get("copy", True):
            pd.mkdir(parents=True)
            await asyncio.to_thread(_copy, proj, pd, tuple(info.get("skip") or ()))
        # the rest of the template's repo its project imports (kits.json "extras": repo path -> path in the copy),
        # laid out so its relative imports still land; packages imported from there find the linked node_modules
        for repo_path, dest in (info.get("extras") or {}).items():
            s, d = _fetch(kit) / repo_path, w / dest
            d.parent.mkdir(parents=True, exist_ok=True)
            if s.is_dir():
                d.mkdir(exist_ok=True)
                await asyncio.to_thread(_copy, s, d)
            elif s.is_file():
                shutil.copy2(s, d)
        if info.get("extras") and pd != w and not os.path.lexists(w / "node_modules"):
            (w / "node_modules").symlink_to(proj.resolve() / "node_modules")
        for cmd in init:  # the template's own set-up steps (kits.json "init"), e.g. its scaffold script
            try:
                await asyncio.to_thread(_run, _cmd(cmd, kit, w, src_file), pd if pd.exists() else Path.cwd(), 600,
                                        _env(kit, w))
            except (RuntimeError, subprocess.TimeoutExpired) as e:
                shutil.rmtree(w, ignore_errors=True)
                raise ToolError(f"Starting {kit} failed: {e}") from None
        if os.path.lexists(pd / "node_modules"):
            if (pd / "node_modules").is_symlink():
                (pd / "node_modules").unlink()
            else:
                shutil.rmtree(pd / "node_modules")
        (pd / "node_modules").symlink_to(proj.resolve() / "node_modules")
        (Path.cwd() / "media").mkdir(exist_ok=True)
        await asyncio.to_thread(_sync_media, pd)
        (w / ".kaipai-kit.json").write_text(json.dumps({"kit": kit, "commit": KITS[kit]["commit"],
                                                        "started": datetime.now().isoformat(timespec="seconds")}),
                                            encoding="utf-8")
    if info.get("remotion") is False:
        comps = ("(not a Remotion template: make the video with its own scripts, kit_run, as its instructions say; "
                 "hand the film over with kit_deliver)")
    else:
        try:
            comps = await asyncio.to_thread(_compositions, _pdir(w, kit), kit)
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            comps = f"(couldn't list them: {e})"
    sub = f" (its Remotion project: {_pdir(w, kit).relative_to(w)}/)" if info.get("subdir") else ""
    return (f"Working copy of {kit}: {w}{sub}\nEdit its files there (write them with your file tools). "
            f"Instructions: kit_guide kit={kit}.\nCompositions:\n{comps}")


@mcp.tool(structured_output=False)
async def kit_still(composition: str, frames: list[int], name: str = "", kit: str = "",
                    props: dict | None = None, entry: str = "", scale: float = 1) -> str:
    """Render a few frames of a composition to look at before the whole render (Read the PNGs it returns): in a
    working copy (name), or a template filled with props (kit + props). frames: up to 8 frame numbers. entry: the
    entry file, for a template with one per video (kit_guide says). scale 0.5: half the size, faster."""
    where, k = await asyncio.to_thread(_where, name, kit)
    if name:
        await asyncio.to_thread(_sync_media, where)
    pf = where / ".kaipai-props.json" if name else ROOT / f".props-{os.getpid()}.json"
    out_dir = Path.cwd() / ".lev" / "kits" / "stills"
    out_dir.mkdir(parents=True, exist_ok=True)
    shots = []
    with _media_props(props or {}, pf, convert=not name):
        for n in frames[:8]:
            out = out_dir / f"{_slug(name or k)}-{_slug(composition)}-{int(n)}.png"
            try:
                await asyncio.to_thread(_run, [_remotion(where), "still", *_entry(where, k, entry), composition, out,
                                               f"--frame={int(n)}", f"--props={pf}", *_scale(scale), *_flags()],
                                        where, 900)
            except (RuntimeError, subprocess.TimeoutExpired) as e:
                raise ToolError(str(e)) from None
            shots.append(str(out.relative_to(Path.cwd())))
    return "Frames: " + ", ".join(shots)


@mcp.tool(structured_output=False)
async def kit_render(composition: str, name: str = "", kit: str = "", props: dict | None = None,
                     title: str = "", frames: str = "", entry: str = "", scale: float = 1) -> str:
    """Render the whole video and hand it over: in a working copy (name), or a template filled with props
    (kit + props; files in media/ can be named as "media/<file>"). The film goes into output/ and onto the
    project's films (title: its title). frames "0-899": only that part (a cut-down or a preview). entry: the entry
    file, for a template with one per video (kit_guide says). scale 0.5: half the size, about four times faster
    (a slow 3D template on a computer without a graphics card). Waits for other exports on this computer to
    finish first; a 30-second video takes a few minutes, more on a small server."""
    if frames and not re.fullmatch(r"\d+-\d+", frames):
        raise ToolError('frames is like "0-899".')
    where, k = await asyncio.to_thread(_where, name, kit)
    if name:
        await asyncio.to_thread(_sync_media, where)
    pf = where / ".kaipai-props.json" if name else ROOT / f".props-{os.getpid()}.json"
    tmp = (where if name else ROOT) / "out" / f"kaipai-{int(time.time())}.mp4"
    tmp.parent.mkdir(exist_ok=True)

    def render():
        seat = _seat()
        try:
            _run([_remotion(where), "render", *_entry(where, k, entry), composition, tmp, f"--props={pf}", "--codec=h264",
                  *([f"--frames={frames}"] if frames else []), *_scale(scale), *_flags()], where, timeout=7200)
        finally:
            seat.close()

    started = time.time()
    try:
        with _media_props(props or {}, pf, convert=not name):
            await asyncio.to_thread(render)
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        raise ToolError(f"The render failed: {e}") from None
    rel = await asyncio.to_thread(_deliver, tmp, title, name or composition)
    tmp.unlink(missing_ok=True)
    return json.dumps({"video": rel, "template": k, "composition": composition,
                       "render_seconds": round(time.time() - started)}, ensure_ascii=False)


@mcp.tool(structured_output=False)
async def kit_run(name: str, program: str, args: list[str], cwd: str = "") -> str:
    """Run one of the template's helper scripts in a working copy, when its instructions need one and no tool
    here does the job (e.g. its own sound-effect or music synthesis): program "node", "python" or "bash" with a
    script of the working copy or of the template (its path in the template), run in the working copy; or "npm"
    with ["run", "<script>"]. It runs in the working copy's Remotion project; cwd: another folder of the working
    copy (relative to it) when the instructions run it from there. Python has numpy, scipy, Pillow, fonttools,
    soundfile and edge-tts. Waits for other exports on this computer; up to an hour. A video it renders is handed
    over with kit_deliver."""
    w = _work(name)
    if not (w / ".kaipai-kit.json").exists():
        raise ToolError(f"No working copy {name!r}: kit_start it first.")
    kit = json.loads((w / ".kaipai-kit.json").read_text(encoding="utf-8"))["kit"]
    here = (w / cwd).resolve() if cwd else _pdir(w, kit)
    if not here.is_relative_to(w.resolve()):
        raise ToolError("cwd is a folder inside the working copy.")
    here.mkdir(parents=True, exist_ok=True)
    if program == "npm":
        if len(args) < 2 or args[0] != "run":
            raise ToolError('npm only as ["run", "<script in package.json>"].')
        cmd = [NPM, *args]
    elif program in ("node", "python", "bash"):
        # a script of the working copy (from where it runs, or its root), or of the template by its path there
        script = next((p for p in ((here / args[0]).resolve(), (w / args[0]).resolve(), (SRC / kit / args[0]).resolve())
                       if p.is_file()), None) if args else None
        if not script or not (script.is_relative_to(w.resolve()) or script.is_relative_to((SRC / kit).resolve())):
            raise ToolError("Give a script of the working copy or of the template (its path there) first.")
        cmd = _cmd([program, script, *args[1:]], kit, w)
    else:
        raise ToolError('program is "node", "python", "bash" or "npm".')
    env = _env(kit, w)
    await asyncio.to_thread(_sync_media, _pdir(w, kit))

    def run():
        seat = _seat()  # its scripts may render: one heavy job at a time, like the exports
        try:
            return _run(cmd, here, 3600, env)
        finally:
            seat.close()

    try:
        out = await asyncio.to_thread(run)
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        raise ToolError(str(e)) from None
    return out[-6000:] or "(done, no output)"


def _deliver(src: Path, title: str, name: str) -> str:
    out_dir = Path.cwd() / "output"
    out_dir.mkdir(exist_ok=True)
    stem = _slug(title or name)
    dest, n = out_dir / f"{stem}{src.suffix}", 2
    while dest.exists():
        dest, n = out_dir / f"{stem}-{n}{src.suffix}", n + 1
    shutil.copy2(src, dest)
    rel = str(dest.relative_to(Path.cwd()))
    try:
        works.record(Path.cwd(), rel, title=title or None)
    except Exception:  # noqa: BLE001 — listing the films registers it anyway
        pass
    return rel


@mcp.tool(structured_output=False)
async def kit_deliver(name: str, file: str, title: str = "") -> str:
    """Hand over a video a template's own script rendered (e.g. its "final" render with sound and loudness, run
    with kit_run): file is its path in the working copy's Remotion project (or in the working copy); it is copied
    into output/ and onto the project's films."""
    w = _work(name)
    meta = w / ".kaipai-kit.json"
    kit = json.loads(meta.read_text(encoding="utf-8"))["kit"] if meta.exists() else ""
    f = (_pdir(w, kit) / file).resolve() if kit else w / file
    if kit and not f.is_file():
        f = (w / file).resolve()
    if not kit or not f.is_file() or not f.is_relative_to(w.resolve()):
        raise ToolError(f"No file {file!r} in the working copy {name!r}.")
    if f.suffix.lower() not in (".mp4", ".mov", ".webm", ".m4v"):
        raise ToolError("Only a video file (.mp4, .mov, .webm).")
    return json.dumps({"video": await asyncio.to_thread(_deliver, f, title, name)}, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run()
