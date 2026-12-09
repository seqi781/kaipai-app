"""在线更新：检查 GitHub 上有没有新版本，用户点「更新」后在后台拉取并重启服务。

- 「当前版本」= 服务启动时的 git 提交（不是磁盘上的，磁盘可能已经拉过但还没重启）。
- 只有 GitHub 上的新版本带了新的更新日志（lev/changelog.json 里多出的条目）才算「有新版本」，
  只改文档之类的提交不打扰用户，下次更新时一起带上。
- 更新脚本 deploy/update.sh 用 systemd-run 单独跑，重启服务时不会被一起杀掉；日志在 ~/lev/update.log。

npm 版（lev.DIST，deploy/npm/build.py 打的包）另一套：
- 新版本 = kaipai-app 最新 Release 里的 kaipai-npm.json（{version, changelog}），版本号更大、带了新的更新日志才算；
- 「当前版本」就是包的版本号（放在 commit 字段里，网页拿它判断更新完了没有）；
- 更新 = 写下 ~/lev/runtime/update.json（新包的网址、端口），服务以 75 退出；启动器 bin/kaipai.js
  照看着服务，看到 75 就 npm install -g 新包、用新包在同一个端口重新启动（失败就重启旧的，日志里写 LEV_UPDATE_FAILED）。
"""

import json
import os
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

from .. import COMPILED, DIST
from ..projects import LEV_HOME

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "deploy" / "update.sh"
LOG = LEV_HOME / "update.log"
UNIT = "lev-update"
CHECK_EVERY = 60  # 秒；每次刷新网页都会问，但 60 秒内只真正查一次 GitHub
NPM = DIST.get("dist") == "npm"
NPM_RELEASES = os.environ.get("KAIPAI_RELEASES") or "https://github.com/seqi781/kaipai-app/releases"
NPM_REQUEST = LEV_HOME / "runtime" / "update.json"
RESTART_CODE = 75  # bin/kaipai.js: "update me and start again"


class UpdateError(Exception):
    """code: dirty / running / unavailable（前端按 code 显示中英文提示）"""

    def __init__(self, code: str, detail: str = ""):
        super().__init__(detail or code)
        self.code, self.detail = code, detail


def _git(*args: str, timeout: int = 30) -> str:
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or f"git {args[0]} failed")
    return r.stdout.strip()


def _changelog_at(rev: str) -> list[dict]:
    try:
        return json.loads(_git("show", f"{rev}:lev/changelog.json"))
    except (RuntimeError, ValueError):
        return []


try:
    if COMPILED or DIST:
        raise RuntimeError("installed build")  # updates itself another way, not with git
    RUNNING = _git("rev-parse", "HEAD")
except Exception:  # 不是 git 仓库（比如打包安装），就不支持在线更新
    RUNNING = ""
if RUNNING:
    RUNNING_CHANGELOG = _changelog_at(RUNNING)
else:  # desktop build: the changelog it was built with
    try:
        RUNNING_CHANGELOG = json.loads((Path(__file__).resolve().parents[1] / "changelog.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        RUNNING_CHANGELOG = []

_cache: dict = {"at": 0.0, "data": None}


def version() -> dict:
    return {"commit": DIST.get("version", "") if NPM else RUNNING[:7],
            "changelog_id": RUNNING_CHANGELOG[0]["id"] if RUNNING_CHANGELOG else ""}


def _ver(v: str) -> tuple:
    try:
        return tuple(int(x) for x in v.lstrip("v").split("."))
    except ValueError:
        return ()


def _npm_check(data: dict) -> None:
    current = DIST.get("version", "")
    data["current"] = current
    try:
        req = urllib.request.Request(f"{NPM_RELEASES}/latest/download/kaipai-npm.json", headers={"User-Agent": "kaipai"})
        with urllib.request.urlopen(req, timeout=15) as r:
            info = json.loads(r.read())
        latest = str(info.get("version", ""))
        known = {e.get("id") for e in RUNNING_CHANGELOG}
        entries = [e for e in info.get("changelog") or [] if isinstance(e, dict) and e.get("id") not in known]
        data.update(latest=latest, entries=entries, available=_ver(latest) > _ver(current) and bool(entries))
    except Exception as e:  # noqa: BLE001
        data["error"] = str(e)[:300]


def check() -> dict:
    if _cache["data"] is not None and time.monotonic() - _cache["at"] < CHECK_EVERY:
        return _cache["data"]
    data = {"available": False, "current": RUNNING[:7]}
    if NPM:
        _npm_check(data)
    if RUNNING:
        try:
            _git("fetch", "-q", "origin", "master", timeout=20)
            latest = _git("rev-parse", "origin/master")
            behind = int(_git("rev-list", "--count", f"{RUNNING}..{latest}"))
            known = {e.get("id") for e in RUNNING_CHANGELOG}
            entries = [e for e in _changelog_at(latest) if e.get("id") not in known]
            data.update(latest=latest[:7], behind=behind, entries=entries,
                        available=behind > 0 and bool(entries))
        except Exception as e:
            data["error"] = str(e)[:300]
    _cache.update(at=time.monotonic(), data=data)
    return data


def _unit_active() -> bool:
    r = subprocess.run(["systemctl", "is-active", "--quiet", UNIT])
    return r.returncode == 0


def _npm_start() -> None:
    if not os.environ.get("KAIPAI_LAUNCHER"):
        raise UpdateError("unavailable", "Not started by the kaipai command")
    if NPM_REQUEST.exists():
        raise UpdateError("running")
    latest = (_cache["data"] or check()).get("latest") or ""
    if not latest:
        raise UpdateError("unavailable", "No newer version found")
    NPM_REQUEST.parent.mkdir(parents=True, exist_ok=True)
    NPM_REQUEST.write_text(json.dumps({"version": latest, "url": f"{NPM_RELEASES}/download/v{latest}/kaipai-npm.tgz",
                                       "port": os.environ.get("KAIPAI_PORT", "")}), encoding="utf-8")
    _cache["data"] = None
    # answer the request first, then hand over to the launcher
    threading.Timer(0.5, lambda: os._exit(RESTART_CODE)).start()


def start() -> None:
    if NPM:
        return _npm_start()
    if not RUNNING or not SCRIPT.exists():
        raise UpdateError("unavailable", "Not a git checkout")
    if _unit_active():
        raise UpdateError("running")
    if _git("status", "--porcelain", "--untracked-files=no"):
        raise UpdateError("dirty")
    env = [f"--setenv={k}={os.environ[k]}" for k in ("HOME", "LEV_HOME", "PATH") if k in os.environ]
    subprocess.run(["systemd-run", f"--unit={UNIT}", "--collect", "--quiet", *env,
                    "/bin/bash", str(SCRIPT)], check=True, timeout=30)
    _cache["data"] = None


def status() -> dict:
    try:
        tail = LOG.read_text(encoding="utf-8").splitlines()[-15:]
    except OSError:
        tail = []
    return {"running": NPM_REQUEST.exists() if NPM else _unit_active(),
            "failed": any("LEV_UPDATE_FAILED" in l for l in tail),
            "log": tail}
