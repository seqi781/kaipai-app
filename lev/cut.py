"""剪辑单（lev.cut@1 / @2 / @3）：AI 和人改的都是它。读、写、检查、出片只在这里写一份，
剪辑插件（lev/plugins/cut/）和网页接口（lev/server/）都调用这里。

    .lev/timelines/v1.json, v2.json …   每改一次存一个新版本，旧版本不动
    .lev/cache/previews/v3.mp4          v3 的小样（540p、最快档；可以删，能重建）
    output/<片名>.mp4                    成片（1080p、machine.profile() 的编码；重名加 v2、v3，不覆盖）

格式第 1 版，字段尽量少，每一项都是 ffmpeg 一条滤镜能做到的：

    {"format": "lev.cut@1", "id": "v3", "parent": "v2", "by": "agent",
     "created": "2026-12-07T18:00:00+08:00", "title": "清晨的海边", "note": "这一版改了什么",
     "aspect": "9:16" | "16:9" | "1:1",
     "segs": [{"id": "c1", "src": "media/waves.mp4", "in": 2.5, "dur": 3.0, "speed": 1,
               "fit": "cover" | "blur" | "contain",
               "move": "none" | "in" | "out" | "left" | "right" | "up" | "down",
               "text": "晨海", "text_style": "title" | "caption" | "label",
               "trans": "cut" | "fade" | "black" | "white", "trans_dur": 0,
               "why": "开头放最大的浪"}],
     "music": {"src": "media/song.mp3", "start": 0, "volume": 0.8} | null,
     "keep_audio": 1.0}

- dur 是这一段在成片里放多久（秒），用掉的素材是 in 到 in + dur × speed；片长 = 各段 dur 相加。
- trans 是转到下一段的方式：不是 cut 时，这一段多剪 trans_dur 秒的尾巴叠在下一段的开头上（xfade），
  剪点和片长都不变。最后一段的 trans 是片子怎么结束：fade / black 渐黑，white 渐白。
- 图片：in、speed 不用，dur 决定放多久，move 让它动起来。
- 段的 id 改版时保持不变（网页按 id 比较两版：哪段新增、删掉、改了）；程序补的 id 不重用旧版本用过的。
- 向前兼容：更高版本（lev.cut@4 …）写的剪辑单只读：能列出、能看，不检查、不出片、不改写。

第 2 版（lev.cut@2）在第 1 版上加了几样，全是可选的；用到了才存成 @2，没用到仍存成 @1（旧版开拍照样能出片）：

    段上   "look": 这一段的调色（盖过整条片子的；"none" = 这一段不调色）
           "focus": cover 裁掉边时保留哪里，{"x": 0-1, "y": 0-1}（0 = 左 / 上），或者随时间移动的
                    [{"t": 段里的秒数, "x", "y"}, …]（让人脸一直在竖屏中间）
    整条   "look": "none" | "warm" | "cool" | "vivid" | "film" | "bw" | "vintage" | "media/<查色表>.cube"
           "overlays": [{"id": "o1", "kind": "image" | "video" | "text", "src" / "text", "start", "dur",
                         "pos" 或 "x"/"y", "w", "style", "color", "opacity", "fade", "in", "volume", "why"}]
                       叠在画面上的图片、视频（画中画）、文字；时间按成片算
           "sounds": [{"id": "a1", "src", "start", "in", "dur", "volume", "why"}]  旁白、音效、第二首歌
           "music": {…, "duck": true}  有别的声音（说话、旁白）时自动压低配乐
           "captions": [{"start", "end", "text", "words": [[开始, 结束, "词"], …]}] + "caption_style":
                       "plain" | "box" | "karaoke"（逐词亮起）| "typewriter"（逐字出现）  整条片子的字幕

第 3 版（lev.cut@3）只多一样："captions": "auto"：按素材的转写（lev/transcript.py）出片时现算字幕，
重新剪了也跟着对上。只有用到它才存成 @3（第 2 版的代码会把它当成只读，不会拿 "auto" 去出片）。

第 4 版（lev.cut@4）多了动效片段（lev/motion.py）：段上或叠加层上写 "motion": {"plugin", "template", "props"}，
不用给 src。检查时算出渲染结果的位置填进 src（media/motion/<模板>-<哈希>.mp4，叠加层是透明的 .webm），
出小样或成片时缺了就让插件渲染。叠加层写 "kind": "motion"，铺满整个画面（模板自己决定画在哪）。
动效一律按成片尺寸（短边 1080）渲染一次，小样也用它。

第 5 版（lev.cut@5）多了字幕的字号和位置："caption_size": "s" | "m" | "l" | "xl"（默认 m），
"caption_pos": "bottom" | "lower" | "middle"（默认 bottom；lower 高一些，躲开短视频平台压在底部的标题和按钮）。
只有改了默认值才存成 @5。

出片：每段先剪成统一的尺寸、30 帧、48k 立体声（中间文件放 .lev/tmp/，用完删）；有转场、叠加层、字幕的段，
再过一遍把它们一次做上去（_piece：长段按约 5 秒一块切开，每块只看得到这几秒里的字幕）；画面用 concat 直接接起来，
不重新编码；最后混声音（原声、旁白音效、配乐，
配乐可以给人声让路），用 loudnorm 统一响度。照片只解码一次再 loop；有运镜的照片按两倍大做 zoompan，
免得抖；模糊背景先缩小再糊。文字用 ASS 字幕（libass）。ffmpeg 都走 machine.run()（低优先级）。
剪好的段、做好的每一块都留一份（lev/render_cache.py）：改一句字幕只重做那一块，改一段只重做那一段。
"""

import functools
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from . import machine, media_index, motion, render_cache, transcript

FORMAT = "lev.cut@1"  # 只用到第 1 版字段的剪辑单仍存成 @1，旧版开拍也能出片
FORMAT_V2 = "lev.cut@2"
FORMAT_V3 = "lev.cut@3"  # 只有 "captions": "auto" 才用到
FORMAT_V4 = "lev.cut@4"  # 只有动效片段（"motion"）才用到
FORMAT_V5 = "lev.cut@5"  # 只有字幕的字号、位置（caption_size / caption_pos）不是默认值才用到
FORMAT_VERSION = 5  # 这份代码能检查、出片的最高版本
ASPECTS = {"9:16": (9, 16), "16:9": (16, 9), "1:1": (1, 1)}
FITS = ("cover", "blur", "contain")
MOVES = ("none", "in", "out", "left", "right", "up", "down")
TEXT_STYLES = ("title", "caption", "label")
TRANS = ("cut", "fade", "black", "white")
LOOKS = ("none", "warm", "cool", "vivid", "film", "bw", "vintage")
POSITIONS = ("top-left", "top", "top-right", "left", "center", "right", "bottom-left", "bottom", "bottom-right")
CAPTION_STYLES = ("plain", "box", "karaoke", "typewriter")
CAPTION_SIZES = {"m": 1.0, "s": 0.8, "l": 1.35, "xl": 1.7}  # 字号倍数（第一个是默认）
CAPTION_POS = ("bottom", "lower", "middle")
MAX_OVERLAYS, MAX_SOUNDS, MAX_CAPTIONS = 20, 30, 600
# 调色预设：每个都是几条 ffmpeg 滤镜；查色表（.cube）用 lut3d
_LOOK = {
    "warm": "colorbalance=rs=0.06:bs=-0.06:rm=0.05:bm=-0.05:rh=0.03:bh=-0.03,eq=saturation=1.08",
    "cool": "colorbalance=rs=-0.05:bs=0.06:rm=-0.04:bm=0.05,eq=saturation=1.02",
    "vivid": "eq=saturation=1.3:contrast=1.06",
    "film": "curves=all='0/0.05 0.5/0.48 1/0.95',colorbalance=rs=-0.03:bs=0.04:rh=0.05:bh=-0.04,"
            "eq=saturation=0.88:contrast=1.05",
    "bw": "hue=s=0,eq=contrast=1.12",
    "vintage": "curves=preset=vintage,eq=saturation=0.85",
}
FPS = 30
SAMPLES_PER_FRAME = 48000 // FPS
BLOCK = 5 * FPS  # 有字幕、叠加层的段按这么多帧一块地做（改一句只重做一块）
MAX_SEGS = 200
MAX_SEC = 600.0
MIN_DUR, MAX_DUR = 0.2, 60.0
FINAL_SHORT, PREVIEW_SHORT = 1080, 540  # 画面短边

_ID = re.compile(r"[A-Za-z0-9_-]{1,16}")
_VID = re.compile(r"v(\d+)")
_XFADE = {"cut": "fade", "fade": "fade", "black": "fadeblack", "white": "fadewhite"}
# 运镜：zoompan 的表达式，{n} = 这一段的帧数 - 1
_MOVE = {
    "in": "z='1+0.15*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
    "out": "z='1.15-0.15*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
    "left": "z=1.15:x='(iw-iw/zoom)*(1-on/{n})':y='ih/2-(ih/zoom/2)'",
    "right": "z=1.15:x='(iw-iw/zoom)*on/{n}':y='ih/2-(ih/zoom/2)'",
    "up": "z=1.15:x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{n})'",
    "down": "z=1.15:x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*on/{n}'",
}


class CutError(Exception):
    """调用方能处理的问题：版本不存在、剪辑单不合格、出片失败……消息是英文，给智能体看。"""


# ---------- 位置 ----------

def timelines_dir(workdir) -> Path:
    return Path(workdir) / ".lev" / "timelines"


def preview_file(workdir, version: str) -> Path:
    return Path(workdir) / ".lev" / "cache" / "previews" / f"{version}.mp4"


def frame_size(aspect: str | None, final: bool) -> tuple[int, int]:
    """(宽, 高)：成片短边 1080，小样短边 540。"""
    a, b = ASPECTS.get(aspect or "", (16, 9))
    short = FINAL_SHORT if final else PREVIEW_SHORT
    if a == b:
        return short, short
    long_ = round(short * max(a, b) / min(a, b) / 2) * 2
    return (long_, short) if a > b else (short, long_)


def format_version(cut: dict) -> int:
    """lev.cut@1 -> 1；认不出的格式 -> 0。"""
    m = re.fullmatch(r"lev\.cut@(\d+)", str(cut.get("format") or FORMAT))
    return int(m.group(1)) if m else 0


# ---------- 小工具 ----------

def _num(v, default: float) -> float:
    if isinstance(v, bool) or v is None or v == "":
        return default
    try:
        x = float(v)
    except (TypeError, ValueError):
        return default
    return x if math.isfinite(x) else default


def _r2(x: float) -> float:
    return round(float(x), 2) + 0.0  # + 0.0: no -0.0


def _text(v, limit: int, lines: bool = False) -> str:
    s = v if isinstance(v, str) else ""
    s = re.sub(r"[\x00-\x09\x0b-\x1f\x7f]", " ", s.replace("\r\n", "\n"))
    s = "\n".join(" ".join(x.split()) for x in s.split("\n")).strip("\n") if lines else " ".join(s.split())
    return s.strip()[:limit]


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _media(workdir: Path, src) -> tuple[str, Path] | None:
    """'media/a.mp4'（或 'a.mp4'、media 里的绝对路径）-> ('media/a.mp4', 绝对路径)；不是 media/ 里的文件就 None。"""
    s = str(src or "").strip().replace("\\", "/")
    if not s:
        return None
    root = (workdir / "media").resolve()
    if Path(s).is_absolute():
        p = Path(s).resolve()
    else:
        s = s.removeprefix("./")
        p = (workdir / (s if s.startswith("media/") else "media/" + s)).resolve()
    if not p.is_relative_to(root) or not p.is_file() or p.name.startswith("."):
        return None
    return "media/" + p.relative_to(root).as_posix(), p


def _source(workdir: Path, rel: str, path: Path, cache: dict | None = None) -> dict:
    """素材是什么（kind、duration_s、video{width,height}、audio、summary）：索引是新的就读索引
    （.lev/index/，lev/media_index.py），不然 ffprobe。"""
    if cache is not None and rel in cache:
        return cache[rel]
    info = None
    st = path.stat()
    try:
        e = json.loads((media_index.index_dir(workdir) / (rel.removeprefix("media/") + ".json")).read_text(encoding="utf-8"))
        if e.get("size") == st.st_size and e.get("mtime") == st.st_mtime and e.get("kind"):
            info = e
    except (OSError, ValueError):
        pass
    if info is None:
        info = media_index._probe(path)  # noqa: SLF001  同一份 ffprobe 解析
    if cache is not None:
        cache[rel] = info
    return info


def _numbers(d: Path) -> list[int]:
    return [int(m.group(1)) for p in d.glob("v*.json") if (m := re.fullmatch(r"v(\d+)\.json", p.name))] \
        if d.is_dir() else []


def _whose() -> str | None:
    """Which agent is working: a background task's id (LEV_TASK_ID), or None for the agent you talk to (and you)."""
    return os.environ.get("LEV_TASK_ID") or None


def _latest(d: Path) -> str | None:
    """The latest version of whoever is working. Several agents can make videos in one project: a background task
    gets its own latest (None while it has none); the agent you talk to and the web get the latest not made by a
    background task, or the project's latest when every version is a task's."""
    nums = sorted(_numbers(d), reverse=True)
    me = _whose()
    for n in nums:
        try:
            c = json.loads((d / f"v{n}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        task = c.get("task") if isinstance(c, dict) else None
        if (task == me) if me else not task:
            return f"v{n}"
    return None if me or not nums else f"v{nums[0]}"


def _taken_ids(workdir: Path) -> set[str]:
    """已存的版本里用过的段 id（程序补 id 时不重用，免得网页把「删了一段、加了一段」看成「改了一段」）。"""
    ids = set()
    d = timelines_dir(workdir)
    for n in _numbers(d):
        try:
            c = json.loads((d / f"v{n}.json").read_text(encoding="utf-8"))
            ids.update(str(s.get("id")) for s in c.get("segs") or [] if isinstance(s, dict))
        except (OSError, ValueError, AttributeError):
            pass
    return ids


def _pick(s: dict, key: str, options: tuple, default: str, sid: str, warns: list[str]) -> str:
    v = s.get(key)
    if v is None or v == "":
        return default
    if str(v).strip().lower() in options:
        return str(v).strip().lower()
    warns.append(f"{sid}: {key} {v!r} is not one of {', '.join(options)}; used {default}.")
    return default


def _aspect_of(info: dict) -> str:
    v = info.get("video") or {}
    w, h = v.get("width") or 0, v.get("height") or 0
    if not w or not h:
        return "16:9"
    return "16:9" if w > h * 1.05 else "9:16" if h > w * 1.05 else "1:1"


def _supported(cut: dict) -> bool:
    """这份代码能检查、出片的版本（@1 到 @4）。"""
    return 1 <= format_version(cut) <= FORMAT_VERSION


# ---------- 第 2 版的字段（都是可选的） ----------

def _look(v, workdir: Path, where: str, errors: list[str], warns: list[str]) -> str:
    """调色：预设名，或 media/ 里的 .cube 查色表；不调色是 ""。"""
    s = str(v or "").strip()
    if not s or s.lower() == "none":
        return ""
    if s.lower() in LOOKS:
        return s.lower()
    if s.lower().endswith(".cube"):
        m = _media(workdir, s)
        if m:
            return m[0]
        errors.append(f"{where}: look {s!r} is not a .cube file in media/.")
        return ""
    warns.append(f"{where}: look {s!r} is not one of {', '.join(LOOKS)} or media/<file>.cube; used none.")
    return ""


def _focus(v, dur: float, sid: str, warns: list[str]) -> list[dict] | None:
    """cover 裁掉边时保留哪里：[{"t", "x", "y"}]，t 从小到大（一个点 = 不动）。"""
    if v in (None, "", False, []):
        return None
    out = []
    for p in (v if isinstance(v, list) else [v])[:60]:
        if isinstance(p, dict):
            out.append({"t": _r2(min(dur, max(0.0, _num(p.get("t"), 0.0)))),
                        "x": _r2(min(1.0, max(0.0, _num(p.get("x"), 0.5)))),
                        "y": _r2(min(1.0, max(0.0, _num(p.get("y"), 0.5))))})
    if not out:
        warns.append(f'{sid}: focus should be {{"x": 0-1, "y": 0-1}} or a list of {{"t", "x", "y"}}; ignored.')
        return None
    return sorted(out, key=lambda p: p["t"])


def _fresh_ids(raw: list, prefix: str) -> list[str]:
    """每一项的 id：自己的能用（合格、没重复）就用，不然 prefix + 下一个没人用的号。"""
    given = [str(x.get("id") or "") if isinstance(x, dict) else "" for x in raw]
    taken = {g for g in given if _ID.fullmatch(g)}
    out, seen, n = [], set(), 0
    for g in given:
        if not (_ID.fullmatch(g) and g not in seen):
            n += 1
            while f"{prefix}{n}" in taken or f"{prefix}{n}" in seen:
                n += 1
            g = f"{prefix}{n}"
        seen.add(g)
        out.append(g)
    return out


def _color(v, where: str, warns: list[str]) -> str:
    s = str(v or "").strip()
    if not s:
        return ""
    if re.fullmatch(r"#?[0-9A-Fa-f]{6}", s):
        return "#" + s.lstrip("#").upper()
    warns.append(f"{where}: color {s!r} is not #RRGGBB; used white.")
    return ""


def _place(o: dict, oid: str, default: str, warns: list[str]) -> dict:
    """叠加层放哪：pos（贴着某条边或某个角，留一点边距），或者 x / y（叠加层中心，0-1）。"""
    if o.get("x") not in (None, "") or o.get("y") not in (None, ""):
        return {"x": _r2(min(1.0, max(0.0, _num(o.get("x"), 0.5)))),
                "y": _r2(min(1.0, max(0.0, _num(o.get("y"), 0.5))))}
    return {"pos": _pick(o, "pos", POSITIONS, default, oid, warns)}


def _span(o: dict, where: str, total: float, errors: list[str], warns: list[str]) -> tuple[float, float] | None:
    """成片上的 start、dur（dur 不给就到片尾）；开始得太晚就 None。"""
    start = max(0.0, _num(o.get("start"), 0.0))
    if start > total - 0.1:
        errors.append(f"{where}: start {start:g}s is past the end of the video ({total:.2f}s).")
        return None
    room = total - start
    dur = _num(o.get("dur"), 0.0) or room
    nd = _r2(min(room, max(0.1, dur)))
    if o.get("dur") not in (None, "") and abs(nd - dur) > 0.005:
        warns.append(f"{where}: dur {dur:g}s doesn't fit (the video ends at {total:.2f}s); used {nd:g}s.")
    return _r2(start), nd


def _overlays(raw, workdir: Path, total: float, infos: dict, errors: list[str], warns: list[str],
              aspect: str = "16:9") -> list[dict]:
    """叠加层：图片、视频（画中画）、文字、动效，时间按成片算；后面的叠在前面的上面。"""
    if raw in (None, "", False, []):
        return []
    if not isinstance(raw, list):
        errors.append("overlays must be a list of objects.")
        return []
    if len(raw) > MAX_OVERLAYS:
        errors.append(f"Too many overlays: {len(raw)} (at most {MAX_OVERLAYS}).")
        raw = raw[:MAX_OVERLAYS]
    ids = _fresh_ids(raw, "o")
    out = []
    for i, o in enumerate(raw):
        if not isinstance(o, dict):
            errors.append(f"overlays[{i}] must be an object.")
            continue
        oid = ids[i]
        kind = str(o.get("kind") or "").strip().lower()
        info, rel = None, None
        if o.get("motion") is not None or kind == "motion":  # 动效：透明视频铺满画面，模板自己决定画在哪
            spec = motion.clean(o.get("motion"), workdir, oid, errors)
            span = _span(o, oid, total, errors, warns) if spec else None
            if not span:
                continue
            W, H = frame_size(aspect, True)
            item = {"id": oid, "kind": "video", "start": span[0], "dur": span[1], "motion": spec,
                    "src": motion.target(workdir, spec, W, H, motion.frames_for(span[1]), True),
                    "w": 1.0, "in": 0.0, "pos": "center",
                    "opacity": _r2(min(1.0, max(0.05, _num(o.get("opacity"), 1.0)))),
                    "fade": _r2(min(2.0, span[1] / 2, max(0.0, _num(o.get("fade"), 0.0))))}
            why = _text(o.get("why"), 200)
            if why:
                item["why"] = why
            out.append(item)
            continue
        if o.get("src") and kind != "text":
            m = _media(workdir, o.get("src"))
            if not m:
                errors.append(f"{oid}: src {o.get('src')!r} is not a file in media/.")
                continue
            rel, path = m
            info = _source(workdir, rel, path, infos)
            if info.get("kind") not in ("image", "video"):
                errors.append(f"{oid}: {rel} is {info.get('kind') or 'unreadable'}, not an image or video"
                              + (" (sound goes in sounds)." if info.get("kind") == "audio" else "."))
                continue
            kind = info["kind"]
        elif kind in ("image", "video"):
            errors.append(f"{oid}: an {kind} overlay needs a src in media/.")
            continue
        else:
            kind = "text"
        span = _span(o, oid, total, errors, warns)
        if not span:
            continue
        item = {"id": oid, "kind": kind, "start": span[0], "dur": span[1]}
        if kind == "text":
            text = _text(o.get("text"), 120, lines=True)
            if not text:
                errors.append(f"{oid}: a text overlay needs text.")
                continue
            style = _pick(o, "style", (*TEXT_STYLES, "plain"), "label", oid, warns)
            item.update(text=text, style=style)
            color = _color(o.get("color"), oid, warns)
            if color:
                item["color"] = color
            item.update(_place(o, oid, {"title": "center", "caption": "bottom"}.get(style, "top-right"), warns))
        else:
            item["src"] = rel
            item["w"] = _r2(min(1.0, max(0.05, _num(o.get("w"), 0.3))))
            if kind == "video":
                length = info.get("duration_s") or 0
                vin = max(0.0, _num(o.get("in"), 0.0))
                if length and vin > length - 0.1:
                    warns.append(f"{oid}: in {vin:g}s is past the end of {rel} ({length:g}s); started at 0s.")
                    vin = 0.0
                item["in"] = _r2(vin)
                vol = min(2.0, max(0.0, _num(o.get("volume"), 0.0)))
                if vol > 0 and info.get("audio"):
                    item["volume"] = _r2(vol)
            item.update(_place(o, oid, "top-right" if kind == "image" else "bottom-right", warns))
        item["opacity"] = _r2(min(1.0, max(0.05, _num(o.get("opacity"), 1.0))))
        item["fade"] = _r2(min(2.0, span[1] / 2, max(0.0, _num(o.get("fade"), 0.3))))
        why = _text(o.get("why"), 200)
        if why:
            item["why"] = why
        out.append(item)
    return out


def _sounds(raw, workdir: Path, total: float, infos: dict, errors: list[str], warns: list[str],
            aspect: str = "") -> list[dict]:
    """旁白、音效、第二首歌：从成片的 start 秒开始放，用文件的 in 秒往后 dur 秒。"""
    if raw in (None, "", False, []):
        return []
    if not isinstance(raw, list):
        errors.append("sounds must be a list of objects.")
        return []
    if len(raw) > MAX_SOUNDS:
        errors.append(f"Too many sounds: {len(raw)} (at most {MAX_SOUNDS}).")
        raw = raw[:MAX_SOUNDS]
    ids = _fresh_ids(raw, "a")
    out = []
    for i, x in enumerate(raw):
        if not isinstance(x, dict):
            errors.append(f"sounds[{i}] must be an object.")
            continue
        aid = ids[i]
        m = _media(workdir, x.get("src"))
        if not m:
            errors.append(f"{aid}: src {x.get('src')!r} is not a file in media/.")
            continue
        rel, path = m
        info = _source(workdir, rel, path, infos)
        if not info.get("audio"):
            errors.append(f"{aid}: {rel} has no sound.")
            continue
        start = max(0.0, _num(x.get("start"), 0.0))
        if start > total - 0.1:
            errors.append(f"{aid}: start {start:g}s is past the end of the video ({total:.2f}s).")
            continue
        length = info.get("duration_s") or 0
        sin = max(0.0, _num(x.get("in"), 0.0))
        if length and sin > length - 0.1:
            warns.append(f"{aid}: in {sin:g}s is past the end of {rel} ({length:g}s); started at 0s.")
            sin = 0.0
        room = min(total - start, length - sin) if length else total - start
        dur = _num(x.get("dur"), 0.0) or room
        nd = _r2(min(room, max(0.1, dur)))
        if x.get("dur") not in (None, "") and abs(nd - dur) > 0.005:
            warns.append(f"{aid}: dur {dur:g}s doesn't fit (the file or the video ends sooner); used {nd:g}s.")
        vol = _num(x.get("volume"), 1.0)
        if not 0 <= vol <= 2:
            nv = min(2.0, max(0.0, vol))
            warns.append(f"{aid}: volume {vol:g} is out of range (0–2); used {nv:g}.")
            vol = nv
        item = {"id": aid, "src": rel, "start": _r2(start), "in": _r2(sin), "dur": nd, "volume": _r2(vol)}
        why = _text(x.get("why"), 200)
        if why:
            item["why"] = why
        out.append(item)
    return out


def _heard(workdir: Path, items: list[dict]) -> bool:
    """这些段 / 声音用的素材里，有没有转写过的（"captions": "auto" 要用）。"""
    for x in items:
        m = _media(workdir, x.get("src"))
        if m and transcript.load(workdir, m[0], m[1]):
            return True
    return False


def _captions(raw, total: float, errors: list[str], warns: list[str]) -> list[dict]:
    """整条片子的字幕：[{"start", "end", "text", "words": [[开始, 结束, "词"], …]}]，时间按成片算。"""
    if raw in (None, "", False, []):
        return []
    if not isinstance(raw, list):
        errors.append('captions must be a list of {"start", "end", "text"}.')
        return []
    if len(raw) > MAX_CAPTIONS:
        errors.append(f"Too many caption lines: {len(raw)} (at most {MAX_CAPTIONS}).")
        raw = raw[:MAX_CAPTIONS]
    out = []
    for i, c in enumerate(raw):
        if not isinstance(c, dict):
            errors.append(f"captions[{i}] must be an object.")
            continue
        text = _text(c.get("text"), 120, lines=True)
        start, end = _num(c.get("start"), -1.0), _num(c.get("end"), -1.0)
        if not text:
            warns.append(f"captions[{i}] has no text; left out.")
            continue
        if start < 0 or end <= start:
            errors.append(f"captions[{i}] needs 0 <= start < end (seconds on the video's timeline).")
            continue
        if start > total - 0.05:
            warns.append(f"captions[{i}] starts after the video ends ({total:.2f}s); left out.")
            continue
        end = min(end, total)
        item = {"start": _r2(start), "end": _r2(end), "text": text}
        words = []
        for w in c.get("words") if isinstance(c.get("words"), list) else []:
            if isinstance(w, (list, tuple)) and len(w) >= 3:
                ws, we, wt = _num(w[0], -1.0), _num(w[1], -1.0), _text(w[2], 40)
            elif isinstance(w, dict):
                ws, we, wt = _num(w.get("start"), -1.0), _num(w.get("end"), -1.0), _text(w.get("word") or w.get("text"), 40)
            else:
                continue
            if wt and 0 <= ws < we:
                words.append([_r2(min(end, max(start, ws))), _r2(min(end, max(start, we))), wt])
        if words:
            item["words"] = sorted(words, key=lambda w: w[0])
        out.append(item)
    return sorted(out, key=lambda c: c["start"])


# ---------- 检查、存、读 ----------

def check(cut, workdir) -> tuple[dict, list[str], list[str]]:
    """检查并整理一份剪辑单（AI 交的，以后也有人改的）。返回 (整理好的剪辑单, errors, warnings)。
    有 errors 就不能存，交回去改；warnings 说明程序替它改了什么（数值夹回范围、素材不够长缩短了……）。"""
    workdir = Path(workdir)
    if isinstance(cut, str):
        try:
            cut = json.loads(cut)
        except ValueError as e:
            return {}, [f"The cut is not valid JSON: {e}"], []
    if not isinstance(cut, dict):
        return {}, ["The cut must be a JSON object."], []
    fv = format_version(cut)
    if not 1 <= fv <= FORMAT_VERSION:
        newer = " (written by a newer 开拍: update 开拍 to edit it)" if fv > FORMAT_VERSION else ""
        return {}, [f"format {cut.get('format')!r} is not {FORMAT} … lev.cut@{FORMAT_VERSION}{newer}."], []
    errors: list[str] = []
    warns: list[str] = []
    infos: dict = {}

    title = _text(cut.get("title"), 60)
    if not title:
        errors.append("title is empty: give the video a short title in the user's language (it names the exported file).")
    raw = cut.get("segs")
    if not isinstance(raw, list) or not raw:
        errors.append("segs is empty: a cut needs at least one segment.")
        raw = []
    if len(raw) > MAX_SEGS:
        errors.append(f"Too many segments: {len(raw)} (at most {MAX_SEGS}).")
        raw = raw[:MAX_SEGS]

    used = [str(s.get("id")) for s in raw if isinstance(s, dict) and _ID.fullmatch(str(s.get("id") or ""))]
    counter = max((int(m.group(1)) for i in [*_taken_ids(workdir), *used] if (m := re.fullmatch(r"c(\d+)", i))),
                  default=0)

    def new_id() -> str:
        nonlocal counter
        counter += 1
        return f"c{counter}"

    segs: list[dict] = []
    seen: set[str] = set()
    first_info = None
    for i, s in enumerate(raw):
        if not isinstance(s, dict):
            errors.append(f"segs[{i}] must be an object.")
            continue
        sid = str(s.get("id") or "")
        if not _ID.fullmatch(sid):
            sid = new_id()
        elif sid in seen:
            new = new_id()
            warns.append(f"Two segments were called {sid}; the second one is now {new}.")
            sid = new
        seen.add(sid)
        spec = None
        if s.get("motion") is not None:  # 动效片段：src 等定了画面比例再算
            spec = motion.clean(s.get("motion"), workdir, sid, errors)
            if spec is None:
                continue
            rel, info = "", {"kind": "video"}
        else:
            m = _media(workdir, s.get("src"))
            if not m:
                errors.append(f"{sid}: src {s.get('src')!r} is not a file in media/.")
                continue
            rel, path = m
            info = _source(workdir, rel, path, infos)
            first_info = first_info or info
        kind = info.get("kind")
        if kind not in ("video", "image"):
            errors.append(f"{sid}: {rel} is {kind or 'unreadable'}, not a video or image"
                          + (" (a song goes in music)." if kind == "audio" else "."))
            continue
        img = kind == "image"
        dur = _num(s.get("dur"), 3.0)
        if not MIN_DUR <= dur <= MAX_DUR:
            nd = min(MAX_DUR, max(MIN_DUR, dur))
            warns.append(f"{sid}: dur {dur:g}s is out of range ({MIN_DUR:g}–{MAX_DUR:g}s); used {nd:g}s.")
            dur = nd
        speed, start = 1.0, 0.0
        if not img and not spec:
            speed = _num(s.get("speed"), 1.0)
            if not 0.25 <= speed <= 4:
                ns = min(4.0, max(0.25, speed))
                warns.append(f"{sid}: speed {speed:g} is out of range (0.25–4); used {ns:g}.")
                speed = ns
            speed = _r2(speed)
            start = max(0.0, _num(s.get("in"), 0.0))
            length = info.get("duration_s") or 0
            if length:
                if start > length - 0.1:  # 入点在素材结尾之后
                    ns = _r2(max(0.0, length - dur * speed))
                    warns.append(f"{sid}: in {start:g}s is past the end of {rel} ({length:g}s); started at {ns:g}s.")
                    start = ns
                left = (length - start) / speed
                if left < dur - 0.005:
                    nd = math.floor(left * 100) / 100
                    if nd < MIN_DUR:
                        errors.append(f"{sid}: only {left:.2f}s of {rel} is left after {start:g}s.")
                        continue
                    warns.append(f"{sid}: {rel} has only {nd:g}s left after {start:g}s"
                                 + (f" at speed {speed:g}" if speed != 1 else "") + f"; shortened from {dur:g}s to {nd:g}s.")
                    dur = nd
        seg = {
            "id": sid, "src": rel, "in": _r2(start), "dur": _r2(dur), "speed": speed,
            "fit": _pick(s, "fit", FITS, "cover", sid, warns),
            "move": _pick(s, "move", MOVES, "none", sid, warns),
            "text": _text(s.get("text"), 80, lines=True),
            "text_style": _pick(s, "text_style", TEXT_STYLES, "caption", sid, warns),
            "trans": _pick(s, "trans", TRANS, "cut", sid, warns),
            "trans_dur": _num(s.get("trans_dur"), 0.0),
            "why": _text(s.get("why"), 200),
        }
        if spec:
            seg["motion"] = spec
        look = _look(s.get("look"), workdir, sid, errors, warns)  # 第 2 版：只在用到时才写进去
        if look:
            seg["look"] = look
        elif str(s.get("look") or "").strip().lower() == "none":
            seg["look"] = "none"  # 这一段不调色，整条片子有 look 也不跟
        focus = _focus(s.get("focus"), seg["dur"], sid, warns)
        if focus:
            seg["focus"] = focus
        segs.append(seg)

    # 转场长度：叠在下一段开头上，最长是下一段的一半（最后一段是片尾渐黑 / 渐白，最长是它自己）
    for i, seg in enumerate(segs):
        if seg["trans"] == "cut":
            seg["trans_dur"] = 0.0
            continue
        asked = seg["trans_dur"]
        hi = min(2.0, segs[i + 1]["dur"] / 2 if i + 1 < len(segs) else seg["dur"])
        td = _r2(min(hi, max(0.1, asked or 0.5)))
        if asked and abs(td - asked) > 0.005:
            warns.append(f"{seg['id']}: trans_dur {asked:g}s doesn't fit; used {td:g}s.")
        seg["trans_dur"] = td

    music = None
    mraw = cut.get("music")
    if isinstance(mraw, str):
        mraw = {"src": mraw}
    if isinstance(mraw, dict) and mraw.get("src"):
        m = _media(workdir, mraw.get("src"))
        if not m:
            errors.append(f"music: {mraw.get('src')!r} is not a file in media/.")
        else:
            rel, path = m
            info = _source(workdir, rel, path, infos)
            if not info.get("audio"):
                errors.append(f"music: {rel} has no sound.")
            else:
                mstart = max(0.0, _num(mraw.get("start"), 0.0))
                length = info.get("duration_s") or 0
                if length and mstart >= length - 0.5:
                    warns.append(f"music: start {mstart:g}s is past the end of {rel} ({length:g}s); started at 0s.")
                    mstart = 0.0
                vol = _num(mraw.get("volume"), 0.8)
                if not 0 <= vol <= 2:
                    nv = min(2.0, max(0.0, vol))
                    warns.append(f"music: volume {vol:g} is out of range (0–2); used {nv:g}.")
                    vol = nv
                music = {"src": rel, "start": _r2(mstart), "volume": _r2(vol)}
                if mraw.get("duck"):
                    music["duck"] = True
    elif mraw not in (None, "", False) and not isinstance(mraw, dict):
        errors.append('music must be {"src": "media/<audio file>", "start": seconds, "volume": 0-2} or null.')

    keep = _num(cut.get("keep_audio"), 0.2 if music else 1.0)
    if not 0 <= keep <= 1:
        nk = min(1.0, max(0.0, keep))
        warns.append(f"keep_audio {keep:g} is out of range (0–1); used {nk:g}.")
        keep = nk

    aspect = str(cut.get("aspect") or "").strip()
    if aspect not in ASPECTS:
        guess = _aspect_of(first_info or {})
        if segs:
            ref = next((s["src"] for s in segs if "motion" not in s), "")
            warns.append((f"aspect {aspect!r} is not 9:16, 16:9 or 1:1" if aspect else "No aspect given")
                         + f"; used {guess}" + (f" (the shape of {ref})." if ref else "."))
        aspect = guess
    FW, FH = frame_size(aspect, True)
    for seg in segs:
        if "motion" in seg:
            seg["src"] = motion.target(workdir, seg["motion"], FW, FH, _motion_frames(seg), False)

    total = sum(s["dur"] for s in segs)
    if total > MAX_SEC:
        errors.append(f"The video would be {total:.0f}s long; at most {MAX_SEC:.0f}s.")
    clean = {"format": FORMAT, "title": title, "note": _text(cut.get("note"), 200), "aspect": aspect,
             "segs": segs, "music": music, "keep_audio": _r2(keep)}
    # 第 2 版的字段：用到哪个写哪个；一个都没用就还是 @1
    look = _look(cut.get("look"), workdir, "look", errors, warns)
    if look:
        clean["look"] = look
    if total > 0:
        for key, fn in (("overlays", _overlays), ("sounds", _sounds)):
            items = fn(cut.get(key), workdir, total, infos, errors, warns, aspect=aspect)
            if items:
                clean[key] = items
        if str(cut.get("captions") or "").strip().lower() == "auto":  # 按转写自动生成，出片时才算
            if _heard(workdir, [*(segs if keep >= 0.5 else []), *(clean.get("sounds") or [])]):
                clean["captions"] = "auto"
            else:
                errors.append('captions "auto" needs a transcript: call transcribe on the footage where people talk '
                              "(or on the voice-over) first" + (", and keep_audio 0.5 or more." if keep < 0.5 else "."))
        else:
            captions = _captions(cut.get("captions"), total, errors, warns)
            if captions:
                clean["captions"] = captions
        if clean.get("captions"):
            clean["caption_style"] = _pick(cut, "caption_style", CAPTION_STYLES, "plain", "captions", warns)
            for key, options in (("caption_size", tuple(CAPTION_SIZES)), ("caption_pos", CAPTION_POS)):
                v = _pick(cut, key, options, options[0], "captions", warns)
                if v != options[0]:
                    clean[key] = v
    if "caption_size" in clean or "caption_pos" in clean:
        clean["format"] = FORMAT_V5
    elif any("motion" in x for x in [*segs, *(clean.get("overlays") or [])]):
        clean["format"] = FORMAT_V4
    elif clean.get("captions") == "auto":
        clean["format"] = FORMAT_V3
    elif any(k in clean for k in ("look", "overlays", "sounds", "captions")) or (music or {}).get("duck") \
            or any("look" in s or "focus" in s for s in segs):
        clean["format"] = FORMAT_V2
    return clean, errors, warns


def _create(path: Path, text: str) -> bool:
    """原子地新建一个文件；名字已被占用（别的会话先存了）就返回 False。"""
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    try:
        os.link(tmp, path)
        return True
    except FileExistsError:
        return False
    except OSError:  # 这个磁盘不支持硬链接
        if path.exists():
            return False
        os.replace(tmp, path)
        return True
    finally:
        tmp.unlink(missing_ok=True)


def save(workdir, cut: dict, by: str = "agent", based_on: str | None = None) -> dict:
    """把检查过的剪辑单存成下一个版本（v1、v2……），返回存好的内容。旧版本不动。
    parent = based_on（AI 读来改的那一版，存在才算），不然是最新的一版。"""
    d = timelines_dir(workdir)
    d.mkdir(parents=True, exist_ok=True)
    nums = _numbers(d)
    if based_on and _VID.fullmatch(str(based_on)) and (d / f"{based_on}.json").is_file():
        parent = str(based_on)
    else:
        parent = _latest(d)
    body = {k: v for k, v in cut.items() if k not in ("format", "id", "parent", "by", "created")}
    fmt = cut.get("format") if cut.get("format") in (FORMAT, FORMAT_V2, FORMAT_V3, FORMAT_V4, FORMAT_V5) else FORMAT  # check() 定的
    n = max(nums, default=0)
    while True:
        n += 1
        doc = {"format": fmt, "id": f"v{n}", "parent": parent, "by": by if by in ("agent", "user") else "agent",
               "created": _now(), **body}
        if _whose():  # made by a background task: it and the others each find their own latest
            doc["task"] = _whose()
        if _create(d / f"v{n}.json", json.dumps(doc, ensure_ascii=False, indent=2) + "\n"):
            return doc


def load(workdir, version: str | None = None) -> dict:
    """读一个版本（不给就是「我的」最新一版，见 _latest）。版本号写 v3 或 3 都行。"""
    d = timelines_dir(workdir)
    if version is None or str(version).strip() in ("", "latest"):
        version = _latest(d)
        if not version:
            others = ", ".join(f"v{n}" for n in sorted(_numbers(d)))
            if others and _whose():
                raise CutError(f"You haven't made a cut in this task yet (start one with cut_propose). Versions made "
                               f"by others here: {others}; read one only if your brief says to start from it.")
            raise CutError("There is no cut yet.")
    version = str(version).strip().lower()
    if version.isdigit():
        version = "v" + version
    if not _VID.fullmatch(version):
        raise CutError(f"No version {version!r} (versions are v1, v2 …).")
    try:
        cut = json.loads((d / f"{version}.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise CutError(f"There is no version {version}.") from None
    except (OSError, ValueError) as e:
        raise CutError(f"Can't read {version}: {e}") from None
    if not isinstance(cut, dict):
        raise CutError(f"{version} is not a cut.")
    cut["id"] = version
    return cut


def _motion_frames(seg: dict) -> int:
    """动效段要渲染多少帧：段长加转场多剪的尾巴，再多一帧。"""
    return motion.frames_for(_num(seg.get("dur"), 3.0) + _num(seg.get("trans_dur"), 0.0)) + 1


def _render_motion(workdir: Path, cut: dict) -> None:
    """剪辑单里的动效还没渲染的，现在渲染（按成片尺寸，小样也用它）。"""
    W, H = frame_size(cut.get("aspect"), True)
    jobs = [(s, False, _motion_frames(s)) for s in cut.get("segs") or [] if isinstance(s, dict)]
    jobs += [(o, True, motion.frames_for(_num(o.get("dur"), 1.0))) for o in cut.get("overlays") or []
             if isinstance(o, dict)]
    for item, alpha, frames in jobs:
        spec, rel = item.get("motion"), str(item.get("src") or "")
        if not isinstance(spec, dict):
            continue
        if not re.fullmatch(r"media/motion/[A-Za-z0-9-]+\.(mp4|webm)", rel):
            raise CutError(f"{item.get('id')}: motion src {rel!r} is not where motion goes; propose the cut again.")
        try:
            motion.ensure(workdir, spec, rel, W, H, frames, alpha)
        except motion.MotionError as e:
            raise CutError(f"{item.get('id')}: {e}") from None


def _total(cut: dict) -> float:
    return _r2(sum(_num(s.get("dur"), 0) for s in cut.get("segs") or [] if isinstance(s, dict)))


def _rendering(workdir, vid: str, quality: str = "preview") -> bool:
    """这一版是不是正在渲染：它的临时文件夹在、最近 10 分钟还有动静（渲染崩了留下的旧文件夹不算）。"""
    now = time.time()
    try:
        return any(p.is_dir() and now - p.stat().st_mtime < 600
                   for p in (Path(workdir) / ".lev" / "tmp").glob(f"{quality}-{vid}-*"))
    except OSError:
        return False


def versions(workdir) -> list[dict]:
    """所有版本，旧的在前（网页的版本轨道用）：id、parent、by、created、title、note、aspect、
    segs（段数）、duration、preview（小样做好没有）、rendering（小样正在做，比如命令行里刚交的版本）、
    readonly（更新的开拍写的，这里只能看）。"""
    d = timelines_dir(workdir)
    out = []
    for n in sorted(_numbers(d)):
        vid = f"v{n}"
        try:
            c = json.loads((d / f"{vid}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(c, dict):
            continue
        segs = c.get("segs") if isinstance(c.get("segs"), list) else []
        out.append({"id": vid, "parent": c.get("parent"), "by": c.get("by"), "task": c.get("task"),
                    "created": c.get("created"),
                    "title": c.get("title") or "", "note": c.get("note") or "", "aspect": c.get("aspect"),
                    "segs": len(segs), "duration": _total(c), "preview": preview_file(workdir, vid).is_file(),
                    "readonly": not _supported(c)})
        out[-1]["rendering"] = not out[-1]["preview"] and _rendering(workdir, vid)
    return out


def read(workdir, version: str | None = None) -> dict:
    """给智能体改之前看的：剪辑单、每段用的素材概要、所有版本。"""
    workdir = Path(workdir)
    vs = versions(workdir)
    if not vs and version in (None, "", "latest"):
        return {"version": None, "versions": [],
                "hint": "No cut yet. Read .lev/media.md, then propose the first version with cut_propose."}
    cut = load(workdir, version)
    infos: dict = {}
    sources: dict = {}
    srcs = [s.get("src") for s in cut.get("segs") or [] if isinstance(s, dict)]
    srcs.append((cut.get("music") or {}).get("src"))
    for key in ("overlays", "sounds"):
        srcs += [x.get("src") for x in cut.get(key) or [] if isinstance(x, dict)]
    for src in srcs:
        if not src or src in sources:
            continue
        m = _media(workdir, src)
        if not m and str(src).startswith("media/motion/"):
            sources[src] = {"motion": "rendered with the next preview"}
            continue
        if not m:
            sources[src] = {"missing": True}
            continue
        info = _source(workdir, m[0], m[1], infos)
        v = info.get("video") or {}
        item = {"kind": info.get("kind"), "duration": info.get("duration_s"),
                "size": f"{v['width']}x{v['height']}" if v.get("width") else None,
                "sound": bool(info.get("audio")), "summary": info.get("summary")}
        sources[src] = {k: x for k, x in item.items() if x not in (None, "")}
    pf = preview_file(workdir, cut["id"])
    out = {"version": cut["id"], "cut": cut, "duration": _total(cut),
           "preview": pf.relative_to(workdir).as_posix() if pf.is_file() else None, "sources": sources,
           "versions": [{"id": v["id"], "by": v["by"], "note": v["note"]} for v in vs]}
    if not _supported(cut):
        out["readonly"] = f"{cut.get('format')} is newer than this 开拍 (up to lev.cut@{FORMAT_VERSION}): it can be read, not rendered."
    return out


# ---------- 出片 ----------

def _font() -> str:
    """字幕字体：系统自带的中文字体（libass 找不到时会自己换一个）。"""
    return {"darwin": "PingFang SC", "win32": "Microsoft YaHei"}.get(sys.platform, "Noto Sans CJK SC")


def _breaks(widths: list[float], width: float, size: float) -> set[int]:
    """在哪几个位置另起一行：行数和贪心折行一样少，但各行差不多宽（不会把最后一两个字甩到下一行），
    每行都不超过 width。"""
    total = sum(widths)
    if total <= width:
        return set()
    n = math.ceil(total / width)
    eff = total / n
    while True:
        starts, line = set(), 0.0
        for i, w in enumerate(widths):
            if line > 0 and line + w > eff + 1e-6:
                starts.add(i)
                line = 0.0
            line += w
        if len(starts) < n or eff >= width:
            return starts
        eff = min(width, eff + size * 0.25)


def _wrap(text: str, size: int, width: int) -> str:
    """中文没有空格，libass 不一定会折行：按字宽估一下，超出画面就自己折，各行折得差不多长。"""
    out = []
    for line in text.split("\n"):
        if not re.search(r"[⺀-鿿가-힯＀-￯]", line):
            out.append(line)
            continue
        starts = _breaks([size * (1.0 if ord(ch) >= 0x2e80 else 0.55) for ch in line], width, size)
        cur = ""
        for i, ch in enumerate(line):
            if i in starts:
                out.append(cur)
                cur = ""
            cur += ch
        out.append(cur)
    return "\n".join(out)


def _ts(x: float) -> str:
    """ASS 的时间：0:00:01.50。"""
    cs = max(0, round(x * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _esc(text: str) -> str:
    """文字放进 ASS：大括号、反斜杠换成全角（不会被当成特效代码），换行写成 \\N。"""
    return text.replace("\\", "＼").replace("{", "｛").replace("}", "｝").replace("\n", r"\N")


def _ass(text: str, style: str, dur: float, W: int, H: int) -> str:
    """一段文字的 ASS 字幕：大标题在正中弹出来，字幕在下面淡入，小标签在左上角带底色。"""
    m = min(W, H)
    size, align, border, outline, spacing, anim = {
        "title": (round(m * 0.1), 5, 1, max(2, round(m * 0.006)), 2, r"{\fad(120,200)\fscx70\fscy70\t(0,220,\fscx100\fscy100)}"),
        "caption": (round(m * 0.058), 2, 1, max(2, round(m * 0.004)), 0, r"{\fad(150,150)}"),
        "label": (round(m * 0.045), 7, 3, max(2, round(m * 0.012)), 0, r"{\fad(150,150)}"),
    }.get(style) or (round(m * 0.058), 2, 1, max(2, round(m * 0.004)), 0, r"{\fad(150,150)}")
    mv, mh = round(H * (0.1 if style == "caption" else 0.06)), round(W * 0.07)
    body = _esc(_wrap(text, size, W - 2 * mh))
    ts = _ts
    back = "&H80000000" if border == 3 else "&H64000000"
    return ("[Script Info]\nScriptType: v4.00+\n"
            f"PlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: S,{_font()},{size},&H00FFFFFF,&H00FFFFFF,{back},&H00000000,-1,0,0,0,100,100,{spacing},0,"
            f"{border},{outline},0,{align},{mh},{mh},{mv},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
            f"Dialogue: 0,{ts(0)},{ts(dur)},S,,0,0,0,,{anim}{body}\n")


def _atempo(speed: float) -> str:
    """变速的声音：atempo 一次只能 0.5–2 倍，超出就串几个。"""
    parts, s = [], speed
    while s > 2.0 + 1e-9:
        parts.append("atempo=2")
        s /= 2
    while s < 0.5 - 1e-9:
        parts.append("atempo=0.5")
        s /= 0.5
    if abs(s - 1) > 1e-3:
        parts.append(f"atempo={s:.4f}")
    return "".join("," + p for p in parts)


def _even(x: float) -> int:
    return max(2, int(round(x / 2)) * 2)


def _encoder(final: bool) -> list[str]:
    p = machine.profile()
    threads = str(p.get("threads") or 1)
    if final:
        return [*(p.get("h264") or ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-threads", threads]),
                "-pix_fmt", "yuv420p"]
    return ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "27", "-g", str(FPS * 2), "-threads", threads,
            "-pix_fmt", "yuv420p"]


def _ff(args: list[str], cwd: Path, timeout: float = 3600) -> None:
    try:
        r = machine.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        raise CutError(f"ffmpeg took more than {timeout / 60:.0f} minutes and was stopped; the cut itself is fine. The "
                       "computer may be busy: try again later, or shorten or simplify the part that renders slowly.") from None
    if r.returncode != 0:
        lines = [l for l in r.stderr.replace(str(cwd) + "/", "").splitlines() if l.strip()]
        raise CutError("ffmpeg failed: " + " | ".join(lines[-4:])[-600:])


def _made(out: Path, parts: list, run, used: list[str]) -> str:
    """做出 out 这个中间文件：同样的东西以前做过（parts 完全一样）就直接拿来（记进 used），不然跑 run() 并留一份。
    返回它的哈希，给后面用到它的步骤算自己的哈希。"""
    k = render_cache.key(*parts)
    out.unlink(missing_ok=True)  # 可能是缓存里那份的硬链接：先断开，免得 ffmpeg 直接写进缓存
    if render_cache.take(k, out):
        used.append(k)
    else:
        run()
        render_cache.keep(k, out)
    return k


def _lerp(points: list[tuple[float, float]]) -> str:
    """随时间（这一段里的秒数 t）线性变化的数，写成 ffmpeg 表达式：[(t, 值), …]，t 从小到大。"""
    if not points:
        return "0.5"
    expr = f"{points[-1][1]:.4f}"
    for (t0, v0), (t1, v1) in reversed(list(zip(points, points[1:]))):
        mid = f"{v1:.4f}" if t1 - t0 < 0.01 else f"({v0:.4f}+({v1 - v0:.4f})*(t-{t0:.3f})/{t1 - t0:.3f})"
        expr = f"if(lt(t,{t1:.3f}),{mid},{expr})"
    if len(points) > 1:
        expr = f"if(lt(t,{points[0][0]:.3f}),{points[0][1]:.4f},{expr})"
    return expr


def _render_seg(tmp: Path, i: int, s: dict, src: Path, info: dict, frames: int, tail: int, last: bool,
                keep: float, W: int, H: int, enc: list[str], look: str, lut: Path | None, colors: tuple[str, str],
                used: list[str]) -> tuple[Path, str]:
    """剪一段：统一成 W×H、30 帧、48k 立体声（后面才能接起来）。frames = 这一段在片子里的帧数，
    tail = 给转场多剪的尾巴帧数。中间文件用 mkv + PCM 声音，接的时候不会有声音缝隙。
    look = 调色预设名；lut = 查色表文件（look 是 media/….cube 时）。colors = 统一颜色标记的滤镜（开头, 结尾），见 _colors。返回 (文件, 哈希)；以前剪过一样的就直接用。"""
    img = info.get("kind") == "image"
    n = frames + tail + (1 if tail else 0)  # 尾巴多一帧，xfade 不会因为差一帧把画面丢掉
    length = n / FPS
    main = frames / FPS
    speed = 1.0 if img else float(s.get("speed") or 1)
    move = s.get("move") or "none"
    k = 2 if img and move != "none" else 1  # 照片要动：按两倍大适配再做 zoompan，免得抖
    fw, fh = W * k, H * k
    fit = s.get("fit") or "cover"
    if fit == "blur":  # 模糊背景：先缩小四倍再糊，便宜
        bw, bh = _even(fw / 4), _even(fh / 4)
        fitg = (f"split[p][q];[p]scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},boxblur=10,"
                f"scale={fw}:{fh},eq=brightness=-0.07[bg];[q]scale={fw}:{fh}:force_original_aspect_ratio=decrease[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2")
    elif fit == "contain":
        fitg = f"scale={fw}:{fh}:force_original_aspect_ratio=decrease,pad={fw}:{fh}:(ow-iw)/2:(oh-ih)/2:black"
    else:
        fitg = f"scale={fw}:{fh}:force_original_aspect_ratio=increase,crop={fw}:{fh}"
        pts = [p for p in s.get("focus") or [] if isinstance(p, dict)][:1 if img else None]
        if pts:  # 裁掉边时保留哪里：一个点就固定，几个点就跟着时间移动（照片只有一帧，只看第一个点）
            fx, fy = (_lerp([(_num(p.get("t"), 0.0), _num(p.get(a), 0.5)) for p in pts]) for a in ("x", "y"))
            fitg += f":x='(iw-ow)*{fx}':y='(ih-oh)*{fy}'"
    pre = "setsar=1" if img else f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},setsar=1"
    post = ["setsar=1"]
    if img:  # 照片只解码一次，适配好以后用 loop 重复（-loop 1 每帧都要重新解码，大照片慢十倍）
        post += [f"loop=loop={n - 1}:size=1:start=0", f"setpts=N/{FPS}/TB"]
    else:  # 素材不够长：停在最后一帧
        post += [f"tpad=stop_mode=clone:stop_duration={length + 1:.3f}", f"trim=end_frame={n}"]
    if move in _MOVE:
        post.append(f"zoompan={_MOVE[move].format(n=max(1, n - 1))}:d=1:s={W}x{H}:fps={FPS}")
    if look in _LOOK:  # 调色在文字之前：字不跟着变色
        post.append(_LOOK[look])
    elif lut:  # 查色表拷进临时文件夹，滤镜里只写文件名，路径里的特殊字符不用转义
        shutil.copyfile(lut, tmp / f"lut{i}.cube")
        post.append(f"lut3d=file=lut{i}.cube")
    ass = None
    if s.get("text"):
        ass = _ass(s["text"], s.get("text_style") or "caption", main, W, H)
        (tmp / f"t{i}.ass").write_text(ass, encoding="utf-8")
        post.append(f"subtitles=t{i}.ass")
    if last and s.get("trans") in ("fade", "black", "white"):  # 片尾渐黑 / 渐白
        d = min(float(s.get("trans_dur") or 0.5), main)
        post.append(f"fade=t=out:st={main - d:.3f}:d={d:.3f}" + (":color=white" if s["trans"] == "white" else ""))
    post.append("format=yuv420p" + colors[1])
    graph = [f"[0:v]{colors[0]}{pre},{fitg},{','.join(post)}[v]"]

    args = ["ffmpeg", "-v", "error", "-y", "-nostdin"]
    if img:
        args += ["-i", str(src)]
    else:
        args += ["-ss", f"{float(s.get('in') or 0):.3f}", "-t", f"{length * speed + 0.5:.3f}", "-i", str(src)]
    if not img and info.get("audio") and keep > 0:
        graph.append(f"[0:a]asetpts=PTS-STARTPTS{_atempo(speed)},aresample=48000,"
                     f"aformat=sample_fmts=s16:channel_layouts=stereo,apad,atrim=end_sample={n * SAMPLES_PER_FRAME},"
                     f"afade=t=in:d=0.015,afade=t=out:st={max(0.0, main - 0.015):.4f}:d=0.015[a]")
        amap = "[a]"
    else:
        args += ["-f", "lavfi", "-t", f"{length:.4f}", "-i", "anullsrc=r=48000:cl=stereo"]
        amap = "1:a"
    out = tmp / f"s{i}.mkv"
    args += ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", amap, "-frames:v", str(n),
             "-r", str(FPS), *enc, "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", "-t", f"{length:.4f}", out.name]
    # 临时文件名里的序号不算进哈希：前面加一段、挪了位置，这一段照样能用
    plain = [a.replace(f"t{i}.ass", "t.ass").replace(f"lut{i}.cube", "lut.cube") for a in args[:-1]]
    parts = ["seg", plain, render_cache.stamp(src), ass, render_cache.stamp(lut) if lut else None]
    return out, _made(out, parts, lambda: _ff(args, tmp), used)


@functools.lru_cache(maxsize=512)
def _color_of(path: str, size: int, mtime: int) -> tuple[str, ...]:
    """一个素材的颜色标记：(range, primaries, transfer, space)，没写的是 unknown。"""
    try:
        r = machine.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=color_range,color_primaries,color_transfer,color_space", "-of", "json", path],
                        capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace")
        st = (json.loads(r.stdout or "{}").get("streams") or [{}])[0]
    except (OSError, ValueError, subprocess.SubprocessError):
        st = {}
    return tuple(str(st.get(k) or "unknown") for k in ("color_range", "color_primaries", "color_transfer", "color_space"))


def _colors(items: list[tuple]) -> list[tuple[str, str]]:
    """每段给 _render_seg 的 colors。画面是直接接起来的，各段的编码头要一样，不然有的播放器会花屏、变色：几个素材的
    颜色标记不一样时，都标成第一个有标记的视频的（以前一次烧字幕时，整条也是跟着第一段的）。一样就什么都不加。"""
    found = [_color_of(*render_cache.stamp(src)) for _, src, _, _, _ in items]
    if len(set(found)) == 1:
        return [("", "")] * len(items)
    named = [c for c, it in zip(found, items) if it[2].get("kind") != "image" and c[1:] != ("unknown",) * 3]
    _, prim, trc, space = named[0] if named else ("", *["unknown"] * 3)
    tail = f",setparams=range=tv:color_primaries={prim}:color_trc={trc}:colorspace={space}"
    return [("scale=in_range=pc:out_range=tv," if c[0] == "pc" and it[2].get("kind") != "image" else "", tail)
            for c, it in zip(found, items)]


def _concat(tmp: Path, parts: list[tuple[Path, int]]) -> Path:
    """画面接起来：(文件, 帧数) 一个接一个，不重新编码。写明每个多长，毫秒的零头不会越攒越多。"""
    out = tmp / "joined.mkv"
    (tmp / "list.txt").write_text("".join(f"file '{f.name}'\nduration {n / FPS:.6f}\n" for f, n in parts), encoding="utf-8")
    _ff(["ffmpeg", "-v", "error", "-y", "-nostdin", "-f", "concat", "-safe", "0", "-i", "list.txt",
         "-map", "0:v:0", "-c", "copy", out.name], tmp)
    return out


def _seg_sound(tmp: Path, files: list[Path], frames: list[int], sound: bool) -> Path:
    """各段自己的声音接成一条（转场多剪的尾巴不要）；哪段都没有声音就是一条静音。"""
    out = tmp / "segs.wav"
    args = ["ffmpeg", "-v", "error", "-y", "-nostdin"]
    if sound:
        args += [x for f in files for x in ("-i", f.name)]
        g = [f"[{i}:a]atrim=end_sample={n * SAMPLES_PER_FRAME},asetpts=PTS-STARTPTS[a{i}]" for i, n in enumerate(frames)]
        g.append("".join(f"[a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1[a]")
        args += ["-filter_complex", ";".join(g), "-map", "[a]"]
    else:
        args += ["-f", "lavfi", "-t", f"{sum(frames) / FPS:.4f}", "-i", "anullsrc=r=48000:cl=stereo"]
    _ff([*args, "-c:a", "pcm_s16le", out.name], tmp)
    return out


_CJK = "⺀-鿿가-힯"
_PUNCT = "，。！？、；：,.!?;:…）)」』”’》"
_TOKEN = re.compile(rf"([{re.escape(_PUNCT)}]+)|([{_CJK}])|([^\s{_CJK}{re.escape(_PUNCT)}]+)|(\s+)")


def _grid(pos: str) -> tuple[int, int]:
    """pos -> (列, 行)：0 = 左 / 上，1 = 中，2 = 右 / 下。"""
    return (0 if "left" in pos else 2 if "right" in pos else 1,
            0 if pos.startswith("top") else 2 if pos.startswith("bottom") else 1)


def _xy(o: dict, margin: int) -> tuple[str, str]:
    """图片 / 视频叠加层左上角的位置（overlay 滤镜的表达式：W、H 是画面，w、h 是叠加层）。"""
    if "x" in o or "y" in o:
        return f"W*{_num(o.get('x'), 0.5):.4f}-w/2", f"H*{_num(o.get('y'), 0.5):.4f}-h/2"
    col, row = _grid(o.get("pos") or "top-right")
    return [str(margin), "(W-w)/2", f"W-w-{margin}"][col], [str(margin), "(H-h)/2", f"H-h-{margin}"][row]


def _tokens(text: str) -> list[str]:
    """字幕拆成「词」：中日韩文字一个字一个，其他文字按空格分；标点、空格、换行跟着前一个词。"""
    out: list[str] = []
    for punct, cjk, word, space in _TOKEN.findall(text):
        if cjk or word:
            out.append(cjk or word)
        elif out:
            out[-1] += punct or ("\n" if "\n" in space else " ")
        elif punct:
            out.append(punct)
    return out


def _karaoke(c: dict, size: int, width: int, tag: str = "k") -> str:
    """逐词计时的一行字幕：{\\k 厘秒}词……（tag "ko"：没念到的连描边一起藏起来，用于逐字出现）。
    有 words 就用它的时间，没有就按字数平均分；超出画面宽就在词之间折行。"""
    a, b = _num(c.get("start"), 0.0), _num(c.get("end"), 0.0)
    words = [w for w in c.get("words") or [] if isinstance(w, list) and len(w) >= 3]
    toks: list[tuple[float, str]] = []
    if words:
        for i, (ws, _, wt) in enumerate(words):
            nxt = words[i + 1][2] if i + 1 < len(words) else ""
            joined = not nxt or re.search(f"[{_CJK}]$", wt) or re.match(f"[{_CJK}{re.escape(_PUNCT)}]", nxt)
            toks.append((_num(ws, a), wt + ("" if joined else " ")))
        end = _num(words[-1][1], b)
    else:
        parts = _tokens(c.get("text") or "")
        weights = [max(1, len(p.strip())) for p in parts]
        t = a
        for p, w in zip(parts, weights):
            toks.append((t, p))
            t += (b - a) * w / (sum(weights) or 1)
        end = b
    # 折行：每段（写死的换行之间）各自均衡地折，不把最后一两个字甩到下一行
    widths = [sum(size * (1.0 if ord(ch) >= 0x2e80 else 0.55) for ch in text.replace("\n", "")) for _, text in toks]
    starts: set[int] = set()
    first = 0
    for i, (_, text) in enumerate(toks):
        if text.endswith("\n") or i == len(toks) - 1:
            starts |= {first + k for k in _breaks(widths[first:i + 1], width, size)}
            first = i + 1
    out = []
    if toks and toks[0][0] > a + 0.01:
        out.append(rf"{{\{tag}{round((toks[0][0] - a) * 100)}}}")
    for i, (t0, text) in enumerate(toks):
        t1 = toks[i + 1][0] if i + 1 < len(toks) else end
        cs = max(1, round((t1 - a) * 100) - round((t0 - a) * 100))
        if i in starts:
            out.append(r"\N")
        out.append(rf"{{\{tag}{cs}}}{_esc(text.replace(chr(10), ''))}")
        if text.endswith("\n") and i + 1 < len(toks):
            out.append(r"\N")
    return "".join(out)


def _wid(w: str) -> float:
    """一个词在字幕里大概多宽：汉字、全角标点算 1，其他字母算 0.55，再加词间的空格。"""
    return sum(1.0 if ord(ch) >= 0x2e80 else 0.55 for ch in w) + (0 if re.match(f"[{_CJK}]", w) else 0.3)


def _balance_lines(ws: list[list], max_w: float) -> list[list[list]]:
    """一个短语比一行还宽：分成差不多宽的几行，尽量断在「的、了、着」后面或「和、但、都、就」这类字前面。"""
    out = []
    while ws:
        total = sum(_wid(w[2]) for w in ws)
        if total <= max_w:
            out.append(ws)
            break
        target = total / math.ceil(total / max_w)
        best, best_score, acc = 1, None, 0.0
        for i in range(1, len(ws)):
            acc += _wid(ws[i - 1][2])
            if acc > max_w:
                break
            if acc < target * 0.6:
                continue
            good = ws[i - 1][2][-1:] in "的了着地得过" or ws[i][2][:1] in "和与或但而就都也还又在是把被让给从对向跟为"
            score = abs(acc - target) - (target * 0.25 if good else 0)
            if best_score is None or score < best_score:
                best, best_score = i, score
        out.append(ws[:best])
        ws = ws[best:]
    return out


def auto_captions(workdir: Path, cut: dict) -> list[dict]:
    """"captions": "auto"：按转写结果（lev/transcript.py）生成字幕，时间换算到成片上。每段用到的那截素材
    （in 起 dur × speed 秒）里念到的词，放到这一段在成片上的位置（变速也算上）；旁白（sounds）同理。
    原声 keep_audio 不到 0.5 算背景声，不配字幕。
    每句话各自断行：太长就按标点和宽度拆开，停顿超过 1 秒另起一行，剪开的地方算两句；行末的逗号句号去掉。
    两个声音同时说话时，两行字幕同时出（叠在一起，不会把两句的词搅在一起）。"""
    said: list[list[list]] = []  # 一句一组：[[成片上开始, 结束, 词], …]

    def take(src, a: float, b: float, at: float, speed: float) -> None:
        m = _media(workdir, src)
        tr = transcript.load(workdir, m[0], m[1]) if m else None
        for line in (tr or {}).get("lines") or []:
            ws = [[at + (max(s, a) - a) / speed, at + (min(e, b) - a) / speed, str(w[2])]
                  for w in line.get("words") or [] if a <= ((s := _num(w[0], 0.0)) + (e := _num(w[1], 0.0))) / 2 < b]
            if ws:
                said.append(ws)

    t0, keep = 0.0, _num(cut.get("keep_audio"), 1.0)
    for s in cut.get("segs") or []:
        dur, speed = _num(s.get("dur"), 0.0), _num(s.get("speed"), 1.0) or 1.0
        if keep >= 0.5:  # 原声调得很小（背景声）就不配字幕，跟配乐让路的规则一样
            a = _num(s.get("in"), 0.0)
            take(s.get("src"), a, a + dur * speed, t0, speed)
        t0 += dur
    for x in cut.get("sounds") or []:
        a = _num(x.get("in"), 0.0)
        take(x.get("src"), a, a + _num(x.get("dur"), 0.0), _num(x.get("start"), 0.0), 1.0)

    # 一行最宽多少（一个汉字算 1）：竖屏、方屏最多 13 个字，横屏 20 个；字号大了按画面实际放得下的算
    # （左右各留 7%），不然一行字幕在画面上又被折成两行，折的地方可能把一个词拆开（「品/行」）
    aw, ah = ASPECTS.get(cut.get("aspect"), (9, 16))
    fits = int(aw * 0.86 / min(aw, ah) / _caption_factor(cut))
    max_w = max(5, min(20 if aw > ah else 13, fits))
    lines: list[dict] = []

    def add(cur: list[list]) -> None:
        cur = [list(w) for w in cur]
        while cur:  # 行末不要逗号句号
            cur[-1][2] = cur[-1][2].rstrip("，。、；：,.;: ")
            if cur[-1][2]:
                break
            cur.pop()
        if cur:
            lines.append({"start": _r2(cur[0][0]), "end": _r2(cur[-1][1]),
                          "text": transcript.join_words([w[2] for w in cur]),
                          "words": [[_r2(w[0]), _r2(w[1]), w[2]] for w in cur]})

    for ws in said:
        phrases, cur = [], []  # 按标点、停顿切成短语
        for w in ws:
            if cur and w[0] - cur[-1][1] > 1.0:
                phrases.append(cur)
                cur = []
            cur.append(w)
            if re.search(r"[，。！？、；：,.!?;:…]$", w[2]):
                phrases.append(cur)
                cur = []
        if cur:
            phrases.append(cur)
        line, width = [], 0.0  # 短语拼成行：拼不下就换行，一句话说完也换行
        for ph in phrases:
            for part in _balance_lines(ph, max_w):
                pw = sum(_wid(w[2]) for w in part)
                if line and (width + pw > max_w or part[0][0] - line[-1][1] > 1.0):
                    add(line)
                    line, width = [], 0.0
                line += part
                width += pw
                if re.search(r"[。！？!?….]$", part[-1][2]):
                    add(line)
                    line, width = [], 0.0
        add(line)
    lines.sort(key=lambda c: c["start"])
    for c in lines:  # 每行至少 0.8 秒，说完多停 0.3 秒，但不压到后面的一行
        want = max(c["end"] + 0.3, c["start"] + 0.8)
        nxt = min((d["start"] for d in lines if d is not c and d["start"] >= c["end"]), default=want)
        c["end"] = _r2(max(c["end"], min(want, nxt)))
    return lines


def _style(name: str, size: int, *, primary: str = "&H00FFFFFF", secondary: str = "&H00FFFFFF",
           back: str = "&H64000000", spacing: int = 0, border: int = 1, outline: int = 2, align: int = 2,
           mh: int = 0, mv: int = 0) -> str:
    """一行 ASS 样式（白字黑边；border 3 = 带底色的框，框的颜色是 back；secondary = 逐词计时里还没念到的颜色）。"""
    return (f"Style: {name},{_font()},{size},{primary},{secondary},{back},&H00000000,-1,0,0,0,100,100,"
            f"{spacing},0,{border},{outline},0,{align},{mh},{mh},{mv},1\n")


def _caption_factor(cut: dict) -> float:
    """字幕字号占画面短边的比例（字幕样式、caption_size 都算上）。"""
    cs = cut.get("caption_style") if cut.get("caption_style") in CAPTION_STYLES else "plain"
    return CAPTION_SIZES.get(cut.get("caption_size"), 1.0) * (
        0.066 if cs in ("karaoke", "typewriter") else 0.055 if cs == "box" else 0.058)


def _overlay_ass(cut: dict, W: int, H: int) -> str | None:
    """文字叠加层和字幕写成一份 ASS（时间按成片算）；都没有就 None。"""
    texts = [o for o in cut.get("overlays") or [] if isinstance(o, dict) and o.get("kind") == "text" and o.get("text")]
    caps = [c for c in cut.get("captions") or [] if isinstance(c, dict) and c.get("text")]
    if not texts and not caps:
        return None
    m = min(W, H)
    mh, mv = round(W * 0.05), round(H * 0.04)
    sizes = {"title": round(m * 0.1), "caption": round(m * 0.058), "label": round(m * 0.045), "plain": round(m * 0.05)}
    styles = [_style("title", sizes["title"], spacing=2, outline=max(2, round(m * 0.006)), align=5, mh=mh, mv=mv),
              _style("caption", sizes["caption"], outline=max(2, round(m * 0.004)), mh=mh, mv=round(H * 0.1)),
              _style("label", sizes["label"], back="&H80000000", border=3, outline=max(2, round(m * 0.012)),
                     align=9, mh=mh, mv=mv),
              _style("plain", sizes["plain"], outline=max(2, round(m * 0.004)), align=9, mh=mh, mv=mv)]
    events = []
    for o in texts:
        style = o.get("style") if o.get("style") in sizes else "label"
        start = _num(o.get("start"), 0.0)
        if "x" in o or "y" in o:
            tags = rf"\an5\pos({round(W * _num(o.get('x'), 0.5))},{round(H * _num(o.get('y'), 0.5))})"
        else:
            col, row = _grid(o.get("pos") or "top-right")
            tags = rf"\an{7 - 3 * row + col}"
        if re.fullmatch(r"#[0-9A-F]{6}", str(o.get("color") or "")):
            c = o["color"]
            tags += rf"\1c&H{c[5:7]}{c[3:5]}{c[1:3]}&"
        if _num(o.get("opacity"), 1) < 1:
            tags += rf"\alpha&H{round((1 - _num(o.get('opacity'), 1)) * 255):02X}&"
        if (f := round(_num(o.get("fade"), 0) * 1000)) > 0:
            tags += rf"\fad({f},{f})"
        if style == "title":
            tags += r"\fscx70\fscy70\t(0,220,\fscx100\fscy100)"
        body = _esc(_wrap(o["text"], sizes[style], W - 2 * mh))
        events.append(f"Dialogue: 1,{_ts(start)},{_ts(start + _num(o.get('dur'), 1))},{style},,0,0,0,,{{{tags}}}{body}\n")
    if caps:
        cs = cut.get("caption_style") if cut.get("caption_style") in CAPTION_STYLES else "plain"
        timed = cs in ("karaoke", "typewriter")
        k = CAPTION_SIZES.get(cut.get("caption_size"), 1.0)
        size, mc = round(m * _caption_factor(cut)), round(W * 0.07)  # 一行能放几个字：auto_captions 按同样的算
        # 位置：bottom 离底边 10%；lower 离底边 26%（短视频平台底部压着标题和按钮）；middle 正中
        pos = cut.get("caption_pos") if cut.get("caption_pos") in CAPTION_POS else "bottom"
        align, mv = (5, 0) if pos == "middle" else (2, round(H * (0.26 if pos == "lower" else 0.1)))
        if cs == "box":
            styles.append(_style("cap", size, back="&H80000000", border=3, outline=max(2, round(m * k * 0.012)),
                                 align=align, mh=mc, mv=mv))
        else:  # karaoke：念到的词变黄（主色），还没念到的是白色（第二色）；typewriter：还没念到的是透明的
            styles.append(_style("cap", size, primary="&H0000E5FF" if cs == "karaoke" else "&H00FFFFFF",
                                 secondary="&HFFFFFFFF" if cs == "typewriter" else "&H00FFFFFF",
                                 outline=max(2, round(m * k * (0.005 if timed else 0.004))), align=align, mh=mc, mv=mv))
        for c in caps:
            body = (_karaoke(c, size, W - 2 * mc, "ko" if cs == "typewriter" else "k") if timed
                    else _esc(_wrap(c["text"], size, W - 2 * mc)))
            events.append(f"Dialogue: 0,{_ts(_num(c.get('start'), 0))},{_ts(_num(c.get('end'), 0))},cap,,0,0,0,,{body}\n")
    return ("[Script Info]\nScriptType: v4.00+\n"
            f"PlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n" + "".join(styles) +
            "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "".join(events))


def _blocks(n: int, first: int = 0) -> list[tuple[int, int]]:
    """一段 n 帧切成几块：[(从第几帧, 到第几帧), …]，每块约 BLOCK 帧，第一块至少 first 帧（转场要在一块里）。"""
    marks = [0]
    while n - (nxt := marks[-1] + max(BLOCK, first if len(marks) == 1 else 0)) >= BLOCK // 2:
        marks.append(nxt)
    return list(zip(marks, [*marks[1:], n]))


def _lines_in(cut: dict, a: float, b: float) -> tuple[dict, float]:
    """成片上 a 到 b 秒看得见的文字叠加层和字幕：(只剩它们的剪辑单, 从哪一秒画起)。
    几句同时出现时，后来的会让开先来的（libass 记着谁先到）。所以 a 那一刻已经有几句叠着的，连同它们前面首尾相叠的
    一起带上，从最早的一句画起，位置才和整条一起画时一样；其他时候从 a 画起。"""
    groups: dict = {}
    for kind in ("overlays", "captions"):
        for k, x in enumerate(cut.get(kind) or []):
            if not isinstance(x, dict) or not x.get("text") or (kind == "overlays" and x.get("kind") != "text"):
                continue
            t0 = _num(x.get("start"), 0.0)
            t1 = t0 + _num(x.get("dur"), 1) if kind == "overlays" else _num(x.get("end"), 0)
            if kind == "captions":
                where = "captions"
            elif "x" in x or "y" in x:
                where = k  # 位置写死的不躲别人
            else:
                where = _grid(x.get("pos") or "top-right")[1]
            groups.setdefault(where, []).append((t0, t1, kind, k))
    keep, warm = {"overlays": set(), "captions": set()}, a
    for rows in groups.values():
        mine = [x for x in rows if x[0] < b - 1e-3 and x[1] > a + 1e-3]
        before = [x for x in mine if x[0] < a]
        if before:
            t = min(x[0] for x in before)
            while more := [x for x in rows if x not in mine and x[0] < a and x[1] > t + 1e-3]:
                mine += more
                t = min(t, *(x[0] for x in more))
            if len([x for x in mine if x[0] < a]) > 1:
                warm = min(warm, t)
        for _, _, kind, k in mine:
            keep[kind].add(k)
    return {**cut, **{kind: [x for k, x in enumerate(cut.get(kind) or []) if k in keep[kind]] for kind in keep}}, warm


def _earlier(x: dict, base: float) -> dict:
    """一个叠加层或一句字幕，时间整个往前挪 base 秒。"""
    out = {**x, "start": _num(x.get("start"), 0.0) - base}
    if "end" in x:
        out["end"] = _num(x.get("end"), 0.0) - base
    if isinstance(x.get("words"), list):
        out["words"] = [[_num(w[0], 0.0) - base, _num(w[1], 0.0) - base, *w[2:]]
                        if isinstance(w, list) and len(w) >= 3 else w for w in x["words"]]
    return out


def _piece(tmp: Path, name: str, seg: tuple[Path, str], f0: int, f1: int, at: int, prev: tuple | None, cut: dict,
           layers: list[tuple[dict, Path]], W: int, H: int, enc: list[str], used: list[str]) -> Path:
    """做好一块画面：这一段（剪好的文件, 哈希）的第 f0 到 f1 帧，在成片上从第 at 帧开始。
    prev：和上一段之间的转场，(上一段的文件, 哈希, 它的帧数, 转场帧数, 转场)，叠在这一块的开头上。
    叠加层和字幕只放这几秒里看得见的：图片、视频按时间叠在画面上（后面的在上面），文字和字幕写进一份 ASS。
    时间从 base（这些东西里最早开始的）算起，不写成片上的时间：前面加了段、整体后移，这一块照样能用以前做好的。"""
    n, a, b = f1 - f0, at / FPS, (at + f1 - f0) / FPS
    layers = [(o, src) for o, src in layers
              if (t := _num(o.get("start"), 0.0)) < b - 1e-3 and t + _num(o.get("dur"), 1.0) > a + 1e-3]
    cut, warm = _lines_in(cut, a, b)
    lines = [*cut["overlays"], *cut["captions"]]
    base = min([a, *(_num(x.get("start"), 0.0) for x in [*lines, *(o for o, _ in layers)])])
    cut = {**cut, "overlays": [_earlier(x, base) for x in cut["overlays"]],
           "captions": [_earlier(x, base) for x in cut["captions"]]}
    ass = _overlay_ass(cut, W, H)

    def clock(first: float, skip: int = 0) -> str:
        """每帧的时间 = first 秒起一帧一帧数；多半毫秒，整帧开始的东西不会因为小数晚一帧。"""
        return f"setpts=round(((N-{skip})/{FPS}+{first:.4f}+0.0005)*90000)"

    # 文件名先用记号代替，哈希里不带序号
    SEG, PREV, ASS = "\0seg\0", "\0prev\0", "\0ass\0"
    # 从半帧前开始找：中间文件的时间只精确到毫秒，这样一定落在第 f0 帧上
    args = ["ffmpeg", "-v", "error", "-y", "-nostdin", *(["-ss", f"{(f0 - 0.5) / FPS:.4f}"] if f0 else []), "-i", SEG]
    g, cur, k = [f"[0:v]trim=end_frame={n},settb=1/90000,setpts=N*{90000 // FPS}[s]"], "s", 1
    if prev:
        _, _, pf, tail, trans = prev
        args += ["-ss", f"{(pf - 0.5) / FPS:.4f}", "-i", PREV]
        g.append(f"[1:v]trim=end_frame={tail + 1},settb=1/90000,setpts=N*{90000 // FPS}[q]")
        g.append(f"[q][s]xfade=transition={_XFADE.get(trans, 'fade')}:duration={tail / FPS:.4f}:offset=0[x]")
        cur, k = "x", 2
    g.append(f"[{cur}]{clock(a - base)}[m]")
    cur = "m"
    margin = round(min(W, H) * 0.04)
    for k, (o, src) in enumerate(layers, k):
        start, dur = _num(o.get("start"), 0.0) - base, _num(o.get("dur"), 1.0)
        frames = max(1, round(dur * FPS))
        ow = _even(W * _num(o.get("w"), 0.3))
        if o.get("kind") == "image":  # 只解码一次，缩好以后 loop
            args += ["-i", str(src)]
            chain = f"[{k}:v]scale={ow}:-2,format=rgba,loop=loop={frames - 1}:size=1:start=0,setpts=N/{FPS}/TB"
        else:  # 视频不够长：停在最后一帧；这一块之后的不用解码
            args += [*(["-c:v", "libvpx-vp9"] if o.get("_vp9") else []),
                     "-ss", f"{_num(o.get('in'), 0.0):.3f}", "-t", f"{min(dur, b - base - start) + 0.5:.3f}", "-i", str(src)]
            chain = (f"[{k}:v]setpts=PTS-STARTPTS,fps={FPS},scale={ow}:-2,format=rgba,"
                     f"tpad=stop_mode=clone:stop_duration={dur + 1:.3f},trim=end_frame={frames},setpts=N/{FPS}/TB")
        if (f := _num(o.get("fade"), 0.0)) > 0:
            chain += f",fade=t=in:st=0:d={f:.3f}:alpha=1,fade=t=out:st={max(0.0, dur - f):.3f}:d={f:.3f}:alpha=1"
        if (op := _num(o.get("opacity"), 1.0)) < 1:
            chain += f",colorchannelmixer=aa={op:.3f}"
        g.append(chain + f",setpts=PTS+{start:.4f}/TB[o{k}]")
        x, y = _xy(o, margin)
        g.append(f"[{cur}][o{k}]overlay=x='{x}':y='{y}':eof_action=pass"
                 f":enable='between(t,{start:.4f},{start + dur:.4f})'[b{k}]")
        cur = f"b{k}"
    if ass:
        early = int((a - warm) * FPS + 1e-6)  # 前面垫几帧空的，只为让字幕从 warm 画起，画完扔掉
        g.append(f"[{cur}]" + (f"tpad=start={early},{clock(a - base, early)}," if early else "") + f"subtitles={ASS}"
                 + (f",trim=start_frame={early}" if early else "") + "[t]")
        cur = "t"
    g.append(f"[{cur}]format=yuv420p,setpts=N*{90000 // FPS}[vout]")
    args += ["-filter_complex", ";".join(g), "-map", "[vout]", "-an", "-frames:v", str(n), "-r", str(FPS), *enc]
    out = tmp / f"{name}.mkv"

    def run() -> None:
        names = {SEG: seg[0].name, PREV: prev[0].name if prev else "", ASS: f"{name}.ass"}
        if ass:
            (tmp / names[ASS]).write_text(ass, encoding="utf-8")
        real = []
        for x in args:
            for mark, file in names.items():
                x = x.replace(mark, file)
            real.append(x)
        _ff([*real, out.name], tmp)

    _made(out, ["piece", args, seg[1], prev and prev[1], ass, [render_cache.stamp(src) for _, src in layers]], run, used)
    return out


def _pieces(tmp: Path, segs: list[dict], done: list[tuple[Path, str]], frames: list[int], tails: list[int], cut: dict,
            layers: list[tuple[dict, Path]], W: int, H: int, enc: list[str], used: list[str], pool) -> list[tuple[Path, int]]:
    """成片的画面一块块做好，按顺序：[(文件, 帧数), …]。没有转场、叠加层、字幕的段，剪好的就是，不再编码一遍。"""
    out, at = [], 0
    for i, n in enumerate(frames):
        a, b = at / FPS, (at + n) / FPS
        seen = any(_num(o.get("start"), 0.0) < b - 1e-3 and _num(o.get("start"), 0.0) + _num(o.get("dur"), 1.0) > a + 1e-3
                   for o, _ in layers)
        lines, _ = _lines_in(cut, a, b)
        tail = tails[i - 1] if i else 0
        if not (tail or tails[i] or seen or lines["overlays"] or lines["captions"]):
            out.append((done[i][0], n))
        else:
            prev = (*done[i - 1], frames[i - 1], tail, segs[i - 1].get("trans")) if tail else None
            for f0, f1 in _blocks(n, tail):
                out.append((pool.submit(_piece, tmp, f"p{i}-{f0}", done[i], f0, f1, at + f0, None if f0 else prev, cut,
                                        layers, W, H, enc, used), f1 - f0))
        at += n
    try:
        return [(f if isinstance(f, Path) else f.result(), n) for f, n in out]
    except BaseException:
        for f, _ in out:
            if not isinstance(f, Path):
                f.cancel()
        raise


def _video_frames(path: Path) -> int | None:
    r = machine.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                     "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(path)],
                    capture_output=True, text=True, timeout=300, encoding="utf-8", errors="replace")
    try:
        return int(r.stdout.strip().split(",")[0])
    except ValueError:
        return None


LOUDNORM = "loudnorm=I=-14:TP=-1.5:LRA=11"


def _loudness(tmp: Path, name: str) -> dict | None:
    """量一下响度（loudnorm 的第一遍）；整段几乎没声音就返回 None（这时不能统一响度，会算出 NaN）。"""
    r = machine.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", name, "-af", f"{LOUDNORM}:print_format=json",
                     "-f", "null", "-"], cwd=tmp, capture_output=True, text=True, timeout=600, encoding="utf-8", errors="replace")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)
    try:
        d = json.loads(m.group(0)) if m else {}
        keys = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
        if any(not math.isfinite(float(d[k])) for k in keys) or float(d["input_i"]) < -70:
            return None
    except (KeyError, ValueError, TypeError):
        return None
    return d


def _mix(tmp: Path, voice: Path, cut: dict, music: Path | None, total: float, sound: bool,
         sounds: list[tuple[dict, Path]], picture: Path) -> Path:
    """原声 × keep_audio + 旁白音效（sounds：按时间放好）+ 配乐（循环、淡入淡出；duck 时有别的声音就压低），
    再按量出来的响度统一到 -14 LUFS（两遍，线性，不会忽大忽小）；片尾渐黑 / 渐白时声音一起收。
    voice：各段自己的声音（_seg_sound）；sound：有没有哪段用了素材自己的声音。picture：接好的画面。"""
    keep = _num(cut.get("keep_audio"), 1.0)
    m = cut.get("music") or {}
    args = ["ffmpeg", "-v", "error", "-y", "-nostdin", "-i", voice.name]
    g, others = [], []
    if keep > 0 and sound:
        g.append(f"[0:a]volume={keep:.3f}[o]")
        others.append("[o]")
    k = 0
    for x, src in sounds or []:
        k += 1
        start, dur = _num(x.get("start"), 0.0), _num(x.get("dur"), 1.0)
        f = min(0.05, dur / 4)  # 头尾各淡一点点，免得咔哒一声
        args += ["-ss", f"{_num(x.get('in'), 0.0):.3f}", "-t", f"{dur:.3f}", "-i", str(src)]
        g.append(f"[{k}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                 f"afade=t=in:d={f:.3f},afade=t=out:st={max(0.0, dur - f):.3f}:d={f:.3f},"
                 f"volume={_num(x.get('volume'), 1.0):.3f},adelay=delays={round(start * 1000)}:all=1[s{k}]")
        others.append(f"[s{k}]")
    parts = list(others)
    if music:
        k += 1
        args += ["-stream_loop", "-1", "-ss", f"{_num(m.get('start'), 0):.3f}", "-i", str(music)]
        g.append(f"[{k}:a]atrim=0:{total:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
                 f"aformat=sample_fmts=fltp:channel_layouts=stereo,afade=t=in:d=0.15,"
                 f"afade=t=out:st={max(0.0, total - 1.5):.3f}:d={min(1.5, total):.3f},"
                 f"volume={_num(m.get('volume'), 0.8):.3f}[m]")
        # duck：旁白音效响的时候配乐自动压低（正常说话约 13 dB，实测）；原声开到 0.5 以上（在听人说话）也算，
        # 开得小只是环境声，不让配乐让路
        speech = [p for p in others if p != "[o]" or keep >= 0.5]
        if m.get("duck") and speech:
            if len(speech) > 1:
                g.append("".join(speech) + f"amix=inputs={len(speech)}:normalize=0:duration=longest[voice]")
            g.append(f"{speech[0] if len(speech) == 1 else '[voice]'}asplit=2[keep][sc]")
            g.append("[m][sc]sidechaincompress=threshold=0.005:ratio=20:attack=20:release=500:level_sc=2[md]")
            parts = ["[keep]", "[md]", *(p for p in others if p not in speech)]
        else:
            parts.append("[m]")
    if not parts:
        g.append("[0:a]volume=0[a]")  # 不要声音
    elif len(parts) == 1:
        g.append(f"{parts[0]}apad[a]")
    else:
        g.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,apad[a]")
    _ff([*args, "-filter_complex", ";".join(g), "-map", "[a]", "-c:a", "pcm_f32le", "-ar", "48000",
         "-t", f"{total:.4f}", "mix.wav"], tmp)
    af = []
    stats = _loudness(tmp, "mix.wav") if parts else None
    if stats:
        af.append(f"{LOUDNORM}:measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
                  f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
                  f":offset={stats['target_offset']}:linear=true")
    af.append("aresample=48000")
    end = (cut.get("segs") or [{}])[-1]
    if end.get("trans") in ("fade", "black", "white"):
        d = min(_num(end.get("trans_dur"), 0.5), total)
        af.append(f"afade=t=out:st={total - d:.3f}:d={d:.3f}")
    out = tmp / "out.mp4"
    _ff(["ffmpeg", "-v", "error", "-y", "-nostdin", "-i", picture.name, "-i", "mix.wav", "-map", "0:v",
         "-map", "1:a",
         "-c:v", "copy", "-af", ",".join(af), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-t", f"{total:.4f}", "-movflags", "+faststart", out.name], tmp)
    return out


def _title_file(title) -> str:
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', " ", str(title or ""))
    return " ".join(name.split()).strip(" .")[:80] or "Untitled"


def _place_output(src: Path, folder: Path, title) -> Path:
    """成片放进 output/<片名>.mp4；已经有了就加 v2、v3（不覆盖）。"""
    folder.mkdir(parents=True, exist_ok=True)
    base = _title_file(title)
    n = 1
    while True:
        dst = folder / (f"{base}.mp4" if n == 1 else f"{base} v{n}.mp4")
        n += 1
        if dst.exists():
            continue
        try:
            os.link(src, dst)
        except FileExistsError:
            continue
        except OSError:
            os.replace(src, dst)
        return dst


def render(workdir, version: str | None = None, quality: str = "preview") -> dict:
    """出片。quality = "preview"：小样 → .lev/cache/previews/<版本>.mp4（540p、最快档）；
    "final"：成片 → output/<片名>.mp4（1080p、这台机器的编码设置，用原文件；重名加 v2、v3）。
    返回 {"version", "file"（相对项目）, "duration"}。出错抛 CutError。"""
    workdir = Path(workdir)
    cut = load(workdir, version)
    if not _supported(cut):
        raise CutError(f"{cut['id']} uses {cut.get('format')}, which this 开拍 can't render: update 开拍.")
    final = quality == "final"
    W, H = frame_size(cut.get("aspect"), final)
    segs = [s for s in cut.get("segs") or [] if isinstance(s, dict)]
    if not segs:
        raise CutError(f"{cut['id']} has no segments.")
    _render_motion(workdir, cut)

    def media(item: dict, where: str, key: str = "src") -> tuple[str, Path]:
        m = _media(workdir, item.get(key))
        if not m:
            raise CutError(f"{where}: {item.get(key)} is no longer in media/.")
        return m

    infos: dict = {}
    items = []
    for s in segs:
        rel, src = media(s, str(s.get("id")))
        look = s.get("look") or cut.get("look") or ""  # 段上的调色盖过整条片子的
        if look == "none":  # 段上写明不调色
            look = ""
        lut = media({"look": look}, str(s.get("id")), "look")[1] if look and look not in _LOOK else None
        items.append((s, src, _source(workdir, rel, src, infos), look, lut))
    music = media(cut["music"], "music")[1] if cut.get("music") else None
    layers, sounds = [], []
    for o in cut.get("overlays") or []:
        if isinstance(o, dict) and o.get("kind") in ("image", "video"):
            rel, src = media(o, str(o.get("id")))
            if (_source(workdir, rel, src, infos).get("video") or {}).get("codec") == "vp9":
                o = {**o, "_vp9": True}  # ffmpeg 自带的 vp9 解码器不认透明通道，要用 libvpx
            layers.append((o, src))
            if o.get("kind") == "video" and _num(o.get("volume"), 0.0) > 0:  # 画中画要出声：当成一条声音
                sounds.append(({k: o.get(k) for k in ("start", "in", "dur", "volume")}, src))
    for x in cut.get("sounds") or []:
        if isinstance(x, dict):
            sounds.append((x, media(x, str(x.get("id")))[1]))
    last = len(segs) - 1
    frames = [max(1, round(_num(s.get("dur"), 3) * FPS)) for s in segs]
    tails = [0 if i == last or (s.get("trans") or "cut") == "cut" else
             min(max(1, round(_num(s.get("trans_dur"), 0.5) * FPS)), frames[i + 1]) for i, s in enumerate(segs)]
    total = sum(frames) / FPS
    keep = _num(cut.get("keep_audio"), 1.0)
    enc = _encoder(final)
    tmp_root = workdir / ".lev" / "tmp"
    tmp_root.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f"{'final' if final else 'preview'}-{cut['id']}-", dir=tmp_root))
    try:
        if cut.get("captions") == "auto":  # 按转写现算，重新剪过也对得上
            cut = {**cut, "captions": auto_captions(workdir, cut)}
        colors = _colors(items)
        used: list[str] = []  # 这次用到的旧画面（render_cache）
        while True:
            with ThreadPoolExecutor(max(1, machine.profile().get("jobs") or 1)) as pool:
                futs = [pool.submit(_render_seg, tmp, i, s, src, info, frames[i], tails[i], i == last, keep, W, H, enc,
                                    look, lut, colors[i], used)
                        for i, (s, src, info, look, lut) in enumerate(items)]
                try:
                    done = [f.result() for f in futs]
                except BaseException:
                    for f in futs:
                        f.cancel()
                    raise
                picture = _concat(tmp, _pieces(tmp, segs, done, frames, tails, cut, layers, W, H, enc, used, pool))
            got = _video_frames(picture)
            if got is None or got >= sum(frames) - 3:
                break
            if not used:  # 不交出一条后半截没画面的片子
                raise CutError(f"The joined picture is only {got / FPS:.1f}s long, but the cut is {total:.1f}s.")
            render_cache.drop(used)  # 也许是哪份旧画面坏了：扔掉，全部重做一次
            used.clear()
        sound = any(info.get("kind") != "image" and info.get("audio") for _, _, info, _, _ in items)
        voice = _seg_sound(tmp, [f for f, _ in done], frames, keep > 0 and sound)
        mixed = _mix(tmp, voice, cut, music, total, sound, sounds, picture)
        if final:
            dst = _place_output(mixed, workdir / "output", cut.get("title"))
        else:
            dst = preview_file(workdir, cut["id"])
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.replace(mixed, dst)  # 整个换上去：网页不会读到写了一半的小样
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        render_cache.prune()
    return {"version": cut["id"], "file": dst.relative_to(workdir).as_posix(), "duration": _r2(total)}


# ---------- 剪辑插件用的两个组合 ----------

def propose(workdir, cut, by: str = "agent") -> dict:
    """检查 → 存成新版本 → 出小样（剪辑插件的 cut_propose：整份剪辑单）。
    检查不过抛 CutError（什么都不存）；小样出错也抛 CutError（版本已经存了，消息里写着版本号）。"""
    workdir = Path(workdir)
    if isinstance(cut, str):
        try:
            cut = json.loads(cut)
        except ValueError:
            pass
    based_on = cut.get("id") if isinstance(cut, dict) else None
    clean, errors, warns = check(cut, workdir)
    if errors:
        raise CutError("Nothing was saved. Fix these and try again:\n" + "\n".join(f"- {e}" for e in errors))
    return _keep(workdir, clean, warns, str(based_on) if based_on else None, by)


def edit(workdir, changes, note: str = "", version: str | None = None, by: str = "agent") -> dict:
    """按 id 改一版里的几处（剪辑插件的 cut_edit）：apply_changes 套到那一版（默认「我的」最新一版）上，
    检查，存成新的一整版，出小样。没提到的地方原样留着。改完和原来一样就不存。"""
    workdir = Path(workdir)
    base = load(workdir, version)
    if not _supported(base):
        raise CutError(f"{base['id']} was made by a newer 开拍 ({base.get('format')}): it can't be changed here.")
    new, errors = apply_changes(base, changes)
    if errors:
        raise CutError("Nothing was saved. Fix these changes and try again:\n" + "\n".join(f"- {e}" for e in errors))
    new["note"] = note
    clean, errors, warns = check(new, workdir)
    if errors:
        raise CutError("Nothing was saved. With these changes the cut has problems:\n"
                       + "\n".join(f"- {e}" for e in errors))
    if not diff(base, clean):  # often a value that isn't allowed and fell back to the old one: say which
        raise CutError(f"These changes leave {base['id']} as it is: nothing was saved."
                       + "".join(f"\n- {w}" for w in warns))
    return _keep(workdir, clean, warns, base["id"], by)


def _keep(workdir: Path, clean: dict, warns: list[str], based_on: str | None, by: str) -> dict:
    """存成新版本、出小样，返回给智能体看的结果（带上和上一版比改了什么）。"""
    saved = save(workdir, clean, by, based_on=based_on)
    try:
        r = render(workdir, saved["id"], "preview")
    except CutError as e:
        raise CutError(f"Saved as {saved['id']}, but its preview failed: {e}") from None
    t, marks = 0.0, []
    for s in saved["segs"]:
        marks.append(f"{s['id']}@{t:.2f}s")
        t += s["dur"]
    out = {"version": saved["id"], "parent": saved["parent"], "segs": len(saved["segs"]), "duration": r["duration"],
           "preview": r["file"], "starts": " ".join(marks)}
    if saved.get("parent"):
        try:
            out["changes"] = describe(diff(load(workdir, saved["parent"]), saved))
        except CutError:
            pass
    out["warnings"] = warns
    return out


# ---------- 按 id 改（cut_edit）和两版比较 ----------

CUT_FIELDS = ("title", "aspect", "look", "music", "keep_audio", "captions", "caption_style", "caption_size", "caption_pos")
_LISTS = {"seg": ("segs", "c"), "overlay": ("overlays", "o"), "sound": ("sounds", "a")}  # add 的种类 → 列表、新 id 前缀
MAX_CHANGES = 200


def _merge(obj: dict, key: str, value) -> None:
    """改一个字段：null 删掉它；两边都是对象就合并（只给要改的键，里面的 null 删掉那个键）；别的直接换。"""
    if value is None:
        obj.pop(key, None)
    elif isinstance(value, dict) and isinstance(obj.get(key), dict):
        inner = dict(obj[key])
        for k, v in value.items():
            _merge(inner, k, v)
        obj[key] = inner
    else:
        obj[key] = value


def apply_changes(cut: dict, changes) -> tuple[dict, list[str]]:
    """把 cut_edit 的改动按顺序套到一份剪辑单的副本上，返回 (改好的, errors)。只动提到的地方；值对不对由 check 管。
    改动：{"op": "set", "id": "c3" | "o1" | "a1" | "cut", 字段…}、{"op": "add", "seg" | "overlay" | "sound": {…},
    "after" | "before": id}、{"op": "delete", "id"}、{"op": "move", "id", "after" | "before": id}。"""
    c = json.loads(json.dumps(cut))  # a copy
    if isinstance(changes, str):
        try:
            changes = json.loads(changes)
        except ValueError as e:
            return c, [f"changes is not valid JSON: {e}"]
    if isinstance(changes, dict):
        changes = [changes]
    if not isinstance(changes, list) or not changes:
        return c, ["changes is empty: give a list of changes."]
    if len(changes) > MAX_CHANGES:
        return c, [f"{len(changes)} changes (at most {MAX_CHANGES}): propose the whole cut with cut_propose instead."]
    for key, _ in _LISTS.values():
        if not isinstance(c.get(key), list):
            c[key] = []
    # new overlays and sounds get numbers past every one this cut has (the desk compares versions by id)
    top = {p: max((int(m.group(1)) for x in c[k] if isinstance(x, dict)
                   if (m := re.fullmatch(rf"{p}(\d+)", str(x.get("id") or "")))), default=0)
           for k, p in _LISTS.values()}
    errors: list[str] = []

    def find(iid: str) -> tuple[str, int] | None:
        for key, _ in _LISTS.values():
            for i, x in enumerate(c[key]):
                if isinstance(x, dict) and str(x.get("id")) == iid:
                    return key, i
        return None

    def known() -> str:
        names = {"segs": "segments", "overlays": "overlays", "sounds": "sounds"}
        parts = []
        for key, _ in _LISTS.values():
            ids = [str(x.get("id")) for x in c[key] if isinstance(x, dict)]
            if ids:
                parts.append(f"{names[key]} " + " ".join(ids[:60]) + (" …" if len(ids) > 60 else ""))
        return "This cut has: " + ("; ".join(parts) or "nothing") + ' ("cut" is the whole video).'

    def place(ch: dict, key: str, at: str) -> int | None:
        for side, off in (("after", 1), ("before", 0)):
            if ch.get(side) is not None:
                a = str(ch[side])
                j = next((j for j, x in enumerate(c[key]) if isinstance(x, dict) and str(x.get("id")) == a), None)
                if j is None:
                    errors.append(f"{at}: {side} {a!r} is not in {key} of this cut.")
                    return None
                return j + off
        return len(c[key])

    for n, ch in enumerate(changes, 1):
        at = f"change {n}"
        if not isinstance(ch, dict):
            errors.append(f'{at} must be an object, like {{"op": "set", "id": "c3", "dur": 2}}.')
            continue
        op, iid = str(ch.get("op") or ""), str(ch.get("id") or "")
        if op == "set":
            fields = {k: v for k, v in ch.items() if k not in ("op", "id")}
            if not fields:
                errors.append(f"{at}: set {iid or '?'} to what? Add the fields that change.")
            elif iid == "cut":
                bad = [k for k in fields if k not in CUT_FIELDS]
                if bad:
                    errors.append(f"{at}: {', '.join(bad)} is not a field of the whole cut ({', '.join(CUT_FIELDS)}).")
                else:
                    for k, v in fields.items():
                        _merge(c, k, v)
            elif (hit := find(iid)) is None:
                errors.append(f"{at}: there is no {iid!r}. {known()}")
            else:
                for k, v in fields.items():
                    _merge(c[hit[0]][hit[1]], k, v)
        elif op == "add":
            kinds = [k for k in _LISTS if k in ch]
            if len(kinds) != 1 or not isinstance(ch[kinds[0]], dict):
                errors.append(f'{at}: add takes one of "seg", "overlay" or "sound", holding the new item.')
                continue
            key, prefix = _LISTS[kinds[0]]
            item = dict(ch[kinds[0]])
            new_id = str(item.get("id") or "")
            if new_id and find(new_id):
                errors.append(f'{at}: {new_id} is taken; leave "id" out and the new one gets its own.')
                continue
            if not new_id and kinds[0] != "seg":  # segments get theirs in check (never one an older version used)
                top[prefix] += 1
                item = {"id": f"{prefix}{top[prefix]}", **item}
            pos = place(ch, key, at)
            if pos is not None:
                c[key].insert(pos, item)
        elif op in ("delete", "move"):
            hit = find(iid)
            if hit is None:
                errors.append(f"{at}: there is no {iid!r}. {known()}")
                continue
            key, i = hit
            item = c[key].pop(i)
            if op == "move":
                pos = place(ch, key, at)
                c[key].insert(i if pos is None else pos, item)
        else:
            errors.append(f'{at}: "op" is {op!r}; it is "set", "add", "delete" or "move".')
    for key in ("overlays", "sounds"):
        if not c[key]:
            c.pop(key)
    return c, errors


def _kept_in_order(a: list[str], b: list[str]) -> set[str]:
    """Ids in both that kept their order: the longest run of them in the same order (the others moved)."""
    common = [i for i in b if i in set(a)]
    pos = {i: k for k, i in enumerate(x for x in a if x in set(common))}
    seq = [pos[i] for i in common]
    best: list[list[int]] = []  # best[k]: the longest increasing run ending at k (indexes into seq)
    for k, v in enumerate(seq):
        prev = max((best[j] for j in range(k) if seq[j] < v), key=len, default=[])
        best.append([*prev, k])
    longest = max(best, key=len, default=[])
    return {common[k] for k in longest}


def diff(old: dict, new: dict) -> dict:
    """两版之间改了什么（按 id）：{"segs" / "overlays" / "sounds": {"added": [id], "removed": [id],
    "changed": {id: [字段]}, "moved": [id]}, "cut": {整条的字段: [改了的子字段]}}；没改的部分不写。"""
    out: dict = {}
    for key, _ in _LISTS.values():
        a = {str(x.get("id")): x for x in old.get(key) or [] if isinstance(x, dict)}
        b = {str(x.get("id")): x for x in new.get(key) or [] if isinstance(x, dict)}
        part: dict = {}
        if added := [i for i in b if i not in a]:
            part["added"] = added
        if removed := [i for i in a if i not in b]:
            part["removed"] = removed
        changed = {i: [k for k in sorted({*a[i], *b[i]}) if k != "id" and a[i].get(k) != b[i].get(k)] for i in b if i in a}
        if changed := {i: ks for i, ks in changed.items() if ks}:
            part["changed"] = changed
        if key == "segs":
            kept = _kept_in_order(list(a), list(b))
            if moved := [i for i in b if i in a and i not in kept]:
                part["moved"] = moved
        if part:
            out[key] = part
    top = {}
    for k in CUT_FIELDS:
        x, y = old.get(k), new.get(k)
        if x != y:
            top[k] = [s for s in sorted({*x, *y}) if x.get(s) != y.get(s)] if isinstance(x, dict) and isinstance(y, dict) else []
    if top:
        out["cut"] = top
    return out


def describe(d: dict) -> str:
    """diff() in one line, for the agent: 'changed c3 (dur, text); added c9; removed o2; moved c2; music (volume)'."""
    def ids(xs: list[str]) -> str:
        return ", ".join(xs[:12]) + (f" … +{len(xs) - 12}" if len(xs) > 12 else "")

    parts = []
    for key, _ in _LISTS.values():
        p = d.get(key) or {}
        if p.get("changed"):
            items = list(p["changed"].items())
            parts.append("changed " + ", ".join(f"{i} ({', '.join(ks)})" for i, ks in items[:12])
                         + (f" … +{len(items) - 12}" if len(items) > 12 else ""))
        for what in ("added", "removed", "moved"):
            if p.get(what):
                parts.append(f"{what} {ids(p[what])}")
    for k, sub in (d.get("cut") or {}).items():
        parts.append(k + (f" ({', '.join(sub)})" if sub else ""))
    return "; ".join(parts) or "nothing"


def export(workdir, version: str | None = None) -> dict:
    """出成片（剪辑插件的 cut_export）。整台电脑同时出几条看机器（machine.max_exports，小机器一条）：几个智能体
    （前台、后台任务、工作流运行）同时导出会把内存吃光，多的在这里排队等（~/lev/render.lock、render-1.lock …）。
    导出的片子登记成这个项目的一条成片（lev/works.py），返回里多一项 "work"。"""
    from . import locks, works
    from .projects import LEV_HOME

    LEV_HOME.mkdir(parents=True, exist_ok=True)
    seats = [LEV_HOME / ("render.lock" if i == 0 else f"render-{i}.lock") for i in range(machine.max_exports())]
    with locks.seat(seats):
        out = render(workdir, version, "final")
    try:
        cut = load(Path(workdir), out["version"])
        out["work"] = works.record(Path(workdir), out["file"], out["version"], cut.get("title"), cut.get("aspect"))
    except Exception as e:  # noqa: BLE001 — the video is made; a failed record must not lose it
        out["work"] = None
        out["work_error"] = f"{type(e).__name__}: {e}"
    return out
