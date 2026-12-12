"""Storage cap of one user's 开拍 on a hosted server: LEV_QUOTA_MB (set by the gateway, lev hosted serve --quota).

Counted: everything under LEV_HOME (projects, settings, tasks, runs …) by the disk space it takes, each file once
(hard links, like the media a template's working copy links to, aren't counted twice), except the shared plugins.
Checked before what adds the most: an upload (and while it streams in), a conversation turn, a workflow run. An agent
can still go past it within one turn; the next turn then says the space is full. 0 or unset: no cap.
"""

import os
import threading
import time
from pathlib import Path

LIMIT_MB = int(os.environ.get("LEV_QUOTA_MB") or 0)
FRESH = 60  # seconds a measurement is reused
SKIP = {"plugins"}  # shared, read-only, not the user's

_lock = threading.Lock()
_last: tuple[float, int] = (0.0, 0)


class QuotaError(Exception):
    pass


def _home() -> Path:
    from ..projects import LEV_HOME

    return LEV_HOME


def _walk(path: str, seen: set) -> int:
    total = 0
    try:
        entries = list(os.scandir(path))
    except OSError:
        return 0
    for e in entries:
        try:
            if e.is_symlink():
                continue
            if e.is_dir(follow_symlinks=False):
                total += _walk(e.path, seen)
                continue
            st = e.stat(follow_symlinks=False)
        except OSError:
            continue
        if st.st_nlink > 1:
            if (st.st_dev, st.st_ino) in seen:
                continue
            seen.add((st.st_dev, st.st_ino))
        total += getattr(st, "st_blocks", 0) * 512 or st.st_size
    return total


def used_mb(fresh: bool = False) -> int:
    return used_bytes(fresh) // 2**20


def used_bytes(fresh: bool = False) -> int:
    global _last
    with _lock:
        if not fresh and time.monotonic() - _last[0] < FRESH:
            return _last[1]
        home, seen, total = _home(), set(), 0
        try:
            tops = [e for e in os.scandir(home) if e.name not in SKIP]
        except OSError:
            tops = []
        for e in tops:
            try:
                if e.is_dir(follow_symlinks=False):
                    total += _walk(e.path, seen)
                elif e.is_file(follow_symlinks=False):
                    total += e.stat(follow_symlinks=False).st_blocks * 512
            except OSError:
                continue
        _last = (time.monotonic(), total)
        return total


def forget() -> None:
    """Measure again next time (after deleting a project, say)."""
    global _last
    _last = (0.0, 0)


def status() -> dict:
    return {"used_mb": used_mb() if LIMIT_MB else None, "limit_mb": LIMIT_MB}


def message(lang: str, used: int) -> str:
    gb = lambda mb: f"{mb / 1024:.1f} GB" if mb >= 1024 else f"{mb} MB"  # noqa: E731
    if lang == "zh":
        return (f"存储空间满了（已用 {gb(used)}，上限 {gb(LIMIT_MB)}）。删掉一些不要的项目或文件再继续，"
                "可以让开拍帮你删。")
    return (f"Your storage is full ({gb(used)} used of {gb(LIMIT_MB)}). Delete projects or files you don't need "
            "to go on; 开拍 can do it for you.")


def check(lang: str = "en", adding_mb: float = 0) -> None:
    """Raise QuotaError (with a message for the user) when there's no room for adding_mb more."""
    if not LIMIT_MB:
        return
    limit, adding = LIMIT_MB * 2**20, adding_mb * 2**20
    used = used_bytes()
    if used + adding > limit:
        used = used_bytes(fresh=True)  # something may have been deleted since the last count
        if used + adding > limit:
            raise QuotaError(message(lang, used // 2**20))


def room_bytes() -> int | None:
    """Bytes still free under the cap (None: no cap)."""
    if not LIMIT_MB:
        return None
    return max(0, LIMIT_MB * 2**20 - used_bytes())
