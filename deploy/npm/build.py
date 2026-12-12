"""打 npm 包：开拍本身（编译后的字节码，不带 .py 源码）+ 构建好的网页 + 启动器 bin/kaipai.js。

    .venv/bin/python deploy/npm/build.py [--version 0.3.0] [--out build/npm]

结果：<out>/kaipai-npm.tgz（npm install -g 这个文件就能装）、<out>/kaipai-npm.json（{version, changelog}：
网页和 kaipai update 拿它判断有没有新版本），<out>/pkg/ 是打包前的文件夹。两个文件都传到 kaipai-app 的 Release v<版本>。
包里：
    bin/kaipai.js        启动器：第一次运行时准备 Python 3.12 环境（uv）、装依赖、没有 ffmpeg 就下载一个，然后启动开拍
    app/lev/             开拍：.py 都编译成同名 .pyc（不放源码）；插件市场里要拷给用户的插件源码（plugins/market/*/*.py）照旧
    app/lev/_dist.json   {"dist": "npm", "version"}：开拍据此知道自己是 npm 装的（使用数据、升级用）
    app/web/             web/dist
    app/requirements.txt pyproject 的依赖，版本钉成开发环境里正在用的
字节码只认 Python 3.12，所以要用 3.12 的 Python 来跑这个脚本（开发目录的 .venv 就是）。
"""

import argparse
import compileall
import json
import re
import shutil
import subprocess
import sys
import tomllib
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PY = (3, 12)
KEEP_SOURCE = ["plugins/market/*/*.py"]  # 拷给用户、按源码运行的插件


def requirements() -> str:
    deps = tomllib.loads((REPO / "pyproject.toml").read_text("utf-8"))["project"]["dependencies"]
    out = []
    for d in deps:
        name = re.split(r"[<>=!~\[ ;]", d, maxsplit=1)[0]
        try:
            out.append(f"{name}=={version(name)}")
        except PackageNotFoundError:
            out.append(d)
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="0.3.0")
    ap.add_argument("--out", default=str(REPO / "build" / "npm"))
    a = ap.parse_args()
    if sys.version_info[:2] != PY:
        sys.exit(f"run this with Python {PY[0]}.{PY[1]} (the bytecode only works on that version)")
    web = REPO / "web" / "dist"
    if not (web / "index.html").is_file():
        sys.exit("build the web page first: (cd web && npm run build)")
    out = Path(a.out)
    pkg = out / "pkg"
    shutil.rmtree(pkg, ignore_errors=True)
    app = pkg / "app"

    shutil.copytree(REPO / "lev", app / "lev", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.rmtree(app / "lev" / "hosted" / "static" / "wall", ignore_errors=True)  # the web version's video wall (~1.1 MB): servers run from the repository
    keep = {p for g in KEEP_SOURCE for p in (app / "lev").glob(g)}
    if not compileall.compile_dir(app / "lev", quiet=1, legacy=True, workers=0):
        sys.exit("compile failed")
    for p in (app / "lev").rglob("*.py"):
        if p not in keep:
            p.unlink()
    for p in keep:  # 这些按源码用，不需要 .pyc
        p.with_suffix(".pyc").unlink(missing_ok=True)
    (app / "lev" / "_dist.json").write_text(json.dumps({"dist": "npm", "version": a.version}) + "\n", "utf-8")
    shutil.copytree(web, app / "web")
    (app / "requirements.txt").write_text(requirements(), "utf-8")

    shutil.copytree(HERE / "bin", pkg / "bin")
    shutil.copy(HERE / "README.md", pkg / "README.md")
    meta = json.loads((HERE / "package.json").read_text("utf-8"))
    meta["version"] = a.version
    (pkg / "package.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", "utf-8")

    npm = shutil.which("npm") or "npm"
    for old in out.glob("kaipai-*.tgz"):
        old.unlink()
    subprocess.run([npm, "pack", "--pack-destination", str(out.resolve())], cwd=pkg, check=True,
                   shell=sys.platform == "win32", stdout=subprocess.DEVNULL)
    tgz = out / f"kaipai-{a.version}.tgz"
    tgz.replace(out / "kaipai-npm.tgz")
    changelog = json.loads((REPO / "lev" / "changelog.json").read_text("utf-8"))
    (out / "kaipai-npm.json").write_text(json.dumps({"version": a.version, "changelog": changelog}, ensure_ascii=False) + "\n", "utf-8")
    print(out / "kaipai-npm.tgz", f"{(out / 'kaipai-npm.tgz').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
