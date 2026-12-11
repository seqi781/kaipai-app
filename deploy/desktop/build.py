"""Build the desktop folder of 开拍 for the computer this runs on (Linux, macOS or Windows), then pack it.

    python deploy/desktop/build.py [--out build/desktop] [--keep]

Needs: uv (to get a standalone Python), a C compiler (Nuitka compiles lev into one native module, so the
source isn't shipped), web/dist already built (npm run build), internet (Python libraries, ffmpeg).

Result: <out>/Kaipai/ (python/, ffmpeg/, web/, launchers) and <out>/Kaipai-<os>-<arch>.tar.gz (.zip on Windows).
GitHub Actions runs this on all three systems (.github/workflows/desktop.yml).
"""

import argparse
import glob
import io
import os
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = "3.12"
WIN = os.name == "nt"
MAC = sys.platform == "darwin"
ARCH = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}[platform.machine().lower()]
OS = "windows" if WIN else "macos" if MAC else "linux"

# static ffmpeg builds with libass (captions), libx264, aac. GPL: a separate program we call, not linked in.
FFMPEG = {
    ("linux", "x64"): "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n9.1-latest-linux64-gpl-9.1.tar.xz",
    ("linux", "arm64"): "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n9.1-latest-linuxarm64-gpl-9.1.tar.xz",
    ("windows", "x64"): "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n9.1-latest-win64-gpl-9.1.zip",
    ("macos", "arm64"): ["https://ffmpeg.martin-riedl.de/download/macos/arm64/1795207104_9.1/ffmpeg.zip",
                         "https://ffmpeg.martin-riedl.de/download/macos/arm64/1795207104_9.1/ffprobe.zip"],
}
# what lev needs next to the compiled module (read at run time, not code)
DATA = ["prompts/*.md", "plugins/*/.claude-plugin/plugin.json", "plugins/marketplace.json",
        "plugins/market/*/*.py", "plugins/market/*/*.mjs", "plugins/market/*/*.json", "plugins/market/*/templates/*.tsx", "plugins/market/*/overlays/**/*", "plugins/*/notes/*.md", "plugins/*/sources.json", "changelog.json", "telemetry_cert.pem", "tutorial/tutorials.json", "tutorial/builtin/*/tutorial.json", "tutorial/builtin/*/media/*", "tutorial/builtin/*/lev/*/*.json"]

README = """开拍 (Kaipai)

打开 / Open
  Windows: 双击 Kaipai.cmd  ·  double-click Kaipai.cmd
  macOS:   双击 Kaipai.command（第一次：右键 → 打开）  ·  double-click Kaipai.command (first time: right-click → Open)
  Linux:   ./Kaipai

会在浏览器里打开开拍，只有这台电脑能访问；关掉黑色窗口就停止。
开拍 opens in your browser (only this computer can reach it); close the black window to stop it.

命令行 / Command line: lev (Windows: lev.cmd)
项目和设置在 ~/lev/ · Projects and settings are in ~/lev/

ffmpeg/ 是 FFmpeg（GPL），独立程序，来源见 ffmpeg/SOURCE.txt。
ffmpeg/ is FFmpeg (GPL), a separate program; where it came from: ffmpeg/SOURCE.txt.
"""


def log(s: str) -> None:
    print(f"[build] {s}", flush=True)


def run(*cmd, **kw) -> None:
    log(" ".join(map(str, cmd)))
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def out(*cmd) -> str:
    return subprocess.run([str(c) for c in cmd], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout.strip()


def python_runtime(dest: Path) -> Path:
    """A standalone Python (python-build-standalone, via uv) copied to dest. Returns its python."""
    run("uv", "python", "install", "--no-bin", PY)  # --no-bin: leave ~/.local/bin alone
    exe = Path(out("uv", "python", "find", "--managed-python", PY)).resolve()
    home = exe.parent if WIN else exe.parent.parent
    log(f"Python from {home}")
    shutil.copytree(home, dest, symlinks=True)
    for f in dest.rglob("EXTERNALLY-MANAGED"):
        f.unlink()  # it's our own copy: let pip install into it
    return dest / ("python.exe" if WIN else "bin/python3")


def compile_lev(py: Path, work: Path) -> Path:
    """lev → one native module (Nuitka), built with the same Python it will run on."""
    venv = work / "nuitka-venv"
    run(py, "-m", "venv", venv)
    vpy = venv / ("Scripts/python.exe" if WIN else "bin/python")
    run(vpy, "-m", "pip", "install", "-q", "nuitka==4.4.1", "ordered-set", "zstandard")
    src = work / "src"
    shutil.copytree(REPO / "lev", src / "lev", ignore=shutil.ignore_patterns("__pycache__", "market"))
    run(vpy, "-m", "nuitka", "--mode=module", "lev", "--include-package=lev",
        "--nofollow-import-to=lev.plugins.market", "--output-dir=" + str(work / "nuitka"),
        "--assume-yes-for-downloads", "--remove-output", "--no-pyi-file", cwd=src)
    built = [p for p in (work / "nuitka").iterdir() if p.is_file() and p.name.startswith("lev.")
             and p.suffix in (".so", ".pyd")]
    assert len(built) == 1, built
    return built[0]


def install(py: Path, module: Path) -> None:
    """The libraries from pyproject.toml, then the compiled lev and its data files instead of the source."""
    run(py, "-m", "pip", "install", "-q", "--no-cache-dir", "--no-warn-script-location", REPO)
    run(py, "-m", "pip", "uninstall", "-q", "-y", "lev")
    site = Path(out(py, "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"))
    leftover = site / "lev"
    if leftover.exists():
        shutil.rmtree(leftover)
    shutil.copy2(module, site / module.name)
    for pattern in DATA:
        for f in glob.glob(str(REPO / "lev" / pattern), recursive=True):
            if not Path(f).is_file():
                continue
            dst = site / "lev" / Path(f).relative_to(REPO / "lev")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
    assert not list((site / "lev").rglob("__init__.py")), "lev source left behind"


def ffmpeg(dest: Path) -> None:
    urls = FFMPEG.get((OS, ARCH))
    if not urls:
        log(f"no ffmpeg build for {OS}-{ARCH}: users install their own")
        return
    dest.mkdir(parents=True, exist_ok=True)
    names = ["ffmpeg.exe", "ffprobe.exe"] if WIN else ["ffmpeg", "ffprobe"]
    for url in [urls] if isinstance(urls, str) else urls:
        log(f"download {url}")
        # the macOS build site refuses Python's default User-Agent
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Kaipai-build"}),
                                      timeout=300).read()
        if url.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for m in z.namelist():
                    if Path(m).name in names:
                        (dest / Path(m).name).write_bytes(z.read(m))
        else:
            with tarfile.open(fileobj=io.BytesIO(data)) as t:
                for m in t.getmembers():
                    if Path(m.name).name in names and m.isfile():
                        (dest / Path(m.name).name).write_bytes(t.extractfile(m).read())
    for n in names:
        p = dest / n
        assert p.is_file(), f"{n} missing from the ffmpeg download"
        p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    (dest / "SOURCE.txt").write_text("FFmpeg (GPL): https://ffmpeg.org/ — source: https://ffmpeg.org/download.html\n"
                                     "Built by:\n" + "\n".join([urls] if isinstance(urls, str) else urls) + "\n",
                                     encoding="utf-8")


def launchers(app: Path) -> None:
    def script(name: str, fn: str) -> None:
        if WIN:
            (app / f"{name}.cmd").write_text(
                f'@echo off\r\n"%~dp0python\\python.exe" -P -c "from lev.desktop import {fn}; {fn}()" %*\r\n',
                encoding="utf-8")
            return
        # P: this script, through a symlink (~/.local/bin/lev → the install folder) if there is one
        text = ('#!/bin/sh\nP="$0"\n[ -L "$P" ] && P="$(readlink -f "$P" 2>/dev/null || readlink "$P")"\n'
                'D="$(cd "$(dirname "$P")" && pwd)"\n'
                f'exec "$D/python/bin/python3" -P -c "from lev.desktop import {fn}; {fn}()" "$@"\n')
        for n in ([name, f"{name}.command"] if MAC and name == "Kaipai" else [name]):
            p = app / n
            p.write_text(text, encoding="utf-8")
            p.chmod(0o755)
    script("Kaipai", "web")
    script("lev", "cli")
    (app / "README.txt").write_text(README, encoding="utf-8")


def pack(app: Path) -> Path:
    name = f"Kaipai-{OS}-{ARCH}"
    if WIN:
        dst = app.parent / f"{name}.zip"
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for f in app.rglob("*"):
                if f.is_file():
                    z.write(f, Path("Kaipai") / f.relative_to(app))
    else:
        dst = app.parent / f"{name}.tar.gz"
        with tarfile.open(dst, "w:gz", compresslevel=6) as t:
            t.add(app, "Kaipai")
    return dst


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--out", default=str(REPO / "build" / "desktop"))
    a.add_argument("--keep", action="store_true", help="keep the build folder (compiler output, venv)")
    a.add_argument("--no-pack", action="store_true")
    args = a.parse_args()
    root = Path(args.out).resolve()
    if root.exists():
        shutil.rmtree(root)
    app, work = root / "Kaipai", root / "work"
    app.mkdir(parents=True)
    web = REPO / "web" / "dist"
    assert (web / "index.html").is_file(), "build the web page first: cd web && npm ci && npm run build"

    py = python_runtime(app / "python")
    module = compile_lev(py, work)
    install(py, module)
    ffmpeg(app / "ffmpeg")
    shutil.copytree(web, app / "web")
    launchers(app)
    if not args.keep:
        shutil.rmtree(work)
    size = sum(f.stat().st_size for f in app.rglob("*") if f.is_file() and not f.is_symlink())
    log(f"{app}: {size / 2**20:.0f} MB")
    if not args.no_pack:
        dst = pack(app)
        log(f"{dst}: {dst.stat().st_size / 2**20:.0f} MB")


if __name__ == "__main__":
    main()
