"""Adapt ffmpeg to this computer, so 开拍 runs smoothly on any machine.

- Every ffmpeg / ffprobe 开拍 starts runs at the lowest CPU (and disk) priority: the web page,
  the terminal and everything else on the machine always come first.
- The agent's own Bash calls get the same treatment through tiny `ffmpeg` / `ffprobe` wrappers
  in ~/lev/bin/, put first on the agent's PATH.
- Thread count, x264 preset and a hardware H.264 encoder (if this machine has a working one)
  are picked from the machine and told to the agent (prompt_note), and used by the editor plugin.
- 开拍's own background jobs (thumbnails, indexing) run at most `jobs` at a time.
- How many background agents (tasks, workflow runs) work at once, and how many full-quality exports, follow
  the machine's memory and cores (max_agents, max_exports); LEV_MAX_AGENTS overrides the first.

The probe result is cached in ~/lev/machine.json (redone when the CPU count or ffmpeg changes).
"""

import json
import os
import shlex
import shutil
import subprocess
import sys
import threading
from pathlib import Path

from .projects import LEV_HOME

CACHE = LEV_HOME / "machine.json"
BIN = LEV_HOME / "bin"
VERSION = 1  # bump when the probe changes
NICE = 19

# Hardware H.264 encoders worth trying, with constant-quality settings; the first that works wins.
HW_ENCODERS = {
    "darwin": [("h264_videotoolbox", ["-q:v", "65"])],
    "win32": [("h264_nvenc", ["-preset", "p4", "-cq", "23"]), ("h264_qsv", ["-global_quality", "23"]),
              ("h264_amf", ["-rc", "cqp", "-qp_i", "22", "-qp_p", "24"])],
    "linux": [("h264_nvenc", ["-preset", "p4", "-cq", "23"]), ("h264_qsv", ["-global_quality", "23"])],
}


CGROUP = Path("/sys/fs/cgroup")  # inside a container (cgroup v2): this container's own limits


def cpu_count() -> int:
    """Cores this process may use: its CPU affinity, and inside a container its CPU quota (docker --cpus)."""
    try:
        n = len(os.sched_getaffinity(0))
    except AttributeError:
        n = os.cpu_count() or 1
    try:
        quota, period = (CGROUP / "cpu.max").read_text(encoding="utf-8").split()
        if quota != "max":
            n = min(n, max(1, -(-int(quota) // int(period))))
    except (OSError, ValueError):
        pass
    return n


def _cgroup_memory() -> tuple[int | None, int | None]:
    """(limit, free) in MB inside a container with a memory limit (docker --memory); (None, None) elsewhere.
    Free counts the page cache the kernel can drop (inactive files) as free, like MemAvailable."""
    try:
        raw = (CGROUP / "memory.max").read_text(encoding="utf-8").strip()
        if raw == "max":
            return None, None
        limit = int(raw)
        used = int((CGROUP / "memory.current").read_text(encoding="utf-8"))
        for line in (CGROUP / "memory.stat").read_text(encoding="utf-8").splitlines():
            if line.startswith("inactive_file "):
                used -= int(line.split()[1])
                break
        return limit // 2**20, max(0, limit - used) // 2**20
    except (OSError, ValueError):
        return None, None


def _prefix() -> list[str]:
    """Low priority: nice (CPU) and ionice (disk) where the system has them."""
    pre = []
    if shutil.which("nice"):
        pre += ["nice", "-n", str(NICE)]
    if sys.platform.startswith("linux") and shutil.which("ionice"):
        pre += ["ionice", "-c", "2", "-n", "7"]
    return pre


PREFIX = _prefix()


def cmd(args: list[str]) -> list[str]:
    """Wrap an ffmpeg / ffprobe command so it runs at low priority."""
    return PREFIX + args


def _works(encoder: str, args: list[str]) -> bool:
    try:
        r = subprocess.run(cmd(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:d=0.5",
                                "-pix_fmt", "yuv420p", "-c:v", encoder, *args, "-f", "null", "-"]),
                           capture_output=True, stdin=subprocess.DEVNULL, timeout=20)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _probe() -> dict:
    cores = cpu_count()
    threads = max(1, cores - 1)  # leave one core for everything else
    preset = "veryfast" if cores <= 4 else "faster" if cores <= 8 else "fast"
    x264 = ["-c:v", "libx264", "-preset", preset, "-crf", "20", "-threads", str(threads)]
    platform = "linux" if sys.platform.startswith("linux") else sys.platform
    hw = next(([*["-c:v", enc], *args] for enc, args in HW_ENCODERS.get(platform, []) if _works(enc, args)), None)
    return {"cores": cores, "threads": threads, "jobs": max(1, cores // 2),
            "x264": x264, "hw": hw, "h264": hw or x264}


def _key() -> dict:
    exe = shutil.which("ffmpeg")
    st = Path(exe).stat() if exe else None
    return {"version": VERSION, "cores": cpu_count(), "ffmpeg": exe,
            "ffmpeg_size": st.st_size if st else None, "ffmpeg_mtime": st.st_mtime if st else None}


_lock = threading.Lock()
_profile: dict | None = None


def profile() -> dict:
    """{cores, threads, jobs, x264, hw, h264}: h264 is the encoder args to use (hw if any, else x264)."""
    global _profile
    with _lock:
        if _profile is None:
            key = _key()
            try:
                cached = json.loads(CACHE.read_text(encoding="utf-8"))
                if cached.get("key") == key:
                    _profile = cached["profile"]
            except (OSError, ValueError, KeyError):
                pass
            if _profile is None:
                _profile = _probe() if key["ffmpeg"] else {"cores": key["cores"], "threads": 1, "jobs": 1,
                                                           "x264": [], "hw": None, "h264": []}
                try:
                    LEV_HOME.mkdir(parents=True, exist_ok=True)
                    CACHE.write_text(json.dumps({"key": key, "profile": _profile}, indent=2), encoding="utf-8")
                except OSError:
                    pass
        return _profile


AGENT_MB = 1024  # one agent at work: its model process (~150 MB) and the dozen plugin processes it starts (~1 GB)
RESERVE_MB = 1536  # the system, the web page and the agent you talk to
EXPORT_MB = 4096  # a 1080p export (ffmpeg, a motion render) at full speed


def memory() -> tuple[int | None, int | None]:
    """(total, free) memory in MB; None where this system doesn't say."""
    from . import system

    if sys.platform.startswith("linux"):
        m = system._meminfo()  # noqa: SLF001
        total, free = m.get("MemTotal"), m.get("MemAvailable")
        limit, room = _cgroup_memory()  # a container sees the whole machine in /proc/meminfo
        if limit and (not total or limit < total):
            frees = [x for x in (room, free) if x is not None]
            return limit, min(frees) if frees else None
        return total, free
    if sys.platform == "darwin":
        total = int(system._sysctl("hw.memsize") or 0) // 2**20 or None  # noqa: SLF001
        try:  # free + inactive + speculative pages are what a new process can have
            out = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=5).stdout
            size = int(out.split("page size of", 1)[1].split()[0])
            pages = {k.strip(): int(v.strip().rstrip(".")) for k, v in
                     (line.split(":", 1) for line in out.splitlines()[1:] if ":" in line)}
            free = sum(pages.get(k, 0) for k in ("Pages free", "Pages inactive", "Pages speculative")) * size // 2**20
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            free = None
        return total, free
    if os.name == "nt":
        m = system._windows_memory()  # noqa: SLF001
        return m.get("ram_mb"), m.get("ram_free_mb")
    return None, None


def max_agents() -> int:
    """How many background agents may work at once on this computer: as many as its memory holds (AGENT_MB each,
    after RESERVE_MB), at most one per core, at least one. LEV_MAX_AGENTS (a number) overrides it.
    (Past the first, one only starts when that much memory is free right then: see workflows.take_slot.)"""
    env = os.environ.get("LEV_MAX_AGENTS", "").strip()
    if env.isdigit() and int(env) > 0:
        return int(env)
    total, _ = memory()
    by_memory = (total - RESERVE_MB) // AGENT_MB if total else 1
    return max(1, min(cpu_count(), by_memory))


def max_exports() -> int:
    """How many full-quality exports at once: one per 8 cores and EXPORT_MB of memory, at least one."""
    total, _ = memory()
    return max(1, min(cpu_count() // 8, (total or 0) // EXPORT_MB))


_slots: threading.BoundedSemaphore | None = None


def run(args: list[str], **kw) -> subprocess.CompletedProcess:
    """Run a background ffmpeg / ffprobe job (thumbnail, indexing): low priority, at most `jobs` at once."""
    global _slots
    if _slots is None:
        _slots = threading.BoundedSemaphore(profile()["jobs"])
    kw.setdefault("stdin", subprocess.DEVNULL)  # ffmpeg reads keys from stdin: never let it eat the CLI's input
    with _slots:
        return subprocess.run(cmd(args), **kw)


def bin_dir() -> str | None:
    """~/lev/bin with low-priority ffmpeg / ffprobe wrappers, for the agent's PATH (None if not possible)."""
    if os.name != "posix" or not PREFIX:
        return None
    try:
        BIN.mkdir(parents=True, exist_ok=True)
        for tool in ("ffmpeg", "ffprobe"):
            real = shutil.which(tool, path=os.pathsep.join(p for p in os.environ.get("PATH", "").split(os.pathsep)
                                                           if Path(p) != BIN))
            if not real:
                continue
            script = BIN / tool
            text = ("#!/bin/sh\n# 开拍: run at low priority so the machine stays responsive (lev/machine.py)\n"
                    f"exec {shlex.join(PREFIX)} {shlex.quote(real)} \"$@\"\n")
            if not script.exists() or script.read_text(encoding="utf-8") != text:
                script.write_text(text, encoding="utf-8")
                script.chmod(0o755)
        return str(BIN)
    except OSError:
        return None


def agent_env() -> dict:
    """Environment for the agent: the wrappers first on PATH; on Windows, where Git Bash is (Claude Code
    runs its shell commands with it)."""
    env = {}
    d = bin_dir()
    if d:
        env["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
    if os.name == "nt" and not os.environ.get("CLAUDE_CODE_GIT_BASH_PATH") and bash():
        env["CLAUDE_CODE_GIT_BASH_PATH"] = bash()
    return env


def bash() -> str | None:
    """A bash for the agent's shell commands: /bin/bash, or Git Bash on Windows (None if there is none)."""
    if os.name != "nt":
        return "/bin/bash" if Path("/bin/bash").exists() else shutil.which("bash")
    for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("ProgramFiles(x86)", ""),
                 os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
        p = Path(base) / "Git" / "bin" / "bash.exe"
        if base and p.is_file():
            return str(p)
    found = shutil.which("bash")
    # C:\Windows\System32\bash.exe is WSL's: a different computer as far as paths go, don't use it
    return found if found and "system32" not in found.lower() else None


def lower_priority() -> None:
    """Run this process (and what it starts) at low priority, so the web page and the terminal come first."""
    try:
        if os.name == "nt":
            import ctypes

            BELOW_NORMAL = 0x4000
            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), BELOW_NORMAL)
        elif os.nice(0) < 10:
            os.nice(10 - os.nice(0))
    except (OSError, AttributeError):
        pass


def give_back_memory() -> None:
    """After a heavy step (a speech model, big arrays): collect what's no longer used and hand the freed memory
    back to the system. Otherwise a plugin that keeps running holds on to it (the C allocator keeps freed memory
    for itself): a few hundred MB per plugin, on a machine that may have 4 GB."""
    import gc

    gc.collect()
    if sys.platform.startswith("linux"):
        try:
            import ctypes

            ctypes.CDLL("libc.so.6").malloc_trim(0)
        except (OSError, AttributeError):  # not glibc (musl ...): nothing to do
            pass


def prompt_note(lang: str = "en") -> str:
    """A system-prompt line telling the agent how to use ffmpeg on this machine."""
    p = profile()
    if not p["h264"]:
        return ""
    h264, x264 = shlex.join(p["h264"]), shlex.join(p["x264"])
    if lang == "zh":
        hw = (f"这台机器有硬件编码器，导出 H.264 用 `{h264}`（快、几乎不占 CPU）；需要最高画质时用 `{x264}`。"
              if p["hw"] else f"导出 H.264 用 `{x264}`。")
        return (f"- 这台电脑有 {p['cores']} 个 CPU 核心。ffmpeg/ffprobe 已自动以最低优先级运行，不影响其他程序。"
                f"{hw}其他 ffmpeg 命令也加上 `-threads {p['threads']}`（留一个核心给别的程序）；"
                "一次只跑一条 ffmpeg 编码，不要用 `&` 并行跑多条。")
    hw = (f"This machine has a hardware encoder: export H.264 with `{h264}` (fast, almost no CPU); "
          f"use `{x264}` when top quality matters." if p["hw"] else f"Export H.264 with `{x264}`.")
    return (f"- This computer has {p['cores']} CPU cores. ffmpeg/ffprobe already run at the lowest priority, "
            f"so they don't slow other programs. {hw} Add `-threads {p['threads']}` to other ffmpeg commands too "
            "(leaves a core for other programs); run one ffmpeg encode at a time, never several in parallel with `&`.")
