"""Getting the video of a breakdown from a link with yt-dlp (Douyin, TikTok, Bilibili, YouTube, Xiaohongshu,
Kuaishou, Instagram, Weibo… whatever it can open). Some sites (Douyin, Xiaohongshu, Instagram) only give the video to
a browser that has visited them: the user can export their browser's cookies (a cookies.txt in the Netscape format)
to ~/lev/cookies.txt and downloads use them; otherwise the user saves the video and puts it in media/. (Douyin's
public share page used to carry the video's address; since 2026 it no longer does.) The video is a reference to
study, kept in the breakdown's folder only."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import urllib.parse
from pathlib import Path

from lev.projects import LEV_HOME

MAX_MB = 800
COOKIES = LEV_HOME / "cookies.txt"  # the user's browser cookies (Netscape format), if they put them there
NEEDS_COOKIES = ("douyin", "xiaohongshu", "instagram", "kuaishou", "wechat-channels")
PLATFORMS = (("douyin", "douyin"), ("iesdouyin", "douyin"), ("tiktok", "tiktok"), ("bilibili", "bilibili"),
             ("b23.tv", "bilibili"), ("youtube", "youtube"), ("youtu.be", "youtube"), ("xiaohongshu", "xiaohongshu"),
             ("xhslink", "xiaohongshu"), ("kuaishou", "kuaishou"), ("instagram", "instagram"), ("weibo", "weibo"),
             ("channels.weixin", "wechat-channels"), ("x.com", "x"), ("twitter", "x"), ("facebook", "facebook"))


class FetchError(RuntimeError):
    pass


def first_url(text: str) -> str | None:
    """The link in what the user pasted (apps share "7.43 复制打开抖音… https://v.douyin.com/xxxx/ …")."""
    m = re.search(r"https?://[^\s<>\"'，。！）)]+", text or "")
    return m.group(0).rstrip(".,;") if m else None


def platform(url: str) -> str:
    host = urllib.parse.urlparse(url).netloc.lower()
    return next((name for key, name in PLATFORMS if key in host), host.removeprefix("www.") or "web")


def _info(raw: dict, url: str) -> dict:
    """What a breakdown keeps about where the video came from."""
    def num(k):
        v = raw.get(k)
        return int(v) if isinstance(v, (int, float)) else None
    return {"url": raw.get("webpage_url") or url, "platform": platform(raw.get("webpage_url") or url),
            "title": (raw.get("title") or raw.get("fulltitle") or "")[:300],
            "uploader": raw.get("uploader") or raw.get("channel") or raw.get("creator") or "",
            "views": num("view_count"), "likes": num("like_count"), "comments": num("comment_count"),
            "shares": num("repost_count"), "upload_date": raw.get("upload_date") or "",
            "description": (raw.get("description") or "")[:1500],
            "tags": [str(t) for t in (raw.get("tags") or [])][:30], "duration": raw.get("duration")}


def download(url: str, folder: Path) -> dict:
    """Download the video at url into folder/video.<ext>; returns its info (_info) plus "file"."""
    folder.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-progress", "--no-warnings", "--newline",
           "-S", "res:1080", "-f", "bv*+ba/b", "--merge-output-format", "mp4", "--max-filesize", f"{MAX_MB}M",
           "--socket-timeout", "30", "--retries", "3", "--write-info-json", "-o", str(folder / "video.%(ext)s")]
    if shutil.which("node"):  # YouTube needs a JavaScript runtime
        cmd += ["--js-runtimes", "node"]
    if COOKIES.is_file():
        cmd += ["--cookies", str(COOKIES)]
    errors = []
    try:
        r = subprocess.run([*cmd, url], capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
        if r.returncode == 0:
            got = _found(folder)
            if got:
                try:
                    raw = json.loads((folder / "video.info.json").read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    raw = {}
                return {**_info(raw, url), "file": got.name}
        errors.append("yt-dlp: " + ((r.stderr or r.stdout).strip().splitlines() or ["failed"])[-1][:300])
    except subprocess.TimeoutExpired:
        errors.append("yt-dlp: took longer than 15 minutes")
    if platform(url) in NEEDS_COOKIES and not COOKIES.is_file():
        errors.append(f"{platform(url)} gives videos only to a browser that has visited it: the user can export "
                      f"their browser's cookies (cookies.txt, Netscape format) to {COOKIES}, or save the video")
    raise FetchError("; ".join(errors))


def _found(folder: Path) -> Path | None:
    for p in sorted(folder.glob("video.*")):
        if p.suffix.lower() in (".mp4", ".mkv", ".webm", ".mov", ".flv") and p.stat().st_size > 0:
            return p
    return None
