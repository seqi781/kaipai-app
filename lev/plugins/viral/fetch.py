"""Getting the video of a breakdown from a link: yt-dlp (Douyin, TikTok, Bilibili, YouTube, Xiaohongshu, Kuaishou,
Instagram, Weibo… whatever it can open), and for Douyin, whose site wants a logged-in browser's cookies, the public
share page as a second way. The video is a reference to study, kept in the breakdown's folder only."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

MAX_MB = 800
UA_MOBILE = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
             "Version/17.5 Mobile/15E148 Safari/604.1")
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
    if platform(url) == "douyin":
        try:
            return _douyin(url, folder)
        except (FetchError, OSError, ValueError, KeyError, IndexError, TypeError) as e:
            errors.append(f"share page: {e}"[:300])
    raise FetchError("; ".join(errors))


def _found(folder: Path) -> Path | None:
    for p in sorted(folder.glob("video.*")):
        if p.suffix.lower() in (".mp4", ".mkv", ".webm", ".mov", ".flv") and p.stat().st_size > 0:
            return p
    return None


def _get(url: str, timeout: int = 30) -> tuple[str, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": UA_MOBILE, "Referer": "https://www.douyin.com/"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310  (http(s) links only, checked below)
        return r.geturl(), r.read()


def _douyin(url: str, folder: Path) -> dict:
    """Douyin through its public share page (no login): find the video id, read the page's data, download the
    video without the watermark."""
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        raise FetchError("not a web link")
    final, _ = _get(url)
    m = re.search(r"/(?:video|note|share/video)/(\d{8,})", final) or re.search(r"(?:modal_id|vid)=(\d{8,})", final)
    if not m:
        raise FetchError("no video id in the link")
    vid = m.group(1)
    _, page = _get(f"https://www.iesdouyin.com/share/video/{vid}/")
    html = page.decode("utf-8", "replace")
    m = re.search(r"window\._ROUTER_DATA\s*=\s*(\{.*?\})\s*</script>", html, re.S)
    if not m:
        raise FetchError("the share page has no video data (Douyin changed it, or wants a login)")
    data = json.loads(m.group(1))
    item = None
    for v in (data.get("loaderData") or {}).values():
        items = ((v or {}).get("videoInfoRes") or {}).get("item_list") if isinstance(v, dict) else None
        if items:
            item = items[0]
            break
    if not item:
        raise FetchError("no video in the share page's data")
    play = item["video"]["play_addr"]["url_list"][0].replace("playwm", "play")
    _, body = _get(play, timeout=120)
    if len(body) < 50_000:
        raise FetchError("the video download came back empty")
    (folder / "video.mp4").write_bytes(body)
    st = item.get("statistics") or {}
    raw = {"webpage_url": f"https://www.douyin.com/video/{vid}", "title": item.get("desc") or "",
           "uploader": (item.get("author") or {}).get("nickname") or "", "like_count": st.get("digg_count"),
           "comment_count": st.get("comment_count"), "repost_count": st.get("share_count"),
           "view_count": st.get("play_count") or None, "description": item.get("desc") or "",
           "tags": [x.get("hashtag_name") for x in item.get("text_extra") or [] if x.get("hashtag_name")],
           "duration": ((item.get("video") or {}).get("duration") or 0) / 1000 or None}
    (folder / "video.info.json").write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    return {**_info(raw, url), "file": "video.mp4"}
