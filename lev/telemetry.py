"""使用数据（第 1 步：只在本地生成，不上传）：从已有的本地记录里整理出改进开拍要用的统计，不含任何内容。

数据从哪来（都是开拍本来就记的，不另外埋点）：
- ~/lev/system.json：系统、CPU 核数、内存、显卡、剩余磁盘（分档）；
- ~/lev/llm.json：选的服务商和模型名（不含 Key）；
- 插件：哪些开着（内置和插件市场的写名字，自己装的只写 "custom"；不含 Key）；
- 每个项目：类别、是不是教程、素材个数 / 扩展名 / 总时长、剪辑版本数、成片数，
  每轮对话的结束方式、耗时、花费、调用了哪些工具和成败、错误分类、做出了几个版本 / 成片 / 素材。

不收：请求和回复的原文、剪辑单、文件名和路径、素材本身、转写文字、Key、错误原文（只留分类）。
项目 ID 用安装 ID 加盐取哈希，看不出项目名。

设置在 ~/lev/telemetry.json：{"install_id": 随机, "enabled": true, "sent": 上次发送时间, "notified": 告知过}；
环境变量 LEV_TELEMETRY=0 也能关。报告格式 lev.telemetry@1；以后加字段只加不改。

上传（upload_soon）：开拍启动时（命令行、网页）在后台每天最多发一次整份报告到 URL（这台服务器上的
deploy/telemetry/recv.py），HTTPS 只认随包发的自签证书 telemetry_cert.pem。发不出去就算了，下次启动再发。
只有安装版（编译版、npm 版）默认上传；源码运行的是开发者，要发得设 LEV_TELEMETRY=1。LEV_TELEMETRY_URL 可以换地址。
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import ssl
import threading
import time
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path

from . import projects, sessions
from .projects import LEV_HOME, PROJECTS_DIR

FORMAT = "lev.telemetry@1"
SETTINGS = LEV_HOME / "telemetry.json"
CHANGELOG = Path(__file__).resolve().parent / "changelog.json"
CERT = Path(__file__).resolve().parent / "telemetry_cert.pem"
URL = "https://61.111.252.156/v1/report"
EVERY = 24 * 3600


def _read(p: Path) -> dict:
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def settings() -> dict:
    """{"install_id", "enabled"}；第一次读时生成安装 ID（随机，不和账号、机器关联）。"""
    s = _read(SETTINGS)
    if not s.get("install_id"):
        s = {"install_id": uuid.uuid4().hex, "enabled": s.get("enabled", True), **{k: v for k, v in s.items() if k not in ("install_id", "enabled")}}
        _save(s)
    s.setdefault("enabled", True)
    return s


def _save(s: dict) -> None:
    try:
        LEV_HOME.mkdir(parents=True, exist_ok=True)
        SETTINGS.write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass


def _env() -> str:
    return os.environ.get("LEV_TELEMETRY", "").strip().lower()


def enabled() -> bool:
    if _env() in ("0", "off", "false", "no"):
        return False
    return bool(settings().get("enabled", True))


def uploads() -> bool:
    """这次运行会不会上传：开着，并且是安装版（桌面版或 npm 版；或 LEV_TELEMETRY=1 强制）。"""
    from . import INSTALLED
    return enabled() and (INSTALLED or _env() in ("1", "on", "true", "yes"))


def set_enabled(on: bool) -> None:
    s = settings()
    s["enabled"] = on
    _save(s)


# ---- 分类和分档：只留类别，不留原文 ----

def _bucket(v: float | None, edges: list[float], unit: str) -> str | None:
    if v is None:
        return None
    for e in edges:
        if v < e:
            return f"<{e:g}{unit}"
    return f">={edges[-1]:g}{unit}"


ERROR_KINDS = [  # (分类, 关键词)；按顺序，先匹配的算
    ("timeout", r"timed? ?out|timeout|超时"),
    ("rate_limit", r"rate.?limit|429|too many requests|quota|余额|insufficient"),
    ("auth", r"401|403|unauthori[sz]ed|forbidden|api.?key|invalid.*key|authenticat|登录"),
    ("network", r"connect|network|dns|ssl|getaddrinfo|unreachable|reset by peer|网络"),
    ("context", r"context (length|window)|too long|prompt is too long|maximum context"),
    ("not_found", r"not found|no such file|does not exist|enoent|找不到|不存在"),
    ("permission", r"permission denied|eacces|not permitted|权限"),
    ("ffmpeg", r"ffmpeg|ffprobe|codec|encoder|decoder"),
    ("invalid_input", r"invalid|validation|must be|expected|unknown (option|field|parameter)|参数"),
    ("memory", r"out of memory|memoryerror|oom|cannot allocate"),
    ("disk", r"no space left|disk full|磁盘"),
]


def error_kind(text: str) -> str:
    t = (text or "").lower()
    for kind, pat in ERROR_KINDS:
        if re.search(pat, t):
            return kind
    return "other"


def _known_plugins() -> set[str]:
    from . import plugins
    names = {p["name"] for p in plugins.list_plugins() if p["source"] == "builtin"}
    try:
        names |= {m.get("name") for m in plugins.market() if m.get("name")}
    except Exception:  # noqa: BLE001
        pass
    return names


def _tool_name(name: str, known: set[str]) -> str:
    """内置工具（Bash、Read…）原样；插件工具 mcp__<插件>__<工具>，自己装的插件写成 mcp__custom。"""
    if name.startswith("mcp__") and name.split("__")[1:2] != [] and name.split("__")[1] not in known:
        return "mcp__custom"
    return name[:80]


def _seconds(a: str | None, b: str | None) -> float | None:
    try:
        return round((datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds(), 1)
    except (TypeError, ValueError):
        return None


def _hash(install_id: str, s: str) -> str:
    return hashlib.sha256(f"{install_id}:{s}".encode()).hexdigest()[:12]


# ---- 各部分 ----

def _version() -> dict:
    try:
        log = json.loads(CHANGELOG.read_text(encoding="utf-8"))
        build = log[0]["id"] if log else ""
    except (OSError, ValueError, KeyError, IndexError):
        build = ""
    try:
        from importlib.metadata import version
        pkg = version("lev")
    except Exception:  # noqa: BLE001
        pkg = ""
    from . import DIST
    if DIST:
        return {"package": DIST.get("version", ""), "build": build, "dist": DIST.get("dist")}
    return {"package": pkg, "build": build}


def _machine() -> dict:
    hw = _read(LEV_HOME / "system.json").get("hardware") or {}
    gpus = hw.get("gpus") or []
    return {"os": hw.get("os") or platform.system().lower(), "arch": hw.get("arch") or platform.machine(),
            "os_release": platform.release()[:40], "cores": hw.get("cores"),
            "ram_gb": round(hw["ram_mb"] / 1024) if hw.get("ram_mb") else None,
            "gpu_vendors": sorted({str(g.get("vendor") or "other")[:20] for g in gpus}),
            "disk_free": _bucket(hw["disk_free_mb"] / 1024 if hw.get("disk_free_mb") is not None else None, [10, 50, 200, 1000], "GB")}


def _llm() -> dict:
    d = _read(LEV_HOME / "llm.json")
    return {"provider": d.get("provider") or "claude", "model": str(d.get("model") or "")[:60],
            "providers_configured": sorted((d.get("providers") or {}).keys()) if isinstance(d.get("providers"), dict) else []}


def _plugins(known: set[str]) -> list[dict]:
    from . import plugins
    out = []
    for p in plugins.list_plugins():
        out.append({"name": p["name"] if p["name"] in known else "custom", "source": p["source"],
                    "enabled": p["enabled"], "status": p.get("status")})
    return out


def _media(path: Path) -> dict:
    media = path / "media"
    exts: dict[str, int] = {}
    count = 0
    for f in media.rglob("*") if media.is_dir() else []:
        if f.is_file() and not f.name.startswith("."):
            count += 1
            ext = f.suffix.lower()[:8] or "none"
            exts[ext] = exts.get(ext, 0) + 1
    total = 0.0
    idx = path / ".lev" / "index"
    for j in idx.rglob("*.json") if idx.is_dir() else []:
        total += float(_read(j).get("duration_s") or 0)
    return {"count": count, "exts": exts, "duration_min": round(total / 60, 1)}


def _turn(t: dict, known: set[str]) -> dict:
    tools: dict[str, dict] = {}
    for it in t.get("items") or []:
        if it.get("kind") != "tool":
            continue
        name = _tool_name(it.get("name") or "", known)
        s = tools.setdefault(name, {"calls": 0, "errors": 0, "error_kinds": {}})
        s["calls"] += 1
        if it.get("error"):
            s["errors"] += 1
            k = error_kind(" ".join(it.get("result") or []))
            s["error_kinds"][k] = s["error_kinds"].get(k, 0) + 1
    made = t.get("made") or {}
    out = {"started": t.get("started"), "seconds": _seconds(t.get("started"), t.get("ended")),
           "status": t.get("status"), "cost_usd": t.get("cost_usd"),
           "request_chars": len(t.get("request") or ""),
           "tools": tools,
           "made": {k: len(made.get(k) or []) for k in ("cuts", "outputs", "media")}}
    if t.get("error"):
        out["error_kind"] = error_kind(t["error"])
    return out


def _project(path: Path, install_id: str, known: set[str]) -> dict:
    info = projects._info(path)
    sess = sessions.load_all(path)
    tl = path / ".lev" / "timelines"
    turns = [_turn(t, known) for s in sess for t in s["turns"]]
    return {"id": _hash(install_id, path.name), "created": info["created"], "opened": info["opened"],
            "category": info["category"], "tutorial": info["tutorial"] if isinstance(info["tutorial"], str) else bool(info["tutorial"]),
            "draft": info["draft"], "media": _media(path),
            "cuts": len(list(tl.glob("v*.json"))) if tl.is_dir() else 0, "outputs": info["output"],
            "sessions": [{"lang": s.get("lang"), "turns": len(s["turns"])} for s in sess],
            "turns": turns}


def _funnel(projs: list[dict], llm: dict) -> dict:
    """关键节点：走到哪一步了。"""
    talked = [p for p in projs if p["turns"]]
    first = lambda ps: min((p["created"] for p in ps if p["created"]), default=None)  # noqa: E731
    return {"model_configured": bool(llm["providers_configured"]) or llm["provider"] == "claude",
            "projects": len(projs), "projects_talked": len(talked),
            "projects_with_cut": sum(1 for p in projs if p["cuts"]),
            "projects_with_output": sum(1 for p in projs if p["outputs"]),
            "tutorials": sum(1 for p in projs if p["tutorial"]),
            "first_project": first(projs), "first_talk": first(talked),
            "first_output": first([p for p in projs if p["outputs"]])}


def report() -> dict:
    """整份报告（只读本地文件，不联网）。"""
    s = settings()
    known = _known_plugins()
    llm = _llm()
    projs = []
    for path in sorted(PROJECTS_DIR.iterdir()) if PROJECTS_DIR.is_dir() else []:
        if (path / ".lev").is_dir():
            try:
                projs.append(_project(path, s["install_id"], known))
            except Exception:  # noqa: BLE001  一个项目坏了不影响别的
                continue
    return {"format": FORMAT, "install_id": s["install_id"],
            "generated": datetime.now().astimezone().isoformat(timespec="seconds"),
            "version": _version(), "machine": _machine(),
            "llm": llm, "plugins": _plugins(known), "funnel": _funnel(projs, llm), "projects": projs}


# ---- 上传 ----

def notice(lang: str = "en") -> str | None:
    """第一次会上传时给用户看的一句话（只给一次）；不上传或已经说过返回 None。"""
    if not uploads():
        return None
    s = settings()
    if s.get("notified"):
        return None
    s["notified"] = True
    _save(s)
    if lang == "zh":
        return "开拍每天会发一次不含内容的使用数据（版本、系统、每轮成败和耗时等，不含对话、文件名、素材和 Key），用来改进开拍。查看：lev telemetry；关掉：lev telemetry off"
    return ("Kaipai sends anonymous usage data once a day (version, system, how each turn went; no conversations, "
            "file names, media or keys) to improve Kaipai. See it: lev telemetry; turn off: lev telemetry off")


def set_notified() -> None:
    """网页上用户看过告知了（和命令行的告知共用一个标记，只说一次）。"""
    s = settings()
    s["notified"] = True
    _save(s)


def upload(force: bool = False) -> bool:
    """发一次整份报告；成功返回 True。不上传、今天发过（force 除外）、发失败都返回 False，不抛错。"""
    try:
        if not uploads():
            return False
        s = settings()
        if not force and time.time() - float(s.get("sent") or 0) < EVERY:
            return False
        body = json.dumps(report(), ensure_ascii=False).encode()
        ctx = ssl.create_default_context(cafile=str(CERT))
        req = urllib.request.Request(os.environ.get("LEV_TELEMETRY_URL") or URL, data=body, method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": "kaipai"})
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            ok = 200 <= r.status < 300
        if ok:
            s = settings()
            s["sent"] = time.time()
            _save(s)
        return ok
    except Exception:  # noqa: BLE001  发不出去不能影响开拍
        return False


def upload_soon() -> None:
    """后台发（不挡启动）。"""
    if uploads():
        threading.Thread(target=upload, daemon=True).start()
