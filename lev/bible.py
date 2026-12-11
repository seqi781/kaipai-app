"""设定集：一个项目里每个镜头都要保持一样的东西——人物、产品、地点、道具、画风、声音。

几个智能体（前台、后台、一起做的）和生成插件共用一份，存在 <项目>/.lev/bible.json：
    {"format": "lev.bible@1", "entries": [条目, …]}
    条目 = {"id": "b1", "name": "小林", "kind": KINDS 之一,
            "aliases": ["Lin"]        提示词里写这些名字也算提到它（两个字以上；英文按整词、不分大小写）,
            "desc": "长什么样：年龄、身材、脸、发型、衣服 / 包装、颜色、材质（接进生成的提示词）",
            "keep": ["二十多岁的成年人，不是小孩"]   每个镜头都不能变的地方（也接进提示词）,
            "refs": ["media/bible/小林.png"]       定妆照：项目里的图片，第一张是主图，最多 MAX_REFS 张,
            "notes": "给智能体看的（性格、说话的样子、用哪个配音），不进提示词",
            "created", "updated", "by": "agent" | "task:<编号>" | "user"}
- 智能体用制片档案插件（lev/plugins/production/）的 bible_list / bible_set / bible_remove 建和改；
  人用 `lev bible`、会话里的 /bible 看和改。
- 生成插件（usehooo 生图生视频、Codex 生图）每次生成前调 for_prompt()：提示词里提到的条目，加上所有画风条目，
  把样子和不能变的地方接在提示词后面，把定妆照加进参考图（画风条目的图只在点名时才加，免得把画面内容也带过去；
  声音条目不进画面）。智能体可以用 bible 参数再点几个，bible=[] 这一次不用。
- 项目外的图（和 .lev/ 里的缓存帧）做定妆照时复制进 media/bible/，缓存清掉了也不丢。
- 几个智能体可能同时改：改的时候拿整台机器的文件锁。
- 向前兼容：更高版本写的 bible.json 只读不写（列得出来、生成照样用，改的时候报错）。
"""

import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

from . import locks

FORMAT = "lev.bible@1"
VERSION = 1
FILE = ".lev/bible.json"
KINDS = ("character", "product", "place", "prop", "style", "voice", "other")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}  # what every image and video plugin takes as a reference
MAX_ENTRIES, MAX_REFS, MAX_KEEP, MAX_ALIASES = 40, 4, 8, 6
MAX_NAME, MAX_DESC, MAX_RULE, MAX_NOTES = 40, 500, 160, 1500
MAX_ADDED = 1800  # characters the bible adds to one prompt at most (several entries named in one shot)


class BibleError(ValueError):
    pass


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _version(data: dict) -> int:
    m = re.fullmatch(r"lev\.bible@(\d+)", str(data.get("format") or FORMAT))
    return int(m.group(1)) if m else 999


def _load(work: Path) -> dict:
    try:
        data = json.loads((Path(work) / FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    if not isinstance(data.get("entries"), list):
        data["entries"] = []
    data["entries"] = [e for e in data["entries"]
                       if isinstance(e, dict) and e.get("id") and isinstance(e.get("name"), str)]
    return data


def _save(work: Path, data: dict) -> None:
    path = Path(work) / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({**data, "format": FORMAT}, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


class _Locked:
    """改 bible.json 时整台机器只一个（一个项目里可能有好几个智能体）。"""

    def __init__(self, work: Path):
        self.path = Path(work) / ".lev" / "bible.lock"

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(self.path, "a+")
        locks.lock(self.f)

    def __exit__(self, *exc):
        self.f.close()


def _key(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip().casefold()


def _find(entries: list[dict], key: str) -> dict | None:
    """By id (b3), name or alias, any case."""
    k = _key(key)
    if not k:
        return None
    for e in entries:
        if str(e["id"]) == str(key).strip() or _key(e["name"]) == k:
            return e
    for e in entries:
        if any(_key(a) == k for a in e.get("aliases") or []):
            return e
    return None


def _who() -> str:
    task = os.environ.get("LEV_TASK_ID")
    return f"task:{task}" if task else "agent"


def _text(value, most: int, field: str) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if len(text) > most:
        raise BibleError(f"{field} is {len(text)} characters; keep it under {most} (the look that matters, not a story).")
    return text


def _list(values, most: int, longest: int, field: str) -> list[str]:
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, (list, tuple)):
        raise BibleError(f"{field} must be a list of short texts.")
    out = []
    for v in values:
        v = _text(v, longest, field)
        if v and _key(v) not in {_key(x) for x in out}:
            out.append(v)
    if len(out) > most:
        raise BibleError(f"{field}: at most {most}.")
    return out


def _ref(work: Path, ref: str, name: str) -> str:
    """A reference picture -> its path in the project. Pictures from outside it (or from .lev/, the cache) are copied
    into media/bible/ first, so they stay when the cache is cleaned or the original moves."""
    ref = str(ref or "").strip()
    if not ref:
        raise BibleError("A reference picture path is empty.")
    if ref.startswith(("http://", "https://", "data:")):
        raise BibleError(f"{ref[:60]}: download it into media/ first; a reference has to be a picture in the project.")
    p = Path(ref).expanduser()
    if not p.is_absolute():
        p = Path(work) / p
    if not p.is_file():
        raise BibleError(f"Reference picture not found: {ref}")
    if p.suffix.lower() not in IMAGE_EXT:
        raise BibleError(f"Not a picture: {ref} (for a video, save a still frame first)")
    root = Path(work).resolve()
    try:
        rel = p.resolve().relative_to(root).as_posix()
        if not rel.startswith(".lev/"):
            return rel
    except ValueError:
        pass
    folder = Path(work) / "media" / "bible"
    folder.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^\w\-]+", "-", name, flags=re.UNICODE).strip("-")[:40] or "ref"
    dest, i = folder / f"{stem}{p.suffix.lower()}", 2
    while dest.exists():
        dest, i = folder / f"{stem}-{i}{p.suffix.lower()}", i + 1
    shutil.copy2(p, dest)
    return dest.relative_to(work).as_posix()


def _next_id(data: dict) -> str:
    n = max((int(m.group(1)) for e in data["entries"] if (m := re.fullmatch(r"b(\d+)", str(e["id"])))), default=0)
    return f"b{n + 1}"


# ---------- 看 ----------

def entries(work: Path) -> list[dict]:
    """All entries, in the order they were added; each with "missing": its pictures no longer in the project."""
    out = []
    for e in _load(work)["entries"]:
        e = dict(e)
        e["missing"] = [r for r in e.get("refs") or [] if not (Path(work) / r).is_file()]
        out.append(e)
    return out


def newer(work: Path) -> bool:
    """bible.json was written by a newer 开拍 (it can be read and used, not changed)."""
    return _version(_load(work)) > VERSION


def describe(e: dict) -> str:
    """One entry in a few lines (for the agent's bible_list and `lev bible`)."""
    head = f"{e['name']} [{e['id']} · {e.get('kind') or 'other'}]"
    if e.get("aliases"):
        head += f" also: {', '.join(e['aliases'])}"
    lines = [head]
    if e.get("desc"):
        lines.append(f"  look: {e['desc']}")
    if e.get("keep"):
        lines.append(f"  never changes: {'; '.join(e['keep'])}")
    refs = e.get("refs") or []
    if refs:
        missing = set(e.get("missing") or [])
        lines.append("  pictures: " + ", ".join(r + (" (MISSING)" if r in missing else "") for r in refs))
    elif e.get("kind") not in ("voice", "style"):
        lines.append("  pictures: none yet")
    if e.get("notes"):
        lines.append(f"  notes: {e['notes']}")
    return "\n".join(lines)


# ---------- 改 ----------

def set_entry(work: Path, name: str, *, kind: str | None = None, desc: str | None = None,
              keep: list[str] | None = None, refs: list[str] | None = None, aliases: list[str] | None = None,
              notes: str | None = None, rename: str | None = None, by: str | None = None) -> tuple[dict, bool]:
    """Add the entry NAME (kind is needed then), or change the fields given (None = leave it as it is; a list given
    replaces the old one). Returns (the entry, True if it is new)."""
    work = Path(work)
    with _Locked(work):
        data = _load(work)
        if _version(data) > VERSION:
            raise BibleError(f"{FILE} was written by a newer 开拍; update 开拍 to change it.")
        es = data["entries"]
        e = _find(es, name)
        new = e is None
        if new:
            if len(es) >= MAX_ENTRIES:
                raise BibleError(f"The bible already has {MAX_ENTRIES} entries; remove some first.")
            if kind is None:
                raise BibleError(f"No entry {name!r} yet: give its kind ({', '.join(KINDS)}) to add it.")
            e = {"id": _next_id(data), "name": "", "kind": "other", "aliases": [], "desc": "", "keep": [],
                 "refs": [], "notes": "", "created": _now()}
            rename = name if rename is None else rename
        others = [x for x in es if x is not e]
        if rename is not None:
            nm = _text(rename, MAX_NAME, "name")
            if not nm:
                raise BibleError("The name is empty.")
            if _find(others, nm):
                raise BibleError(f"Another entry is already called {nm!r}.")
            e["name"] = nm
        if kind is not None:
            if kind not in KINDS:
                raise BibleError(f"kind must be one of {', '.join(KINDS)}.")
            e["kind"] = kind
        if desc is not None:
            e["desc"] = _text(desc, MAX_DESC, "desc")
        if keep is not None:
            e["keep"] = _list(keep, MAX_KEEP, MAX_RULE, "keep")
        if aliases is not None:
            al = _list(aliases, MAX_ALIASES, MAX_NAME, "aliases")
            for a in al:
                if _find(others, a):
                    raise BibleError(f"{a!r} is already the name of another entry.")
            e["aliases"] = [a for a in al if _key(a) != _key(e["name"])]
        if refs is not None:
            refs = [refs] if isinstance(refs, str) else refs
            if not isinstance(refs, (list, tuple)) or len(refs) > MAX_REFS:
                raise BibleError(f"refs: a list of at most {MAX_REFS} pictures (the first is the main one).")
            e["refs"] = list(dict.fromkeys(_ref(work, r, e["name"]) for r in refs if str(r or "").strip()))
        if notes is not None:
            e["notes"] = _text(notes, MAX_NOTES, "notes")
        e["updated"], e["by"] = _now(), by or _who()
        if new:
            es.append(e)
        _save(work, data)
        return dict(e), new


def remove(work: Path, name: str) -> dict:
    """Take an entry out (its pictures stay in media/). Returns it."""
    work = Path(work)
    with _Locked(work):
        data = _load(work)
        if _version(data) > VERSION:
            raise BibleError(f"{FILE} was written by a newer 开拍; update 开拍 to change it.")
        e = _find(data["entries"], name)
        if not e:
            raise BibleError(f"No entry {name!r} in the bible.")
        data["entries"] = [x for x in data["entries"] if x is not e]
        _save(work, data)
        return e


# ---------- 生成时用 ----------

def _mentioned(e: dict, prompt: str) -> bool:
    for n in [e["name"], *(e.get("aliases") or [])]:
        n = str(n).strip()
        if len(n) < 2:
            continue
        if n.isascii():  # Latin names: whole words ("Lin" is not in "line")
            if re.search(r"(?<![A-Za-z0-9])" + re.escape(n) + r"(?![A-Za-z0-9])", prompt, re.I):
                return True
        elif n.casefold() in prompt.casefold():
            return True
    return False


def _same(work: Path, a: str) -> str:
    """A picture's identity for not sending it twice (links as they are, files by their real path)."""
    if a.startswith(("http://", "https://", "data:")):
        return a[:200]
    p = Path(a).expanduser()
    try:
        return str((p if p.is_absolute() else Path(work) / p).resolve())
    except OSError:
        return a


def for_prompt(work: Path, prompt: str, names: list[str] | None = None, room: int = 0,
               have: list[str] | None = None, soft: list[str] | None = None) -> dict:
    """What the bible adds to one generation (called by the image and video plugins).
    names: entries the agent named (None or a list) on top of the automatic ones (named in the prompt, and every style
    entry); [] = don't use the bible this time. room: how many reference pictures may still be added (0: words only).
    have: the pictures already in the request (not added twice; the new ones are numbered after them).
    soft: more names, skipped when the bible has no such entry (a shot's cast on the shot list, lev/shots.py).
    -> {"prompt": the prompt with the entries' look added, "refs": [project paths to add], "used": [entry names]}"""
    prompt = str(prompt or "")
    room = max(0, int(room or 0))
    if names is not None and not isinstance(names, (list, tuple)):
        names = [names]
    if names is not None and len(names) == 0:
        return {"prompt": prompt, "refs": [], "used": []}
    everything = _load(work)["entries"]
    es = [e for e in everything if e.get("kind") != "voice"]  # a voice isn't in the picture
    if not es and not names:
        return {"prompt": prompt, "refs": [], "used": []}
    picked, chosen = [], set()
    for n in names or []:
        e = _find(everything, str(n))
        if not e:
            known = ", ".join(x["name"] for x in everything) or "nothing yet"
            raise BibleError(f"No entry {n!r} in the bible (it has: {known}). bible_list shows it all.")
        if e.get("kind") != "voice" and e["id"] not in chosen:
            picked.append(e)
            chosen.add(e["id"])
    for n in soft or []:
        e = _find(es, str(n))
        if e and e["id"] not in chosen:
            picked.append(e)
            chosen.add(e["id"])
    for e in es:
        if e["id"] not in chosen and (e.get("kind") == "style" or _mentioned(e, prompt)):
            picked.append(e)
    if not picked:
        return {"prompt": prompt, "refs": [], "used": []}
    subjects = [e for e in picked if e.get("kind") != "style"]
    styles = [e for e in picked if e.get("kind") == "style"]
    with_pictures = subjects + [e for e in styles if e["id"] in chosen]  # a style's pictures only when named

    have = list(have or [])
    number = {_same(work, h): i for i, h in enumerate(have, 1)}  # picture -> its place in the request (1 = first)
    added: list[str] = []
    numbers: dict[str, list[int]] = {}
    queues = [(e, [r for r in e.get("refs") or [] if (Path(work) / r).is_file()]) for e in with_pictures]
    for depth in range(max((len(q) for _, q in queues), default=0)):  # every main picture first, then the 2nd ones …
        for e, q in queues:
            if depth >= len(q):
                continue
            key = _same(work, q[depth])
            if key not in number and len(added) < room:
                added.append(q[depth])
                number[key] = len(have) + len(added)
            if key in number and number[key] not in numbers.setdefault(e["id"], []):
                numbers[e["id"]].append(number[key])  # also the agent's own picture of it: say which one it is

    lines = []
    for e in subjects + styles:
        label = e["name"] if e.get("kind") != "style" else f"Style ({e['name']})"
        if pics := numbers.get(e["id"]):
            label += f" (reference image{'s' if len(pics) > 1 else ''} {', '.join(map(str, pics))})"
        desc = (e.get("desc") or "").strip()
        line = f"- {label}" + (f": {desc}" if desc else "")
        if e.get("keep"):
            line += ("" if not desc or desc[-1] in ".。!！?？;；…" else ".") + f" Never changes: {'; '.join(e['keep'])}."
        lines.append(line[:900])
    text = "Keep these exactly the same as everywhere else in this video:\n"
    for line in lines:
        if len(text) + len(line) > MAX_ADDED:
            break
        text += line + "\n"
    return {"prompt": f"{prompt.rstrip()}\n\n{text.rstrip()}", "refs": added, "used": [e["name"] for e in picked]}
