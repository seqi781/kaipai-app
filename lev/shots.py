"""分镜表（场记）：一条视频的每个镜头——要拍（生成）什么、谁出场、谁在做、生成了几条、选了哪条、为什么返工。

几个智能体按镜头分工，人随时看得到进度。存在 <项目>/.lev/shots.json：
    {"format": "lev.shots@1", "shots": [镜头, …]}        顺序就是片子里的顺序
    镜头 = {"id": "s3", "what": "画面里发生什么（一两句）", "dur": 目标秒数 | null, "camera": "景别、运镜",
            "line": "这一镜的旁白 / 台词 / 字幕", "cast": [设定集里的条目名（lev/bible.py）],
            "status": STATUSES 之一, "owner": 谁在做（"agent" | "task:<编号>"），没人做 = null,
            "takes": [{"n": 1, "file": "media/…", "kind": "image" | "video" | "audio" | "other", "tool": "ai_video",
                       "prompt": 提示词的前 MAX_PROMPT 字, "cost": "¥0.25" | null, "at", "by"}],
            "chosen": 选中的 take 编号 | null,
            "log": [{"at", "by", "status"?, "note"?}]       状态变化和返工原因（最近 MAX_LOG 条）,
            "created", "updated"}
- 智能体用制片档案插件（lev/plugins/production/）的 shots_list / shots_plan / shot_update 写和改；
  人用 `lev shots`、会话里的 /shots 看。
- 生成插件（usehooo 生图、生视频、配音，Codex 生图）给了 shot 参数时：这个镜头的出场条目自动交给设定集，
  生成的文件自动记成这个镜头的一条 take（add_take），镜头从 todo / redo 变成 doing。
- 「在剪辑里」：最新的剪辑版本（.lev/timelines/ 里编号最大的）用了哪些文件，看的时候现算，不存。
- 改的时候拿整台机器的文件锁（几个智能体同时记 take）。
- 向前兼容：更高版本写的 shots.json 只读不写（列得出来，改的时候报错；生成照样做，只是不记 take）。
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path

from . import locks

FORMAT = "lev.shots@1"
VERSION = 1
FILE = ".lev/shots.json"
STATUSES = ("todo", "doing", "done", "redo", "dropped")
MAX_SHOTS, MAX_TAKES, MAX_LOG, MAX_CAST = 200, 60, 40, 8
MAX_WHAT, MAX_FIELD, MAX_PROMPT, MAX_NOTE = 600, 400, 400, 400
KIND_OF = {**{e: "image" for e in (".png", ".jpg", ".jpeg", ".webp", ".gif")},
           **{e: "video" for e in (".mp4", ".mov", ".webm", ".m4v", ".mkv")},
           **{e: "audio" for e in (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg")}}


class ShotsError(ValueError):
    pass


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _version(data: dict) -> int:
    m = re.fullmatch(r"lev\.shots@(\d+)", str(data.get("format") or FORMAT))
    return int(m.group(1)) if m else 999


def _load(work: Path) -> dict:
    try:
        data = json.loads((Path(work) / FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    if not isinstance(data.get("shots"), list):
        data["shots"] = []
    data["shots"] = [s for s in data["shots"] if isinstance(s, dict) and s.get("id")]
    for s in data["shots"]:
        if not isinstance(s.get("takes"), list):
            s["takes"] = []
        if not isinstance(s.get("log"), list):
            s["log"] = []
    return data


def _save(work: Path, data: dict) -> None:
    path = Path(work) / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({**data, "format": FORMAT}, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


class _Locked:
    """改 shots.json 时整台机器只一个；拿着锁读、改、写，出来的是改好的数据。"""

    def __init__(self, work: Path):
        self.work = Path(work)
        self.path = self.work / ".lev" / "shots.lock"

    def __enter__(self) -> dict:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(self.path, "a+")
        locks.lock(self.f)
        data = _load(self.work)
        if _version(data) > VERSION:
            self.f.close()
            raise ShotsError(f"{FILE} was written by a newer 开拍; update 开拍 to change it.")
        return data

    def __exit__(self, *exc):
        self.f.close()


def _who() -> str:
    task = os.environ.get("LEV_TASK_ID")
    return f"task:{task}" if task else "agent"


def _norm_id(sid) -> str:
    sid = str(sid or "").strip().lower()
    return f"s{sid}" if sid.isdigit() else sid


def _find(shots: list[dict], sid) -> dict | None:
    sid = _norm_id(sid)
    return next((s for s in shots if str(s["id"]).lower() == sid), None) if sid else None


def _need(shots: list[dict], sid) -> dict:
    s = _find(shots, sid)
    if not s:
        known = ", ".join(x["id"] for x in shots[:40]) or "none yet: write them with shots_plan"
        raise ShotsError(f"No shot {sid!r} on the shot list (shots: {known}).")
    return s


def _text(value, most: int, field: str) -> str:
    text = re.sub(r"[ \t]+", " ", str(value or "")).strip()
    if len(text) > most:
        raise ShotsError(f"{field} is {len(text)} characters; keep it under {most}.")
    return text


def _next_id(shots: list[dict]) -> str:
    n = max((int(m.group(1)) for s in shots if (m := re.fullmatch(r"s(\d+)", str(s["id"])))), default=0)
    return f"s{n + 1}"


def _apply(s: dict, item: dict, i: int) -> None:
    """The plan's fields of one item onto a shot (only the ones given)."""
    for key, most in (("what", MAX_WHAT), ("camera", MAX_FIELD), ("line", MAX_FIELD)):
        if key in item:
            s[key] = _text(item[key], most, f"shot {i}: {key}")
    if "dur" in item:
        dur = item["dur"]
        if dur in (None, ""):
            s["dur"] = None
        else:
            try:
                dur = round(float(dur), 2)
            except (TypeError, ValueError):
                raise ShotsError(f"shot {i}: dur is seconds, a number.") from None
            if not 0.1 <= dur <= 600:
                raise ShotsError(f"shot {i}: dur must be 0.1 to 600 seconds.")
            s["dur"] = dur
    if "cast" in item:
        cast = item["cast"] or []
        cast = [cast] if isinstance(cast, str) else cast
        if not isinstance(cast, list) or len(cast) > MAX_CAST:
            raise ShotsError(f"shot {i}: cast is a list of at most {MAX_CAST} bible entry names.")
        s["cast"] = list(dict.fromkeys(_text(c, 40, f"shot {i}: cast") for c in cast if str(c or "").strip()))


def _log(s: dict, **entry) -> None:
    s["log"] = (s.get("log") or [])[-(MAX_LOG - 1):] + [{"at": _now(), "by": _who(), **entry}]


def _rel(work: Path, file: str) -> str:
    p = Path(str(file)).expanduser()
    if p.is_absolute():
        try:
            return p.resolve().relative_to(Path(work).resolve()).as_posix()
        except (ValueError, OSError):
            return str(p)
    return p.as_posix()


def _take(work: Path, s: dict, file: str, tool: str = "", prompt: str = "", cost: str | None = None) -> dict:
    rel = _rel(work, file)
    t = {"n": max((int(t.get("n") or 0) for t in s["takes"]), default=0) + 1, "file": rel,
         "kind": KIND_OF.get(Path(rel).suffix.lower(), "other"), "tool": str(tool or "")[:40],
         "prompt": re.sub(r"\s+", " ", str(prompt or "")).strip()[:MAX_PROMPT], "cost": cost, "at": _now(),
         "by": _who()}
    s["takes"].append(t)
    if len(s["takes"]) > MAX_TAKES:  # the oldest go, never the chosen one
        keep = s["takes"][-MAX_TAKES:]
        chosen = [x for x in s["takes"][:-MAX_TAKES] if x.get("n") == s.get("chosen")]
        s["takes"] = chosen + keep
    return t


# ---------- 看 ----------

def _in_cut(work: Path) -> tuple[str | None, set[str]]:
    """The newest cut version and the files it uses (clips, music, overlays, sounds)."""
    d = Path(work) / ".lev" / "timelines"
    nums = sorted((int(m.group(1)) for p in d.glob("v*.json") if (m := re.fullmatch(r"v(\d+)\.json", p.name))),
                  reverse=True) if d.is_dir() else []
    for n in nums:
        try:
            c = json.loads((d / f"v{n}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(c, dict):
            continue
        srcs = {x.get("src") for x in c.get("segs") or [] if isinstance(x, dict)}
        srcs.add((c.get("music") or {}).get("src") if isinstance(c.get("music"), dict) else None)
        for key in ("overlays", "sounds"):
            srcs |= {x.get("src") for x in c.get(key) or [] if isinstance(x, dict)}
        return f"v{n}", {str(x) for x in srcs if isinstance(x, str)}
    return None, set()


def board(work: Path) -> dict:
    """The shot list as it stands: {"shots": [shot + "in_cut": [take numbers the newest cut uses]], "cut": "v7" | None,
    "counts": {status: n}, "takes": n, "cost": "¥3.10" | None, "newer": bool}."""
    data = _load(work)
    version, used = _in_cut(work)
    shots, counts, takes, cost = [], {}, 0, 0.0
    for s in data["shots"]:
        s = dict(s)
        s["in_cut"] = [t.get("n") for t in s["takes"] if t.get("file") in used]
        counts[s.get("status") or "todo"] = counts.get(s.get("status") or "todo", 0) + 1
        takes += len(s["takes"])
        for t in s["takes"]:
            m = re.fullmatch(r"¥\s*([\d.]+)", str(t.get("cost") or ""))
            cost += float(m.group(1)) if m else 0
        shots.append(s)
    return {"shots": shots, "cut": version, "counts": counts, "takes": takes,
            "cost": f"¥{cost:.2f}" if cost else None, "newer": _version(data) > VERSION}


def get(work: Path, sid) -> dict:
    """One shot (raises ShotsError when there is no such shot)."""
    return dict(_need(_load(work)["shots"], sid))


def describe(s: dict, takes: int = 6, pos: int | None = None) -> str:
    """One shot in a few lines (the agent's shots_list, `lev shots`); pos: its place in the video (1 = first), shown
    because the ids stay as they were given (a shot put in later between s1 and s2 is still s5)."""
    head = (f"{pos}. " if pos else "") + f"{s['id']} [{s.get('status') or 'todo'}"
    if s.get("owner") and s.get("status") == "doing":
        head += f": {s['owner']}"
    head += "]"
    bits = []
    if s.get("dur"):
        bits.append(f"{s['dur']:g} s")
    if s.get("cast"):
        bits.append("cast: " + ", ".join(s["cast"]))
    if s["takes"]:
        bits.append(f"{len(s['takes'])} take{'s' if len(s['takes']) > 1 else ''}"
                    + (f", chosen #{s['chosen']}" if s.get("chosen") else ""))
    if s.get("in_cut"):
        bits.append("in the cut: " + ", ".join(f"#{n}" for n in s["in_cut"]))
    lines = [head + (" · " + " · ".join(bits) if bits else "")]
    if s.get("what"):
        lines.append(f"  what: {s['what']}")
    if s.get("camera"):
        lines.append(f"  camera: {s['camera']}")
    if s.get("line"):
        lines.append(f"  line: {s['line']}")
    for t in s["takes"][-takes:] if takes else []:
        mark = (" ✓ chosen" if t.get("n") == s.get("chosen") else "") + (" ✂ in the cut" if t.get("n") in (s.get("in_cut") or []) else "")
        extra = " ".join(x for x in (t.get("tool"), t.get("cost")) if x)
        lines.append(f"  #{t.get('n')} {t.get('file')}" + (f" ({extra})" if extra else "") + mark)
    if len(s["takes"]) > takes > 0:
        lines.append(f"  … {len(s['takes']) - takes} older take(s)")
    last = next((x for x in reversed(s.get("log") or []) if x.get("note")), None)
    if last:
        lines.append(f"  last note ({last.get('by')}, {str(last.get('at') or '')[5:16].replace('T', ' ')}): {last['note']}")
    return "\n".join(lines)


def summary(b: dict) -> str:
    order = [x for x in STATUSES if b["counts"].get(x)]
    text = f"{len(b['shots'])} shot{'s' if len(b['shots']) != 1 else ''}: " + ", ".join(f"{b['counts'][x]} {x}" for x in order)
    text += f"; {b['takes']} take{'s' if b['takes'] != 1 else ''}" + (f", {b['cost']} on generating" if b.get("cost") else "")
    if b.get("cut"):
        text += f"; newest cut {b['cut']}"
    return text


# ---------- 改 ----------

def plan(work: Path, items: list[dict], replace: bool = False) -> dict:
    """Write the shot list. Each item {"id"?, "what", "dur", "camera", "line", "cast", "after"?}: with an id, the fields
    given change on that shot; without one, a new shot (needs "what"), at the end or after the shot "after" names.
    replace: the list is the whole plan in this order; shots left out are dropped (kept, with their takes).
    -> {"shots": [the shots written], "warnings": [cast names that aren't in the bible]}"""
    if not isinstance(items, list) or not items:
        raise ShotsError("Give a list of shots.")
    work = Path(work)
    with _Locked(work) as data:
        shots = data["shots"]
        order: list[dict] = []
        for i, item in enumerate(items, 1):
            if not isinstance(item, dict):
                raise ShotsError(f"Shot {i} must be an object like {{\"what\": …, \"dur\": 3}}.")
            if item.get("id"):
                s = _need(shots, item["id"])
            else:
                if len(shots) >= MAX_SHOTS:
                    raise ShotsError(f"The shot list already has {MAX_SHOTS} shots.")
                if not str(item.get("what") or "").strip():
                    raise ShotsError(f"Shot {i}: say what it shows (what).")
                s = {"id": _next_id(shots), "what": "", "dur": None, "camera": "", "line": "", "cast": [],
                     "status": "todo", "owner": None, "takes": [], "chosen": None, "log": [], "created": _now()}
                after = _find(shots, item.get("after")) if item.get("after") and not replace else None
                if item.get("after") and not replace and not after:
                    raise ShotsError(f"Shot {i}: no shot {item['after']!r} to put it after.")
                shots.insert(shots.index(after) + 1 if after else len(shots), s)
            if s in order:
                raise ShotsError(f"{s['id']} is in the list twice.")
            _apply(s, item, i)
            if s.get("status") == "dropped" and item.get("id") and replace:
                s["status"] = "todo"  # named again in a new plan: back in
                _log(s, status="todo")
            s["updated"] = _now()
            order.append(s)
        if replace:
            rest = [s for s in shots if s not in order]
            for s in rest:
                if s.get("status") != "dropped":
                    s["status"], s["owner"] = "dropped", None
                    _log(s, status="dropped", note="left out of the new plan")
            data["shots"] = order + rest
        _save(work, data)
        written = [dict(s) for s in order]
    return {"shots": written, "warnings": _cast_warnings(work, written)}


def _cast_warnings(work: Path, shots: list[dict]) -> list[str]:
    from . import bible
    names = set()
    for e in bible.entries(work):
        names |= {bible._key(e["name"]), *(bible._key(a) for a in e.get("aliases") or [])}  # noqa: SLF001
    missing = sorted({c for s in shots for c in s.get("cast") or [] if bible._key(c) not in names})  # noqa: SLF001
    return [f"Not in the bible yet: {', '.join(missing)} (add them with bible_set, so their look is kept)"] if missing else []


def update(work: Path, sid, status: str | None = None, chosen=None, note: str | None = None,
           takes: list[str] | None = None, force: bool = False) -> dict:
    """Progress on one shot: status (doing takes it for you; redo needs a note saying why), chosen (a take number or
    its file; the shot is then done), note (kept in its log), takes (files made another way, recorded as takes)."""
    work = Path(work)
    who = _who()
    with _Locked(work) as data:
        s = _need(data["shots"], sid)
        for f in [takes] if isinstance(takes, str) else takes or []:
            if not (Path(work) / _rel(work, f)).exists() and not Path(str(f)).expanduser().exists():
                raise ShotsError(f"No such file: {f}")
            _take(work, s, f, "added")
        if chosen not in (None, ""):
            key = str(chosen).strip().lstrip("#")
            t = next((t for t in s["takes"] if str(t.get("n")) == key or t.get("file") == _rel(work, key)), None)
            if not t:
                raise ShotsError(f"{s['id']} has no take {chosen!r} (takes: "
                                 + (", ".join(f"#{t.get('n')} {t.get('file')}" for t in s["takes"][-8:]) or "none") + ")")
            s["chosen"] = t["n"]
            if status is None and s.get("status") in ("todo", "doing", "redo"):
                status = "done"
        entry: dict = {}
        if status is not None:
            if status not in STATUSES:
                raise ShotsError(f"status must be one of {', '.join(STATUSES)}.")
            if status == "doing" and s.get("status") == "doing" and s.get("owner") not in (None, who) and not force:
                raise ShotsError(f"{s['id']} is being made by {s['owner']}; take another shot "
                                 "(force=true only if that one has ended without finishing it).")
            if status == "redo" and not str(note or "").strip():
                raise ShotsError("Say why the shot needs another take (note).")
            s["status"] = status
            s["owner"] = who if status == "doing" else s.get("owner") if status == "done" else None
            entry["status"] = status
        if str(note or "").strip():
            entry["note"] = _text(note, MAX_NOTE, "note")
        if entry:
            _log(s, **entry)
        s["updated"] = _now()
        _save(work, data)
        return dict(s)


def add_take(work: Path, sid, file: str, tool: str = "", prompt: str = "", cost: str | None = None) -> dict:
    """A generated file becomes a take of the shot (called by the image, video and voice plugins); a shot not started
    yet (todo, redo) is now being made by whoever made it. -> {"shot": "s3", "take": 2}"""
    work = Path(work)
    with _Locked(work) as data:
        s = _need(data["shots"], sid)
        t = _take(work, s, file, tool, prompt, cost)
        if s.get("status") in ("todo", "redo"):
            s["status"], s["owner"] = "doing", _who()
            _log(s, status="doing")
        s["updated"] = _now()
        _save(work, data)
        return {"shot": s["id"], "take": t["n"]}
