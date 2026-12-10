"""What this computer has, so 开拍 can set itself up instead of asking the user.

detect() looks at:
- hardware: OS, CPU, cores, memory, GPUs (NVIDIA via nvidia-smi; Apple Silicon), free disk;
- tools: ffmpeg, Python, Node/npx, git, Docker, Claude Code, Codex … found on PATH *or* in the usual install
  folders (nvm, Homebrew, ~/.local/bin …), since a service often runs with a shorter PATH than your terminal;
- logins: Claude Code (what core A runs on), Codex;
- API keys: in the environment, in shell start-up files (~/.bashrc …) and in Codex's auth file.

suggestions() turns that into things 开拍 can do for you (give a plugin or a model provider a key it's
missing, install a market plugin whose key is already here); apply() does the chosen ones.
fit() says whether a market plugin can run on this computer (tools, memory, disk, GPU).

Keys are never shown in full (masked) and never leave this computer. The result is cached in
~/lev/system.json (without any key values) for the web page.
"""

import glob
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .projects import LEV_HOME

CACHE = LEV_HOME / "system.json"
HOME = Path.home()

# where tools hide when they're not on PATH (a systemd service gets /usr/bin:/bin and little else)
_PF = [os.environ.get(v) for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
EXTRA_DIRS = [
    *[str(Path(b) / d) for b in _PF if b for d in ("nodejs", "Git\\bin", "Git\\cmd", "Docker\\Docker\\resources\\bin",
                                                   "ffmpeg\\bin", "Programs\\Python\\Launcher")],
    str(HOME / "AppData" / "Roaming" / "npm"), str(HOME / "scoop" / "shims"),
    *sorted(glob.glob(str(HOME / "AppData" / "Local" / "Programs" / "Python" / "Python3*")), reverse=True),
    "/usr/local/bin", "/opt/homebrew/bin", "/usr/local/sbin", "/snap/bin",
    str(HOME / ".local/bin"), str(HOME / ".npm-global/bin"), str(HOME / ".volta/bin"), str(HOME / ".bun/bin"),
    str(HOME / ".cargo/bin"), str(HOME / ".deno/bin"),
    *sorted(glob.glob(str(HOME / ".nvm/versions/node/*/bin")), reverse=True),  # newest node first
    *sorted(glob.glob(str(HOME / ".fnm/node-versions/*/installation/bin")), reverse=True),
]

# id: (commands to try, version flag, what it is for). English only: shown by the CLI; the web has i18n.
TOOLS = {
    "ffmpeg": (["ffmpeg"], "-version", "video and audio processing (required)"),
    "ffprobe": (["ffprobe"], "-version", "reading video info (required)"),
    "python3": (["python3", "python"], "--version", "Python plugins"),
    "node": (["node"], "--version", "Node.js plugins"),
    "npx": (["npx"], "--version", "plugins run with npx (e.g. the browser)"),
    "git": (["git"], "--version", "installing plugins from GitHub"),
    "docker": (["docker"], "--version", "plugins that run in containers"),
    "claude": (["claude"], "--version", "Claude Code CLI (optional — 开拍 ships its own; needed to sign in)"),
    "codex": (["codex"], "--version", "OpenAI Codex CLI"),
    "gemini": (["gemini"], "--version", "Google Gemini CLI"),
    "ollama": (["ollama"], "--version", "local LLMs"),
    "uv": (["uv"], "--version", "fast Python installs"),
}

# API keys worth looking for, and what each one unlocks. Plugin keys are added from the plugin manifests.
KEYS = {
    "ANTHROPIC_API_KEY": {"service": "Anthropic (Claude)"},
    "OPENAI_API_KEY": {"service": "OpenAI", "provider": "openai"},
    "DEEPSEEK_API_KEY": {"service": "DeepSeek", "provider": "deepseek"},
    "OPENROUTER_API_KEY": {"service": "OpenRouter", "provider": "openrouter"},
    "DASHSCOPE_API_KEY": {"service": "Alibaba Cloud Bailian / DashScope"},
    "GEMINI_API_KEY": {"service": "Google Gemini"},
    "GOOGLE_API_KEY": {"service": "Google"},
    "ELEVENLABS_API_KEY": {"service": "ElevenLabs"},
    "USEHOOO_API_KEY": {"service": "usehooo"},
    "REPLICATE_API_TOKEN": {"service": "Replicate"},
    "FAL_KEY": {"service": "fal.ai"},
    "HF_TOKEN": {"service": "Hugging Face"},
}
SHELL_FILES = [".bashrc", ".bash_profile", ".profile", ".zshrc", ".zprofile", ".zshenv", ".config/fish/config.fish"]
ASSIGN = re.compile(r"""^\s*(?:export\s+|set\s+-gx\s+)?([A-Z][A-Z0-9_]*)(?:=|\s+)(["']?)([^"'\s#$`]+)\2\s*(?:#.*)?$""")


# ---------- tools ----------

def which(name: str) -> str | None:
    """Like shutil.which, but also looks in the usual install folders outside PATH (and, on Windows, for
    name.exe / .cmd …)."""
    found = shutil.which(name)
    if found:
        return found
    exts = [""] + (os.environ.get("PATHEXT", ".EXE;.CMD;.BAT").lower().split(";") if os.name == "nt" else [])
    for d in EXTRA_DIRS:
        for ext in exts:
            p = Path(d) / (name + ext)
            if p.is_file() and os.access(p, os.X_OK):
                return str(p)
    return None


def extra_path() -> str:
    """Folders holding tools that aren't on PATH, to append to a plugin's PATH ("" if none needed)."""
    have = set(os.environ.get("PATH", "").split(os.pathsep))
    need = []
    for spec in TOOLS.values():
        for cmd in spec[0]:
            p = which(cmd)
            if p and os.path.dirname(p) not in have and os.path.dirname(p) not in need:
                need.append(os.path.dirname(p))
    return os.pathsep.join(need)


def _version(path: str, flag: str) -> str:
    env = {**os.environ, "PATH": os.pathsep.join([os.path.dirname(path), os.environ.get("PATH", "")])}
    try:
        r = subprocess.run([path, flag], capture_output=True, text=True, timeout=8, env=env,
                           stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace")
        line = (r.stdout or r.stderr).strip().splitlines()
        return line[0][:80] if line else ""
    except (OSError, subprocess.SubprocessError):
        return ""


# what 开拍 needs from ffmpeg: (kind, name, what breaks without it). Homebrew's plain "ffmpeg" lacks libass.
FFMPEG_NEEDS = [("filters", "subtitles", "captions and text on the video (libass)"),
                ("encoders", "libx264", "H.264 video export"), ("encoders", "aac", "AAC sound")]


def _ffmpeg_missing(path: str) -> list[str]:
    """What this ffmpeg can't do that 开拍 needs ([] if all there or it can't be asked)."""
    missing = []
    for kind in ("filters", "encoders"):
        try:
            out = subprocess.run([path, "-hide_banner", f"-{kind}"], capture_output=True, text=True, timeout=10,
                                 encoding="utf-8", errors="replace").stdout
        except (OSError, subprocess.SubprocessError):
            return []
        names = {line.split()[1] for line in out.splitlines() if len(line.split()) > 1}
        missing += [why for k, n, why in FFMPEG_NEEDS if k == kind and n not in names]
    return missing


def _tools() -> dict:
    def one(item):
        tid, (cmds, flag, what) = item
        path = next((p for p in (which(c) for c in cmds) if p), None)
        on_path = bool(path and shutil.which(os.path.basename(path)))
        return tid, {"found": bool(path), "path": path, "on_path": on_path,
                     "version": _version(path, flag) if path else "", "for": what}
    with ThreadPoolExecutor(8) as pool:
        tools = dict(pool.map(one, TOOLS.items()))
    if tools["ffmpeg"]["found"]:
        tools["ffmpeg"]["missing"] = _ffmpeg_missing(tools["ffmpeg"]["path"])
    return tools


# ---------- hardware ----------

def _meminfo() -> dict:
    out = {}
    try:
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            k, v = line.split(":", 1)
            out[k] = int(v.split()[0]) // 1024  # MB
    except (OSError, ValueError):
        pass
    return out


def _sysctl(key: str) -> str:
    try:
        return subprocess.run(["sysctl", "-n", key], capture_output=True, text=True, timeout=5, encoding="utf-8", errors="replace").stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _gpus() -> list[dict]:
    gpus = []
    smi = which("nvidia-smi")
    if smi:
        try:
            r = subprocess.run([smi, "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader,nounits"],
                               capture_output=True, text=True, timeout=10, encoding="utf-8", errors="replace")
            for line in r.stdout.strip().splitlines():
                name, total, free = [x.strip() for x in line.split(",")]
                gpus.append({"vendor": "nvidia", "name": name, "vram_mb": int(float(total)),
                             "vram_free_mb": int(float(free))})
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    if sys.platform == "darwin" and platform.machine() == "arm64":
        ram = int(_sysctl("hw.memsize") or 0) // 2**20
        gpus.append({"vendor": "apple", "name": _sysctl("machdep.cpu.brand_string") or "Apple Silicon",
                     "vram_mb": ram, "unified": True})  # shares the main memory
    return gpus


def _windows_memory() -> dict:
    import ctypes

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = MEMORYSTATUSEX()
    m.dwLength = ctypes.sizeof(m)
    try:
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            return {"ram_mb": m.ullTotalPhys // 2**20, "ram_free_mb": m.ullAvailPhys // 2**20}
    except (OSError, AttributeError):
        pass
    return {}


def _hardware() -> dict:
    hw = {"os": {"linux": "linux", "darwin": "macos", "win32": "windows"}.get(sys.platform, sys.platform),
          "arch": platform.machine().lower(), "cpu": platform.processor() or "", "cores": os.cpu_count() or 1,
          "ram_mb": None, "ram_free_mb": None, "swap_mb": None}
    if sys.platform.startswith("linux"):
        mem = _meminfo()
        hw.update(ram_mb=mem.get("MemTotal"), ram_free_mb=mem.get("MemAvailable"), swap_mb=mem.get("SwapTotal"))
        try:
            hw["cpu"] = next(l.split(":", 1)[1].strip() for l in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines()
                             if l.startswith("model name"))
        except (OSError, StopIteration):
            pass
    elif sys.platform == "darwin":
        hw.update(ram_mb=int(_sysctl("hw.memsize") or 0) // 2**20 or None,
                  cpu=_sysctl("machdep.cpu.brand_string") or hw["cpu"])
    elif os.name == "nt":
        hw.update(_windows_memory())
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                hw["cpu"] = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        except OSError:
            pass
    try:
        LEV_HOME.mkdir(parents=True, exist_ok=True)
        hw["disk_free_mb"] = shutil.disk_usage(LEV_HOME).free // 2**20
    except OSError:
        hw["disk_free_mb"] = None
    hw["gpus"] = _gpus()
    return hw


# ---------- logins and keys ----------

def _read_json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _mask(v: str) -> str:
    return f"{v[:4]}…{v[-3:]}" if len(v) > 10 else "•••"


def _key_sources() -> dict[str, list[tuple[str, str]]]:
    """var -> [(where, value)], best source first: this process's environment, shell files, Codex."""
    found: dict[str, list[tuple[str, str]]] = {}
    for var, val in os.environ.items():
        if val.strip() and (var in KEYS or var.endswith(("_API_KEY", "_API_TOKEN"))):
            found.setdefault(var, []).append(("environment", val.strip()))
    for name in SHELL_FILES:
        p = HOME / name
        try:
            lines = p.read_text(errors="replace", encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            m = ASSIGN.match(line)
            if m and (m.group(1) in KEYS or m.group(1).endswith(("_API_KEY", "_API_TOKEN"))) and len(m.group(3)) >= 8:
                found.setdefault(m.group(1), []).append((f"~/{name}", m.group(3)))
    codex_key = _read_json(HOME / ".codex" / "auth.json").get("OPENAI_API_KEY")
    if isinstance(codex_key, str) and codex_key.strip():
        found.setdefault("OPENAI_API_KEY", []).append(("~/.codex/auth.json", codex_key.strip()))
    return found


def key_value(var: str) -> str:
    """The value of a key found on this computer ("" if none)."""
    src = _key_sources().get(var)
    return src[0][1] if src else ""


def _claude_keychain_login() -> bool:
    """True if macOS Keychain has Claude Code OAuth credentials (what the Agent SDK reads).

    Existence only — never prints or returns the secret. Non-macOS → False.
    """
    if platform.system() != "Darwin":
        return False
    try:
        user = os.environ.get("USER") or ""
        cmd = ["security", "find-generic-password", "-s", "Claude Code-credentials"]
        if user:
            cmd[2:2] = ["-a", user]  # → find-generic-password -a USER -s "Claude Code-credentials"
        return subprocess.run(cmd, capture_output=True, timeout=5, check=False).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def claude_how() -> str | None:
    """How Kaipai's Claude core can authenticate, or None.

    Matches what the Claude Agent SDK actually uses: OAuth token env, ~/.claude/.credentials.json,
    macOS Keychain service "Claude Code-credentials", or ANTHROPIC_API_KEY.
    ~/.claude.json's oauthAccount is only a profile leftover — not proof of credentials (and not
    enough after uninstalling Claude Code).
    """
    if os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return "token"
    if (HOME / ".claude" / ".credentials.json").exists():
        return "login"
    if _claude_keychain_login():
        return "login"
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "api_key"
    return None


def claude_logged_in() -> bool:
    """Live check: can Kaipai's Claude core use credentials on this computer right now?"""
    return bool(claude_how())


def _accounts(tools: dict) -> dict:
    how = claude_how()
    codex = _read_json(HOME / ".codex" / "auth.json")
    return {
        # core A (Claude Agent SDK) uses Claude Code's login; the SDK brings its own copy of the CLI
        "claude": {"installed": tools["claude"]["found"], "logged_in": bool(how), "how": how},
        "codex": {"installed": tools["codex"]["found"], "logged_in": bool(codex),
                  "how": codex.get("auth_mode") or ("api_key" if codex.get("OPENAI_API_KEY") else None),
                  "api_key": bool(codex.get("OPENAI_API_KEY"))},
    }


# ---------- all together ----------

def detect() -> dict:
    """Look at this computer now (about a second) and cache the result (no key values) in system.json."""
    t0 = time.time()
    tools = _tools()
    keys = [{"var": var, "service": KEYS.get(var, {}).get("service", ""), "from": [w for w, _ in src],
             "masked": _mask(src[0][1])} for var, src in sorted(_key_sources().items())]
    info = {"checked_at": int(time.time()), "hardware": _hardware(), "tools": tools,
            "accounts": _accounts(tools), "keys": keys}
    info["took_s"] = round(time.time() - t0, 2)
    try:
        tmp = CACHE.with_suffix(".tmp")
        tmp.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(CACHE)
    except OSError:
        pass
    return info


def cached() -> dict:
    """The last detect() result, or a fresh one if there is none."""
    return _read_json(CACHE) or detect()


def fit(spec: dict, info: dict | None = None) -> list[dict]:
    """What stops a plugin from running here: [] if nothing. spec = a manifest's metadata.lev:
    requires: ["npx", …] tools; machine: {os: [...], arch: [...], ram_mb, disk_mb, gpu: "nvidia"|"any",
    vram_mb}. Each problem: {code, need, have}."""
    info = info or cached()
    hw = info["hardware"]
    out = []
    for tool in spec.get("requires") or []:
        if not which(tool):
            out.append({"code": "tool", "need": tool, "have": None})
    m = spec.get("machine") or {}
    if m.get("os") and hw["os"] not in m["os"]:
        out.append({"code": "os", "need": m["os"], "have": hw["os"]})
    if m.get("arch") and hw["arch"] not in m["arch"]:
        out.append({"code": "arch", "need": m["arch"], "have": hw["arch"]})
    if m.get("ram_mb") and hw.get("ram_mb") and hw["ram_mb"] < m["ram_mb"]:
        out.append({"code": "ram", "need": m["ram_mb"], "have": hw["ram_mb"]})
    if m.get("disk_mb") and hw.get("disk_free_mb") is not None and hw["disk_free_mb"] < m["disk_mb"]:
        out.append({"code": "disk", "need": m["disk_mb"], "have": hw["disk_free_mb"]})
    if m.get("gpu"):
        gpus = [g for g in hw.get("gpus") or [] if m["gpu"] == "any" or g["vendor"] == m["gpu"]]
        best = max((g["vram_mb"] for g in gpus), default=0)
        if not gpus:
            out.append({"code": "gpu", "need": m["gpu"], "have": None})
        elif m.get("vram_mb") and best < m["vram_mb"]:
            out.append({"code": "vram", "need": m["vram_mb"], "have": best})
    return out


def problem_text(p: dict) -> str:
    """One problem from fit() in plain English (the CLI; the web page translates the codes itself)."""
    gb = lambda mb: f"{mb / 1024:.1f} GB"  # noqa: E731
    return {
        "tool": lambda: f"needs {p['need']}, which isn't installed",
        "os": lambda: f"runs on {', '.join(p['need'])} only",
        "arch": lambda: f"needs a {'/'.join(p['need'])} processor",
        "ram": lambda: f"needs {gb(p['need'])} of memory, this computer has {gb(p['have'])}",
        "disk": lambda: f"needs {gb(p['need'])} of free disk, {gb(p['have'])} left",
        "gpu": lambda: "needs an NVIDIA graphics card" if p["need"] == "nvidia" else "needs a graphics card",
        "vram": lambda: f"needs {gb(p['need'])} of graphics memory, the card has {gb(p['have'])}",
    }.get(p["code"], lambda: p["code"])()


def suggestions(info: dict | None = None) -> list[dict]:
    """Things 开拍 can set up from what's on this computer. Each: {id, kind, var, from, masked, plugin? /
    provider?}. kind: plugin_key (an installed plugin lacks a key that's here), provider_key (a model
    provider has no key but one is here), install (a market plugin whose keys are all here)."""
    from . import plugins
    from .core import providers

    sources = _key_sources()
    out = []
    stored = plugins._load().get("plugins", {})
    installed = {p["name"]: p for p in plugins.list_plugins()}
    for name, p in installed.items():
        for e in p["env"]:
            have = sources.get(e["name"])
            if have and not (stored.get(name, {}).get("env") or {}).get(e["name"]):
                out.append({"id": f"plugin_key:{name}:{e['name']}", "kind": "plugin_key", "plugin": name,
                            "var": e["name"], "from": have[0][0], "masked": _mask(have[0][1])})
    for p in providers.list_providers():
        var = next((v for v, k in KEYS.items() if k.get("provider") == p["id"]), None)
        if var and not p["ready"] and sources.get(var):
            out.append({"id": f"provider_key:{p['id']}", "kind": "provider_key", "provider": p["id"], "var": var,
                        "from": sources[var][0][0], "masked": _mask(sources[var][0][1])})
    try:
        market = plugins.market()
    except plugins.PluginError:
        market = []
    for m in market:
        if m["installed"] or not m["env"] or not m.get("fit", {}).get("ok", True):
            continue
        if all(sources.get(e["name"]) for e in m["env"]):
            var = m["env"][0]["name"]
            out.append({"id": f"install:{m['name']}", "kind": "install", "plugin": m["name"], "var": var,
                        "from": sources[var][0][0], "masked": _mask(sources[var][0][1])})
    return out


def apply(ids: list[str] | None = None, log=print) -> list[dict]:
    """Do the chosen suggestions (all if ids is None). Returns [{id, ok, error?}]."""
    from . import plugins
    from .core import providers

    results = []
    for s in suggestions():
        if ids is not None and s["id"] not in ids:
            continue
        try:
            if s["kind"] == "plugin_key":
                plugins.set_env(s["plugin"], s["var"], key_value(s["var"]))
                log(f"{s['plugin']}: using {s['var']} from {s['from']}")
            elif s["kind"] == "provider_key":
                providers.save_provider(s["provider"], api_key=key_value(s["var"]))
                log(f"{s['provider']}: using {s['var']} from {s['from']}")
            elif s["kind"] == "install":
                plugins.install(s["plugin"], log=log)  # install() then uses the keys found here
            results.append({"id": s["id"], "ok": True})
        except Exception as e:  # noqa: BLE001 — one failure doesn't stop the rest
            log(f"{s['id']}: {e}")
            results.append({"id": s["id"], "ok": False, "error": str(e)})
    return results
