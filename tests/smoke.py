"""Smoke test: does 开拍's kernel work on this computer (Linux, macOS, Windows)? No account or key needed.

    python tests/smoke.py

Runs in a temporary LEV_HOME: detects the computer, makes test footage (with a Chinese file name), indexes it,
proposes a cut with a caption, renders the preview and exports the final video, transcribes a clip, starts
every built-in plugin over MCP, and calls the web API. Exits 1 on the first failure. GitHub Actions runs it on
all three systems (.github/workflows/ci.yml).
"""

import asyncio
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path

HOME = Path(tempfile.mkdtemp(prefix="lev-smoke-"))
os.environ["LEV_HOME"] = str(HOME / "lev")
os.environ.setdefault("LEV_WHISPER_MODEL", "tiny")  # small download; the pipeline is the same
if os.environ.get("SMOKE_INSTALLED"):  # test the desktop build: its Python, its compiled lev, its ffmpeg
    from lev import desktop
    desktop._setup()
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

STEPS: list[tuple[str, float]] = []


def step(name):
    def wrap(fn):
        t = time.time()
        print(f"\n== {name}", flush=True)
        try:
            out = fn()
        except Exception:
            traceback.print_exc()
            print(f"FAILED: {name}", flush=True)
            sys.exit(1)
        STEPS.append((name, time.time() - t))
        print(f"ok ({time.time() - t:.1f}s)", flush=True)
        return out
    return wrap


@step("import every module")
def _():
    import lev
    print("lev from", lev.__file__, "· compiled" if lev.COMPILED else "· source")
    import importlib
    for m in ["lev.cli", "lev.server", "lev.cut", "lev.media_index", "lev.transcript", "lev.system", "lev.plugins",
              "lev.locks", "lev.machine", "lev.desktop", "lev.projects", "lev.workflows", "lev.core.claude_sdk",
              "lev.core.litellm_loop", "lev.core.providers"]:
        importlib.import_module(m)


@step("detect this computer")
def info():
    from lev import system
    i = system.detect()
    hw = i["hardware"]
    print(f"{hw['os']} {hw['arch']} · {hw['cpu']} · {hw['cores']} cores · RAM {hw['ram_mb']} MB "
          f"(free {hw['ram_free_mb']}) · disk free {hw['disk_free_mb']} MB · GPUs {hw['gpus']}")
    for t, x in i["tools"].items():
        print(f"  {t:<8} {'yes' if x['found'] else 'no ':<4} {x['version'][:60]}")
    assert hw["cores"] >= 1 and hw["ram_mb"], "hardware not detected"
    assert i["tools"]["ffmpeg"]["found"] and i["tools"]["ffprobe"]["found"], "ffmpeg not found"
    assert not i["tools"]["ffmpeg"].get("missing"), f"this ffmpeg can't do: {i['tools']['ffmpeg']['missing']}"
    return i


@step("lock a file (whole-machine lock)")
def _():
    from lev import locks
    p = HOME / "test.lock"
    with open(p, "w") as a, open(p, "w") as b:
        locks.lock(a)
        try:
            locks.lock(b, blocking=False)
        except BlockingIOError:
            pass  # held by a: right (fcntl allows it again from the same process on Linux/macOS, so either is fine)


@step("make a project with test footage (Chinese file names)")
def project():
    from lev import projects
    p = projects.new_project()
    work = Path(p["path"]) if "path" in p else projects.project_dir(p["id"])
    media = work / "media"
    media.mkdir(parents=True, exist_ok=True)
    ff = ["ffmpeg", "-v", "error", "-y"]
    subprocess.run(ff + ["-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=4",
                         "-f", "lavfi", "-i", "sine=frequency=440:duration=4",
                         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                         str(media / "测试 片段.mp4")], check=True)
    subprocess.run(ff + ["-f", "lavfi", "-i", "testsrc=size=1080x1350", "-frames:v", "1",
                         str(media / "照片.png")], check=True)
    return work


@step("index the footage (picture descriptions skipped: no login here)")
def _():
    from lev import core, media_index

    async def no_describe(*a, **k):
        raise RuntimeError("skipped in the smoke test")
    core.describe_media = no_describe
    media_index.sync(project, "zh")
    overview = media_index.overview_file(project).read_text(encoding="utf-8")
    print(overview)
    assert "测试 片段.mp4" in overview and "照片.png" in overview, "files missing from .lev/media.md"


@step("propose a cut (caption with Chinese) and render the preview")
def version():
    from lev import cut
    v = cut.propose(project, {
        "title": "冒烟测试", "note": "测试", "aspect": "9:16",
        "segs": [{"id": "c1", "src": "media/测试 片段.mp4", "in": 0.5, "dur": 2, "speed": 1, "fit": "blur",
                  "text": "你好，开拍", "why": "测试"},
                 {"id": "c2", "src": "media/照片.png", "dur": 1.5, "fit": "cover", "move": "in", "why": "测试"}]})
    print(json.dumps(v, ensure_ascii=False)[:400])
    assert not v.get("errors"), v
    pv = project / v["preview"]
    assert pv.is_file() and pv.stat().st_size > 1000, f"no preview at {pv}"
    return v


@step("export the final video")
def _():
    from lev import cut
    r = cut.export(project, version["version"])
    out = project / r["file"]
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                            "-of", "json", str(out)], capture_output=True, text=True, encoding="utf-8", check=True)
    d = json.loads(probe.stdout)
    print(r["file"], d)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (1080, 1920), "wrong size"
    assert abs(float(d["format"]["duration"]) - 3.5) < 0.3, "wrong length"


@step("transcribe a clip (faster-whisper tiny)")
def _():
    from lev import transcript
    t = transcript.transcribe(project, "media/测试 片段.mp4", project / "media" / "测试 片段.mp4", 4.0)
    print(json.dumps(t, ensure_ascii=False)[:300])  # a sine tone: no words expected, the point is that it runs
    assert transcript.transcript_file(project, "media/测试 片段.mp4").is_file(), "transcript not saved"


@step("start every built-in plugin over MCP and list its tools")
def _():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    from lev import plugins
    servers, tools = plugins.load_plugins(sys.executable)
    print("enabled:", list(servers))

    async def one(name, cfg):
        p = StdioServerParameters(command=cfg["command"], args=cfg.get("args", []),
                                  env={**os.environ, **(cfg.get("env") or {})}, cwd=str(project))
        async with stdio_client(p) as (r, w), ClientSession(r, w) as s:
            await asyncio.wait_for(s.initialize(), 60)
            return [t.name for t in (await s.list_tools()).tools]

    for name, cfg in servers.items():
        got = asyncio.run(one(name, cfg))
        print(f"  {name}: {got}")
        assert got, f"{name} has no tools"


@step("web API: /api/system, /api/plugins, /api/projects")
def _():
    from fastapi.testclient import TestClient

    from lev.server import create_app
    c = TestClient(create_app())
    for path in ("/api/system", "/api/plugins", "/api/projects", "/api/changelog"):
        r = c.get(path)
        print(path, r.status_code)
        assert r.status_code == 200, r.text[:300]


@step("command line: lev --help")
def _():
    from lev import module_args
    r = subprocess.run([sys.executable, *module_args("lev.cli", "--help")], capture_output=True, text=True,
                       encoding="utf-8")
    print(r.stdout[:200])
    assert r.returncode == 0 and "Usage" in r.stdout


print("\nAll steps passed:")
for n, s in STEPS:
    print(f"  {s:6.1f}s  {n}")
