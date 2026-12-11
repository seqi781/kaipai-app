"""BrewReel plugin (MCP server, market plugin "brewreel"; run as a script with 开拍's Python): whole videos from
精酿 BrewReel (https://github.com/Finderchangchang/brewreel, Apache-2.0, by 柳伟杰 Liu Weijie and contributors).

BrewReel is a finished engine: the agent only fills in a form (a storyboard of ready-made shots, a scene file, or a
lesson file) and BrewReel checks it (its own rules, advertising-law and industry rules, layout, blank frames), adds
music cut to the shots, renders it with its own Remotion and hands back an MP4 only when every check passes.
  promo   storyboard.json -> a vertical product promo (9:16, 15-45 s): cards / quiz / journey recipes, 6 industries
  scene   scene.json      -> a short in one of its looks (cut paper, impressionist, mural, editorial …), 9:16 or 16:9
  lesson  lesson.json     -> a 16:9 lesson (20 layouts, 4 themes; narrated)

The engine is not shipped with 开拍: installing the plugin clones it at the commit below into <plugin>/upstream and
installs what it needs there (its Node packages and headless browser, a Python venv for its music).

  python server.py --root <plugin folder>                 serve (MCP), in the project folder
  python server.py --root <plugin folder> --setup STEP    install: fetch | node | python
"""

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "https://github.com/Finderchangchang/brewreel.git"
COMMIT = "217eb1f9c6c047b908bfa95ec03f729bec1247ce"  # v0.16.0, read before pinning: update by hand, never "latest"
PY_PACKAGES = ["numpy", "scipy", "imageio-ffmpeg"]
TIMEOUT = 60 * 60  # one render, seconds (a 30 s promo takes about 10-15 min on a 4-core server without a GPU)

args = sys.argv[1:]
ROOT = Path(args[args.index("--root") + 1]).resolve() if "--root" in args else Path(__file__).parent
UP = ROOT / "upstream"
PY = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


# ---------- install ----------

def _run(cmd: list, cwd: Path) -> None:
    print("$ " + " ".join(map(str, cmd)), flush=True)
    r = subprocess.run([str(c) for c in cmd], cwd=cwd)
    if r.returncode != 0:
        raise SystemExit(f"failed ({r.returncode}): {' '.join(map(str, cmd))}")


def setup(step: str) -> None:
    if step == "fetch":  # the pinned commit only, no history
        if UP.exists():
            shutil.rmtree(UP)
        UP.mkdir(parents=True)
        _run(["git", "init", "-q"], UP)
        _run(["git", "remote", "add", "origin", REPO], UP)
        _run(["git", "fetch", "-q", "--depth", "1", "origin", COMMIT], UP)
        _run(["git", "checkout", "-q", "FETCH_HEAD"], UP)
    elif step == "node":
        npm = shutil.which("npm") or "npm"
        _run([npm, "install", "--no-audit", "--no-fund", "--loglevel=error"], UP / "template")
        # its headless browser goes into template/node_modules/.remotion, where BrewReel looks for it
        _run([shutil.which("npx") or "npx", "remotion", "browser", "ensure"], UP / "template")
    elif step == "python":  # its music (scripts/make_bgm.py) needs numpy / scipy
        _run([sys.executable, "-m", "venv", str(ROOT / ".venv")], ROOT)
        _run([PY, "-m", "pip", "install", "-q", *PY_PACKAGES], ROOT)
    else:
        raise SystemExit(f"unknown setup step {step!r}: fetch | node | python")
    print(f"BrewReel {step}: done", flush=True)


if "--setup" in args:
    setup(args[args.index("--setup") + 1])
    raise SystemExit(0)


# ---------- serve ----------

from mcp.server.mcpserver import MCPServer  # noqa: E402
from mcp.server.mcpserver.exceptions import ToolError  # noqa: E402

from lev import locks, machine, works  # noqa: E402
from lev.projects import LEV_HOME  # noqa: E402

mcp = MCPServer("brewreel")


def _seat():
    """The machine-wide export queue shared with 开拍's own exports (lev/cut.py export)."""
    LEV_HOME.mkdir(parents=True, exist_ok=True)
    return locks.seat([LEV_HOME / ("render.lock" if i == 0 else f"render-{i}.lock")
                       for i in range(machine.max_exports())])

# what brewreel_guide can show: name -> (Chinese file, English file or None)
DOCS = {
    "skill": ("SKILL.md", "SKILL.en.md", "the whole promo workflow, hard rules, common mistakes, a full example"),
    "shots": ("shots.md", "shots.en.md", "every shot type of a promo storyboard and its params (long: ask a section)"),
    "brief": ("brief-template.md", None, "what to ask the user for before writing a promo"),
    "features": ("docs/features.md", "docs/features.en.md", "meta.tweak, backgrounds, themes, data charts"),
    "themes": ("styles/cards/THEMES.md", None, "the colour themes of the cards recipe"),
    "cards": ("styles/cards/STYLE.md", "styles/cards/STYLE.en.md", "the cards recipe (default)"),
    "quiz": ("styles/quiz/STYLE.md", "styles/quiz/STYLE.en.md", "the quiz recipe"),
    "journey": ("styles/journey/STYLE.md", "styles/journey/STYLE.en.md", "the journey recipe (a character walks)"),
    "scene": ("docs/scene.md", "docs/scene.en.md", "scene.json: write what each screen says, the engine draws it"),
    "lesson": ("lesson/SKILL-lesson.md", None, "lesson.json: a 16:9 lesson"),
    "custom": ("docs/custom-shot.md", "docs/custom-shot.en.md", "a shot you write yourself (strong models only)"),
    "limitations": ("docs/limitations.md", "docs/limitations.en.md", "what it cannot do"),
}
KINDS = {  # kind -> (script, accepts --no-voice, accepts --stills)
    "promo": ("scripts/make.mjs", True, True),
    "scene": ("scripts/scene/make-scene.mjs", True, False),
    "lesson": ("scripts/lesson/make-lesson.mjs", False, True),
}
SAFE = re.compile(r"[^\w一-鿿-]+")


def _need_engine() -> None:
    if not (UP / "template" / "node_modules").is_dir():
        raise ToolError("The BrewReel engine is not installed: reinstall the plugin (Plugins page) and try again.")


def _doc_file(name: str, lang: str) -> Path:
    zh, en, _ = DOCS[name]
    if lang == "en" and en and (UP / en).is_file():
        return UP / en
    return UP / zh


def _sections(text: str) -> list[tuple[int, str, int]]:
    """(level, title, offset) of every markdown heading outside code blocks."""
    out, fence, pos = [], False, 0
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else re.match(r"(#{1,4})\s+(.+)", line)
        if m:
            out.append((len(m.group(1)), m.group(2).strip(), pos))
        pos += len(line)
    return out


@mcp.tool(structured_output=False)
async def brewreel_guide(doc: str = "", section: str = "", lang: str = "zh") -> str:
    """BrewReel's own instructions, to read before writing a storyboard / scene / lesson for brewreel_make.
    doc: "" lists the documents and examples; a document name (skill, shots, brief, features, themes, cards, quiz,
    journey, scene, lesson, custom, limitations) shows its outline and beginning; "example:<name>" shows an example
    file that passes the checks (example:ledger, example:food, example:scene/d-cutpaper, example:lesson/sample-tech …,
    the list is in doc "").
    section: a heading of that document (or part of it): shows that section whole.
    lang: "zh" (default; the originals) or "en" where an English version exists.
    The documents are written for an agent with a shell: where they say to run `node <SKILL>/scripts/make.mjs …`,
    `make-scene.mjs` or `make-lesson.mjs`, call brewreel_make instead; files they mention under <SKILL>/ can be read
    here (doc "example:…") — do not write into the engine's folder."""
    _need_engine()
    doc = doc.strip()
    if not doc:
        lines = ["BrewReel documents (brewreel_guide doc=NAME):"]
        lines += [f"  {k}: {v[2]}" for k, v in DOCS.items()]
        ex = sorted(str(p.relative_to(UP / "examples").with_suffix(""))
                    for p in (UP / "examples").rglob("*.json")
                    if "review" not in p.name and "_src" not in p.parts and "assets" not in p.parts)
        lines.append("Examples (doc=example:NAME): " + ", ".join(ex))
        lines.append("Start with doc skill (promo), scene or lesson; for a promo, doc brief says what to ask for.")
        return "\n".join(lines)
    if doc.startswith("example:"):
        f = (UP / "examples" / (doc[8:].strip() + ".json")).resolve()
        if not f.is_relative_to((UP / "examples").resolve()) or not f.is_file():
            raise ToolError(f"No example {doc[8:]!r}: see brewreel_guide doc \"\" for the list.")
        return f.read_text(encoding="utf-8")[:40000]
    if doc not in DOCS:
        raise ToolError(f"No document {doc!r}; have: {', '.join(DOCS)}, example:NAME.")
    text = _doc_file(doc, lang).read_text(encoding="utf-8")
    heads = _sections(text)
    if section:
        key = section.strip().lstrip("#").strip().casefold()
        for i, (level, title, start) in enumerate(heads):
            if key in title.casefold():
                end = next((s for lv, _, s in heads[i + 1:] if lv <= level), len(text))
                part = text[start:end]
                return part[:30000] + ("\n… (cut: ask a smaller section)" if len(part) > 30000 else "")
        raise ToolError(f"No section {section!r} in {doc}; its headings: "
                        + "; ".join(t for _, t, _ in heads[:80]))
    outline = "\n".join("  " * (lv - 1) + "- " + t for lv, t, _ in heads)
    return (f"{doc} ({len(text)} characters). Outline (ask a section by its heading):\n{outline}\n\n"
            f"Beginning:\n{text[:8000]}")


def _slug(name: str) -> str:
    s = SAFE.sub("-", name.strip()).strip("-")[:40]
    return s or "brewreel"


def _unique(path: Path) -> Path:
    n, out = 2, path
    while out.exists():
        out = path.with_name(f"{path.stem} ({n}){path.suffix}")
        n += 1
    return out


@mcp.tool(structured_output=False)
async def brewreel_make(kind: str, spec: dict, name: str, voice: str = "none",
                        stills: list[float] | None = None) -> str:
    """Make a whole video with BrewReel from a filled-in form, on this computer. Read brewreel_guide first.
    kind: "promo" (spec = storyboard.json: meta + shots; vertical product promo), "scene" (spec = scene.json: what
    each screen says; a styled short) or "lesson" (spec = lesson.json; a 16:9 lesson).
    spec: the JSON itself. Pictures it uses are project files written as "media/…" (product screenshots, logos,
    backgrounds).
    name: the video's name (also the file name in output/).
    voice: "none" (default: no narration; captions and music only; a lesson always has a voice, "mock" there),
    "mock" (a placeholder tone in place of each line of narration: checks the timing, not for the user's film).
    stills: promo / lesson only: seconds to render as single frames instead of the film (quick check of a few shots).
    BrewReel checks everything first (its rules, advertising-law and industry rules for meta.industry, layout, blank
    frames) and hands back a film only when all pass; otherwise this fails with its report: fix the spec and call
    again. Rendering is slow: a 30 s promo takes about 10-15 minutes here. The finished film is copied into output/
    (it then shows among the project's finished videos); the contact sheet of its frames is returned to look at."""
    _need_engine()
    if kind not in KINDS:
        raise ToolError(f"kind must be one of {', '.join(KINDS)}")
    if voice not in ("none", "mock"):
        raise ToolError('voice must be "none" or "mock"')
    if not isinstance(spec, dict) or not spec:
        raise ToolError("spec must be the storyboard / scene / lesson JSON object")
    project = Path.cwd()
    slug = _slug(name)
    work = project / ".lev" / "brewreel" / slug
    out = work / "out"
    work.mkdir(parents=True, exist_ok=True)
    # BrewReel resolves pictures relative to the spec's folder: "media/…" reaches the project's media/ via a link
    media = work / "media"
    if not os.path.lexists(media) and (project / "media").is_dir():
        media.symlink_to(project / "media", target_is_directory=True)
    spec_file = work / f"{kind}.json"
    spec_file.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    script, no_voice, can_stills = KINDS[kind]
    cmd = ["node", str(UP / script), str(spec_file), "--out", str(out)]
    if voice == "mock" or (kind == "lesson"):
        cmd += ["--voice-provider", "mock"]
    elif no_voice:
        cmd += ["--no-voice"]
    if stills:
        if not can_stills:
            raise ToolError(f"stills are for promo and lesson, not {kind}")
        cmd += ["--stills", ",".join(f"{float(s):g}" for s in stills[:12])]
    env = {**os.environ, "PYTHON": str(PY) if PY.exists() else sys.executable,
           "BREWREEL_TTS_CACHE": str(ROOT / ".cache" / "tts")}
    if PY.exists():  # some of its scripts call plain `python` (for imageio_ffmpeg): let that be its venv's
        env["PATH"] = str(PY.parent) + os.pathsep + env.get("PATH", "")
    if shutil.which("ffmpeg"):
        env["FFMPEG"] = shutil.which("ffmpeg")
    def render():
        seat = _seat()  # one heavy render at a time with 开拍's own exports (a small machine runs out of memory)
        try:
            return subprocess.run(cmd, cwd=UP, env=env, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=TIMEOUT, stdin=subprocess.DEVNULL)
        finally:
            seat.close()

    try:
        r = await asyncio.to_thread(render)
    except subprocess.TimeoutExpired:
        raise ToolError(f"BrewReel did not finish within {TIMEOUT // 60} minutes.") from None
    log = (r.stdout or "") + (r.stderr or "")
    report = out / "report.txt"
    rep = report.read_text(encoding="utf-8", errors="replace") if report.is_file() else ""
    if stills:
        shots = sorted(str(p.relative_to(project)) for p in (out / "check").glob("*.png")) if (out / "check").is_dir() else []
        if r.returncode != 0 or not shots:
            raise ToolError(f"BrewReel failed (exit {r.returncode}).\n{(rep or log)[-6000:]}")
        return json.dumps({"stills": shots, "report": rep[-3000:]}, ensure_ascii=False, indent=1)
    m = re.findall(r"交付：(.+\.mp4)", log)
    film = Path(m[-1].strip()) if m else out / "video.mp4"
    if r.returncode != 0 or not film.is_file():
        raise ToolError(f"BrewReel made no film (exit {r.returncode}): fix the spec and call again.\n"
                        + (rep or log)[-8000:])
    (project / "output").mkdir(exist_ok=True)
    dest = _unique(project / "output" / f"{slug}.mp4")
    shutil.copy2(film, dest)
    try:  # onto the project's films (listing them would register it later anyway)
        works.record(project, str(dest.relative_to(project)), title=name)
    except Exception:  # noqa: BLE001
        pass
    sheet = next((p for p in (out / "sheet.png", out / "sheet.jpg") if p.is_file()), None)
    return json.dumps({"video": str(dest.relative_to(project)),
                       "contact_sheet": str(sheet.relative_to(project)) if sheet else None,
                       "report": rep[-3000:]}, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    mcp.run()
