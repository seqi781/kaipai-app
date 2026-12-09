"""素材理解（索引）：给 media/ 里每个素材在 .lev/index/ 下写一份 JSON，让看不到画面的智能体也知道素材里有什么。

    media/a.mp4         ->  .lev/index/a.mp4.json
    media/sub/b.mov     ->  .lev/index/sub/b.mov.json

每份索引包含：
- 基本信息（ffprobe）：类型、时长、分辨率、帧率、编码、有没有声音；
- scenes（视频）：镜头切换的时间点（秒），ffmpeg 场景检测；
- silences（有声音的）：静音段 [开始, 结束]（秒），ffmpeg silencedetect；
- 画面（视频、图片）：均匀抽几帧存到 .lev/cache/frames/<素材>/，交给小模型（Haiku）看一次，
  写出 summary（整体内容）、frames（每帧一句 + 时间 + 图片路径）、tags、notes（模糊、抖动、太暗等问题）。
- shots（LONG_S 秒以上的长视频）：均匀抽的几帧对长片子太粗（12 分钟的片子一分钟才一帧），
  所以再按镜头切换逐个镜头描述：每个镜头取中间一帧（太长的镜头每 MAX_SHOT_S 秒一帧，太短的并进前一个，
  最多 MAX_SHOTS 个），存到 .lev/cache/frames/<素材>/shots/，每 BATCH 帧给 Haiku 看一次，
  写成 [{start, end, t, desc, image}]。以前做的索引里长视频没有 shots 的，只补做这一项，别的不重做。

另外写一份总览 .lev/media.md（每个素材一行：类型、时长、内容概要、关键词、问题），智能体先读它，
要细节再打开单个 JSON，素材多时省很多 token。顺带清理已删除文件的缩略图缓存。

什么时候做：网页上传完成后在后台做；每轮对话开始前再 sync() 一次（命令行放进来的素材、
上传时还没做完的，都在这时补上，做完才开始这一轮）。新加或改过的素材（大小、修改时间变了）重新生成，
删掉的素材把索引和抽帧也删掉。同一个项目同一时间只有一个 sync() 在做，后来的等它做完。
ffmpeg 都按 lev/machine.py 的设置低优先级运行。
"""

import asyncio
import json
import math
import re
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Callable

from . import machine

VERSION = 2  # 索引格式变了就加 1，旧索引会全部重新生成
WORKERS = 4  # 同时处理几个素材（ffmpeg 另有 machine.run 的并发上限，这里主要是并发调模型）
MAX_MARKS = 300  # scenes / silences 最多记多少条
FRAME_SIZE = 512  # 抽帧的长边像素
LONG_S = 60  # 这么长（秒）以上的视频另外逐个镜头描述（shots）
MAX_SHOT_S = 15  # 一个镜头比这长就切开，每段一帧
MIN_SHOT_S = 0.5  # 比这短的镜头并进前一个
MAX_SHOTS = 300  # 一个视频最多描述多少个镜头（再多就把最短的相邻两段合并）
BATCH = 24  # 一次给模型看几帧
# 认得的素材后缀：这些读不出来就是文件坏了，要报错；别的文件（压缩包、文档、模板包……）读不出来只记成 other
MEDIA_EXTS = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".flv", ".mts", ".m2ts", ".3gp", ".mpg", ".ts",
              ".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus",
              ".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".heic", ".heif", ".tif", ".tiff"}

# on_progress(已完成数, 总数, 刚完成的文件)
Progress = Callable[[int, int, str], None]


def overview_file(workdir: Path) -> Path:
    return workdir / ".lev" / "media.md"


def index_dir(workdir: Path) -> Path:
    return workdir / ".lev" / "index"


def frames_dir(workdir: Path) -> Path:
    return workdir / ".lev" / "cache" / "frames"


def _probe(path: Path) -> dict:
    r = machine.run(["ffprobe", "-v", "error", "-print_format", "json",
                     "-show_format", "-show_streams", str(path)],
                    capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        if path.suffix.lower() not in MEDIA_EXTS:  # 不是素材，不算出错
            return {"kind": "other"}
        return {"kind": "unknown", "error": (r.stderr.replace(str(path), path.name).strip() or "ffprobe failed")[-500:]}
    info = json.loads(r.stdout or "{}")
    fmt = info.get("format", {})
    if fmt.get("format_name") == "tty":  # 纯文本文件 ffprobe 也能「读」，当成文字画面
        return {"kind": "other"}
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(fmt.get("duration") or 0) or None
    # 单帧图片（jpg/png）ffprobe 也当成 video 流，但没有时长
    container = fmt.get("format_name", "")
    if video and (not duration or container == "image2" or container.endswith("_pipe")):
        kind = "image"
    else:
        kind = "video" if video else "audio" if audio else "unknown"
    out = {"kind": kind, "duration_s": round(duration, 3) if duration and kind != "image" else None,
           "container": fmt.get("format_name")}
    if video:
        out["video"] = {"codec": video.get("codec_name"), "width": video.get("width"),
                        "height": video.get("height"), "fps": _fps(video.get("avg_frame_rate"))
                        if kind == "video" else None}
    out["audio"] = ({"codec": audio.get("codec_name"), "channels": audio.get("channels"),
                     "sample_rate": int(audio["sample_rate"]) if audio.get("sample_rate") else None}
                    if audio else None)
    return out


def _fps(rate: str | None) -> float | None:
    try:
        num, den = (rate or "").split("/")
        return round(int(num) / int(den), 3) if int(den) else None
    except ValueError:
        return None


def _marks(path: Path, info: dict) -> dict:
    """One ffmpeg pass over the file: shot changes (video) and silences (audio)."""
    video, audio = info["kind"] == "video", bool(info.get("audio"))
    if not (video or audio):
        return {}
    p = machine.profile()
    args = ["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-threads", str(p["threads"]), "-i", str(path)]
    if video:  # 降到 5 帧/秒、320 宽再比较，省时间
        args += ["-map", "0:v:0", "-vf", "fps=5,scale=320:-2,select='gt(scene,0.3)',showinfo"]
    if audio:
        args += ["-map", "0:a:0", "-af", "silencedetect=noise=-35dB:d=0.5"]
    args += ["-f", "null", "-"]
    timeout = 120 + 10 * (info.get("duration_s") or 0)
    r = machine.run(args, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    log = r.stderr
    out = {}
    if video:
        out["scenes"] = [round(float(t), 2) for t in
                         re.findall(r"Parsed_showinfo.*?pts_time:\s*([\d.]+)", log)][:MAX_MARKS]
    if audio:
        silences, start = [], None
        for kind, t in re.findall(r"silence_(start|end): (-?[\d.]+)", log):
            if kind == "start":
                start = max(0.0, float(t))
            elif start is not None:
                silences.append([round(start, 2), round(float(t), 2)])
                start = None
        if start is not None and info.get("duration_s"):
            silences.append([round(start, 2), info["duration_s"]])
        out["silences"] = silences[:MAX_MARKS]
    return out


def _frame_times(duration: float | None) -> list[float]:
    if not duration:
        return [0.0]
    n = 1 if duration < 2 else 4 if duration < 10 else 6 if duration < 30 else 9 if duration < 180 else 12
    return [round((i + 0.5) * duration / n, 2) for i in range(n)]


def grab(path: Path, t: float, dst: Path) -> float | None:
    """截 t 秒的一帧（长边 FRAME_SIZE）存成 dst；截不到就从头截（极短的片段）。返回实际截的时间，失败 None。"""
    scale = f"scale='if(gt(iw,ih),{FRAME_SIZE},-2)':'if(gt(iw,ih),-2,{FRAME_SIZE})'"
    dst.parent.mkdir(parents=True, exist_ok=True)
    for seek in ([["-ss", str(t)], []] if t else [[]]):
        r = machine.run(["ffmpeg", "-v", "error", "-y", *seek, "-i", str(path), "-frames:v", "1",
                         "-vf", scale, "-q:v", "4", str(dst)], capture_output=True, timeout=60)
        if r.returncode == 0 and dst.exists() and dst.stat().st_size:
            return t if seek else 0.0
    return None


def _frames(path: Path, info: dict, out_dir: Path) -> list[tuple[float, Path]]:
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = []
    for t in _frame_times(info.get("duration_s") if info["kind"] == "video" else None):
        dst = out_dir / f"{t:08.2f}.jpg"
        got = grab(path, t, dst)
        if got is not None:
            frames.append((got, dst))
    return frames


def shot_spans(duration: float, scenes: list[float]) -> list[list[float]]:
    """把视频按镜头切换分成段 [开始, 结束]：太短的并进前一段，太长的切开，最多 MAX_SHOTS 段。"""
    cuts = [0.0] + [t for t in sorted(scenes or []) if 0 < t < duration] + [duration]
    spans: list[list[float]] = []
    for a, b in zip(cuts, cuts[1:]):
        if spans and b - a < MIN_SHOT_S:
            spans[-1][1] = b
            continue
        n = max(1, math.ceil((b - a) / MAX_SHOT_S))
        spans += [[a + (b - a) * i / n, a + (b - a) * (i + 1) / n] for i in range(n)]
    while len(spans) > MAX_SHOTS:  # 合并最短的相邻两段
        i = min(range(len(spans) - 1), key=lambda i: spans[i + 1][1] - spans[i][0])
        spans[i][1] = spans.pop(i + 1)[1]
    return [[round(a, 2), round(b, 2)] for a, b in spans]


def shot_image(workdir: Path, rel: str, t: float) -> Path:
    return frames_dir(workdir) / rel / "shots" / f"{t:08.2f}.jpg"


def _shots(workdir: Path, src: Path, rel: str, info: dict, lang: str) -> tuple[list[dict], float]:
    """长视频逐个镜头描述。返回 (shots, 花费)。"""
    from .core import describe_media

    shutil.rmtree(frames_dir(workdir) / rel / "shots", ignore_errors=True)
    shots = []
    for a, b in shot_spans(info["duration_s"], info.get("scenes") or []):
        t = round((a + b) / 2, 2)
        dst = shot_image(workdir, rel, t)
        if grab(src, t, dst) is not None:
            shots.append({"start": a, "end": b, "t": t, "image": dst})
    batches = [shots[i:i + BATCH] for i in range(0, len(shots), BATCH)]

    async def run():
        sem = asyncio.Semaphore(3)

        async def one(n, batch):
            header = (f"File: media/{rel} (video, {info['duration_s']:.0f}s). These frames are shots "
                      f"{n * BATCH + 1}-{n * BATCH + len(batch)} of {len(shots)}, one frame from the middle of each "
                      "shot, in order. The editor uses the frame lines to find moments in a long video: for each, "
                      "say what makes this shot distinct (who/what, action, shot size, setting).")
            async with sem:
                return await describe_media(header, [(s["t"], str(s["image"])) for s in batch], lang)

        return await asyncio.gather(*(one(n, b) for n, b in enumerate(batches)))

    cost = 0.0
    for batch, d in zip(batches, asyncio.run(run())):
        cost += d.get("cost_usd") or 0
        for i, s in enumerate(batch):
            s["desc"] = d["frames"][i] if i < len(d["frames"]) else ""
    return [{**s, "image": s["image"].relative_to(workdir).as_posix()} for s in shots], cost


def _add_shots(workdir: Path, src: Path, rel: str, entry: dict, lang: str) -> None:
    if entry.get("kind") != "video" or (entry.get("duration_s") or 0) < LONG_S:
        return
    try:
        entry["shots"], cost = _shots(workdir, src, rel, entry, lang)
        entry["describe_cost_usd"] = round((entry.get("describe_cost_usd") or 0) + cost, 4)
    except Exception as e:  # noqa: BLE001  没做成不影响别的；改动素材或升级索引格式后会再试
        entry["shots_error"] = f"{type(e).__name__}: {e}"[-300:]


def _header(rel: str, info: dict, marks: dict) -> str:
    v = info.get("video") or {}
    parts = [info["kind"]]
    if info.get("duration_s"):
        parts.append(f"{info['duration_s']:.1f}s")
    if v.get("width"):
        parts.append(f"{v['width']}x{v['height']}")
    if info["kind"] == "video":
        parts.append("with sound" if info.get("audio") else "no sound")
    text = f"File: media/{rel} ({', '.join(parts)})"
    if marks.get("scenes"):
        text += "\nShot changes at (s): " + ", ".join(f"{t:g}" for t in marks["scenes"][:40])
    return text


def _analyze(workdir: Path, src: Path, rel: str, lang: str) -> dict:
    try:
        info = _probe(src)
    except Exception as e:  # noqa: BLE001
        return {"kind": "unknown", "error": str(e)[-500:]}
    try:
        marks = _marks(src, info)
    except Exception as e:  # noqa: BLE001
        marks = {"marks_error": str(e)[-300:]}
    entry = {**info, **marks}
    if info["kind"] in ("video", "image"):
        try:
            frames = _frames(src, info, frames_dir(workdir) / rel)
            if frames:
                from .core import describe_media

                d = asyncio.run(describe_media(_header(rel, info, marks), [(t, str(p)) for t, p in frames], lang))
                lines = d["frames"]
                entry.update(summary=d["summary"], tags=d["tags"], notes=d["notes"])
                entry["frames"] = [{"t": t, "image": p.relative_to(workdir).as_posix(),
                                    "desc": lines[i] if i < len(lines) else ""} for i, (t, p) in enumerate(frames)]
                entry["describe_cost_usd"] = d["cost_usd"]
        except Exception as e:  # noqa: BLE001  没看成也不影响基本信息；改动素材或升级索引格式后会再试
            entry["describe_error"] = f"{type(e).__name__}: {e}"[-300:]
        if not entry.get("describe_error"):
            _add_shots(workdir, src, rel, entry, lang)
    return entry


def needs_shots(entry: dict) -> bool:
    """以前做的索引：长视频还没有逐镜头描述（也没失败过）。"""
    return (entry.get("kind") == "video" and (entry.get("duration_s") or 0) >= LONG_S and "shots" not in entry
            and not entry.get("shots_error") and not entry.get("describe_error"))


def _line(e: dict) -> str:
    """One overview line per file: what it is and what it shows (details stay in the JSON)."""
    if e.get("kind") == "other":
        return f"- {e['file']} (other file: not video, audio or image)"
    v = e.get("video") or {}
    parts = [e.get("kind", "unknown")]
    if e.get("duration_s"):
        parts.append(f"{e['duration_s']:.1f}s")
    if v.get("width"):
        parts.append(f"{v['width']}x{v['height']}" + (f" {v['fps']:g}fps" if v.get("fps") else ""))
    if e.get("kind") == "video":
        parts.append("sound" if e.get("audio") else "no sound")
    if e.get("scenes"):
        parts.append(f"{len(e['scenes'])} shot changes")
    if e.get("shots"):
        parts.append(f"{len(e['shots'])} shots described")
    line = f"- {e['file']} ({', '.join(parts)})"
    if e.get("summary"):
        line += f": {e['summary']}"
    if e.get("tags"):
        line += f" [{', '.join(e['tags'])}]"
    if e.get("notes"):
        line += f" Notes: {e['notes']}"
    if e.get("error") or e.get("describe_error") or e.get("shots_error"):
        line += f" (analysis error: {e.get('error') or e.get('describe_error') or e.get('shots_error')})"
    return line


def _write_overview(workdir: Path) -> None:
    idx = index_dir(workdir)
    entries = []
    for f in sorted(idx.rglob("*.json")) if idx.is_dir() else []:
        try:
            entries.append(json.loads(f.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    out = overview_file(workdir)
    if not entries:
        out.unlink(missing_ok=True)
        return
    text = (f"# Media ({len(entries)} files)\n\nOne line per file in media/. Frame-by-frame descriptions, "
            "shot changes, silences and, for long videos, shot-by-shot descriptions (shots): .lev/index/<file>.json\n\n" + "\n".join(_line(e) for e in entries) + "\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


def _clean_thumbs(workdir: Path) -> None:
    """Drop cached thumbnails of files that are gone (.lev/cache/thumbs/<media|output>/<file>/<key>.jpg)."""
    root = workdir / ".lev" / "cache" / "thumbs"
    if not root.is_dir():
        return
    for f in root.glob("*.jpg"):  # old flat layout
        f.unlink(missing_ok=True)
    for folder in ("media", "output"):
        base = root / folder
        for d in sorted((d for d in base.rglob("*") if d.is_dir()), reverse=True) if base.is_dir() else []:
            if any(f.suffix == ".jpg" for f in d.iterdir() if f.is_file()) \
                    and not (workdir / folder / d.relative_to(base)).is_file():
                shutil.rmtree(d, ignore_errors=True)
            elif d.is_dir() and not any(d.iterdir()):
                d.rmdir()


_states: dict[str, dict] = {}
_states_lock = threading.Lock()


def _state(workdir: Path) -> dict:
    with _states_lock:
        return _states.setdefault(str(workdir.resolve()), {"lock": threading.Lock(), "listeners": []})


def sync(workdir: str | Path, lang: str = "en", on_progress: Progress | None = None) -> dict:
    """让 .lev/index/ 和 media/ 保持一致。返回 {"added": [...], "updated": [...], "removed": [...]}。
    lang 决定画面描述用哪种语言写。如果别处正在给这个项目做 sync，等它做完（期间也收到它的进度）。"""
    workdir = Path(workdir)
    st = _state(workdir)
    if on_progress:
        st["listeners"].append(on_progress)
    try:
        with st["lock"]:
            return _sync(workdir, lang, lambda *a: [cb(*a) for cb in list(st["listeners"])])
    finally:
        if on_progress:
            st["listeners"].remove(on_progress)


def _sync(workdir: Path, lang: str, progress: Progress) -> dict:
    media, idx = workdir / "media", index_dir(workdir)
    changes = {"added": [], "updated": [], "removed": []}
    files = [p for p in media.rglob("*") if p.is_file() and not p.name.startswith(".")] \
        if media.is_dir() else []
    wanted, todo = set(), []
    for src in files:
        rel = src.relative_to(media).as_posix()
        dst = idx / (rel + ".json")
        wanted.add(dst)
        st = src.stat()
        try:
            old = json.loads(dst.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            old = None
        # 同一个版本，或者是更新的版本写的（别的分支、线上服务比这份代码新），文件没变就不动：
        # 旧代码不能把新格式的索引降级重写，否则两边会来回重做、重复花钱
        # 以前把非素材文件记成「分析出错」的，重新看一次（只跑 ffprobe，不花钱）
        misread = old and old.get("kind") == "unknown" and old.get("error") and src.suffix.lower() not in MEDIA_EXTS
        if old and (old.get("version") or 0) >= VERSION and old.get("size") == st.st_size \
                and old.get("mtime") == st.st_mtime and not misread:
            if needs_shots(old):  # 以前的索引：只补逐镜头描述
                todo.append((src, rel, dst, st, old, True))
            continue
        todo.append((src, rel, dst, st, old, False))

    if todo:
        progress(0, len(todo), "")
        done = 0
        done_lock = threading.Lock()

        def work(item):
            nonlocal done
            src, rel, dst, st, old, shots_only = item
            if shots_only:
                entry = dict(old)
                _add_shots(workdir, src, rel, entry, lang)
            else:
                entry = {"version": VERSION, "file": f"media/{rel}", "size": st.st_size, "mtime": st.st_mtime,
                         "indexed": datetime.now().astimezone().isoformat(timespec="seconds"),
                         **_analyze(workdir, src, rel, lang)}
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(json.dumps(entry, ensure_ascii=False, indent=2), encoding="utf-8")
            with done_lock:
                changes["updated" if old else "added"].append(entry["file"])
                done += 1
                progress(done, len(todo), entry["file"])

        with ThreadPoolExecutor(WORKERS) as pool:
            list(pool.map(work, todo))

    if idx.is_dir():
        for f in sorted(idx.rglob("*.json"), reverse=True):
            if f not in wanted:
                f.unlink()
                rel = f.relative_to(idx).as_posix()[:-5]
                shutil.rmtree(frames_dir(workdir) / rel, ignore_errors=True)
                changes["removed"].append("media/" + rel)
        for d in sorted((d for d in idx.rglob("*") if d.is_dir()), reverse=True):
            if not any(d.iterdir()):
                d.rmdir()
    if any(changes.values()) or not overview_file(workdir).exists():
        _write_overview(workdir)
    _clean_thumbs(workdir)
    return changes
