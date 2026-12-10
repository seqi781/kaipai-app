"""成片：一个项目做出来、要交给用户的视频，和剪辑版本（过程）分开管。

    <项目>/.lev/works.json   {"format": "lev.works@1", "works": [成片, …]}
    成片 = {"id": "w3", "file": "output/晨海.mp4", "title", "aspect": "9:16", "width", "height", "duration",
            "cover": 封面在第几秒（null = 默认）, "group": 分组（「系列 A 第 3 集」「抖音版」，null = 不分组）,
            "idea": 玩法（lev/ideas.py 的 id，null = 没有）, "version": 从哪个剪辑版本导出（v5，不是剪出来的 = null）,
            "by": "agent" | "task:<编号>" | "workflow:<名字>" | null（不知道）, "created", "final": false = 不算成片}

- 剪辑插件 cut_export 导出时自动登记（record）；智能体用 works_update 补标题、分组、封面，或者说明这次导出不算成片。
- output/ 里没登记过的视频（以前的项目、工作流和别的插件放进去的）列出时补登记，只是没有分组。
- 发布文案就是 output/ 里和视频同名的 .md（copy 字段，列出时现找）。
- 文件删了的条目列出时跳过（不删记录，文件回来了又能看到）。
- 向前兼容：遇到更高版本写的 works.json 只读不写（list 照样列，update 报错）。
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path

from . import locks, machine

FORMAT = "lev.works@1"
VERSION = 1
FILE = ".lev/works.json"
PLAYABLE = {".mp4", ".mov", ".webm", ".m4v"}
ASPECTS = {"9:16": 9 / 16, "16:9": 16 / 9, "1:1": 1.0, "4:3": 4 / 3, "3:4": 3 / 4, "4:5": 4 / 5, "21:9": 21 / 9}
MAX_TITLE, MAX_GROUP = 80, 40


class WorksError(ValueError):
    pass


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _version(data: dict) -> int:
    m = re.fullmatch(r"lev\.works@(\d+)", str(data.get("format") or FORMAT))
    return int(m.group(1)) if m else 999


def _load(work: Path) -> dict:
    try:
        data = json.loads((work / FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    if not isinstance(data.get("works"), list):
        data["works"] = []
    data["works"] = [w for w in data["works"] if isinstance(w, dict) and w.get("id") and w.get("file")]
    return data


def _save(work: Path, data: dict) -> None:
    path = work / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({**data, "format": FORMAT}, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


class _Locked:
    """改 works.json 时整台机器只一个（几个智能体可能同时导出）。"""

    def __init__(self, work: Path):
        self.path = work / ".lev" / "works.lock"

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(self.path, "a+")
        locks.lock(self.f)

    def __exit__(self, *exc):
        self.f.close()


def aspect_of(width, height) -> str | None:
    """宽高 -> 最接近的常见画幅（差得远就写成 宽:高 的最简比）。"""
    if not width or not height:
        return None
    r = width / height
    name, v = min(ASPECTS.items(), key=lambda kv: abs(kv[1] - r))
    if abs(v - r) / v < 0.03:
        return name
    a, b = int(width), int(height)
    while b:
        a, b = b, a % b
    return f"{int(width) // a}:{int(height) // a}"


def _probe(path: Path) -> dict:
    """时长、宽高（读不出来就空着，不让列表出错）。"""
    try:
        r = machine.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height:format=duration", "-of", "json", str(path)],
                        capture_output=True, text=True, timeout=30, encoding="utf-8", errors="replace")
        info = json.loads(r.stdout or "{}")
    except Exception:  # noqa: BLE001
        return {}
    st = (info.get("streams") or [{}])[0]
    try:
        dur = round(float((info.get("format") or {}).get("duration")), 2)
    except (TypeError, ValueError):
        dur = None
    return {"width": st.get("width"), "height": st.get("height"), "duration": dur,
            "aspect": aspect_of(st.get("width"), st.get("height"))}


def _origin(work: Path) -> tuple[str | None, str]:
    """(玩法, 谁做的)：项目记着的玩法（.lev/project.json 的 idea），工作流运行的算那个工作流的玩法。"""
    idea = by = None
    try:
        meta = json.loads((work / ".lev" / "project.json").read_text(encoding="utf-8"))
        idea = meta.get("idea") if isinstance(meta.get("idea"), str) else None
    except (OSError, ValueError, AttributeError):
        pass
    try:
        run = json.loads((work / ".lev" / "run.json").read_text(encoding="utf-8"))
        if isinstance(run, dict) and run.get("workflow"):
            by = f"workflow:{run['workflow']}"
            idea = idea or f"workflow:{run['workflow']}"
    except (OSError, ValueError):
        pass
    if os.environ.get("LEV_TASK_ID"):
        by = f"task:{os.environ['LEV_TASK_ID']}"
    return idea, by or "agent"


def _next_id(data: dict) -> str:
    n = max((int(m.group(1)) for w in data["works"] if (m := re.fullmatch(r"w(\d+)", str(w["id"])))), default=0)
    return f"w{n + 1}"


def _entry(data: dict, work: Path, file: str, **fields) -> dict:
    info = _probe(work / file)
    w = {"id": _next_id(data), "file": file, "title": Path(file).stem, "aspect": info.get("aspect"),
         "width": info.get("width"), "height": info.get("height"), "duration": info.get("duration"),
         "cover": None, "group": None, "idea": None, "version": None, "by": None, "created": _now(), "final": True}
    w.update({k: v for k, v in fields.items() if v is not None})
    data["works"].append(w)
    return w


def record(work, file: str, version: str | None = None, title: str | None = None,
           aspect: str | None = None) -> dict | None:
    """导出了一条成片（剪辑插件 cut_export 调用）：登记进 works.json，返回这一条。
    works.json 是更新版本的开拍写的就不动它，返回 None。"""
    work = Path(work)
    idea, by = _origin(work)
    with _Locked(work):
        data = _load(work)
        if _version(data) > VERSION:
            return None
        old = next((w for w in data["works"] if w["file"] == file), None)
        if old:  # 同一个文件又登记一次（不会发生：导出不覆盖），更新一下
            old.update(version=version or old.get("version"), title=title or old.get("title"))
            w = old
        else:
            w = _entry(data, work, file, version=version, title=title, idea=idea, by=by)
            if aspect and not w.get("aspect"):
                w["aspect"] = aspect
        _save(work, data)
        return dict(w)


def _view(work: Path, w: dict) -> dict:
    out = {**w}
    md = (work / w["file"]).with_suffix(".md")
    out["copy"] = md.relative_to(work).as_posix() if md.is_file() else None
    return out


def list_works(work, all_: bool = False) -> list[dict]:
    """这个项目的成片，新的在前。output/ 里没登记的视频顺便补登记。all_：连「不算成片」的也列出来。"""
    work = Path(work)
    out_dir = work / "output"
    files = sorted((f for f in out_dir.iterdir() if f.is_file() and not f.name.startswith(".")
                    and f.suffix.lower() in PLAYABLE), key=lambda f: f.stat().st_mtime) if out_dir.is_dir() else []
    data = _load(work)
    known = {w["file"] for w in data["works"]}
    new = [f for f in files if f"output/{f.name}" not in known]
    if new and (work / ".lev").is_dir():
        with _Locked(work):
            data = _load(work)
            known = {w["file"] for w in data["works"]}
            idea, by = _origin(work)
            for f in new:
                rel = f"output/{f.name}"
                if rel not in known:
                    created = datetime.fromtimestamp(f.stat().st_mtime).astimezone().isoformat(timespec="seconds")
                    _entry(data, work, rel, idea=idea, by=None if by == "agent" else by, created=created)
            if _version(data) <= VERSION:
                _save(work, data)
    works = [_view(work, w) for w in data["works"] if (work / w["file"]).is_file()
             and (all_ or w.get("final", True))]
    return sorted(works, key=lambda w: str(w.get("created") or ""), reverse=True)


def find(work, ref: str) -> dict:
    """按 id（w3）、路径（output/晨海.mp4）或文件名找一条。"""
    work = Path(work)
    ref = str(ref or "").strip()
    for w in list_works(work, all_=True):
        if ref in (w["id"], w["file"], Path(w["file"]).name, Path(w["file"]).stem):
            return w
    have = ", ".join(f"{w['id']} {w['file']}" for w in list_works(work, all_=True)) or "none yet"
    raise WorksError(f"No finished video {ref!r} in this project (have: {have}).")


def update(work, ref: str, title: str | None = None, group: str | None = None, cover: float | None = None,
           idea: str | None = None, final: bool | None = None) -> dict:
    """改一条成片的标题（只是显示名，文件名不变）、分组（"" 清掉）、封面秒数（负数 = 默认）、玩法（"" 清掉）、
    是不是成片（final=False：这次导出不算，列表里不再出现）。"""
    work = Path(work)
    target = find(work, ref)
    with _Locked(work):
        data = _load(work)
        if _version(data) > VERSION:
            raise WorksError("This project's finished-video list was written by a newer 开拍: update 开拍 to change it.")
        w = next(x for x in data["works"] if x["id"] == target["id"])
        if title is not None:
            t = re.sub(r"\s+", " ", str(title)).strip()
            if not t:
                raise WorksError("The title can't be empty.")
            w["title"] = t[:MAX_TITLE]
        if group is not None:
            w["group"] = re.sub(r"\s+", " ", str(group)).strip()[:MAX_GROUP] or None
        if cover is not None:
            c = float(cover)
            if c >= 0 and w.get("duration") and c > w["duration"]:
                raise WorksError(f"The cover time {c}s is past the end of the video ({w['duration']}s).")
            w["cover"] = round(c, 2) if c >= 0 else None
        if idea is not None:
            w["idea"] = str(idea).strip() or None
        if final is not None:
            w["final"] = bool(final)
        _save(work, data)
        return _view(work, w)


def all_works() -> list[dict]:
    """所有项目的成片（草稿项目除外），新的在前；每条带 project（文件夹名）和 project_name。"""
    from . import projects

    out = []
    for p in projects.list_projects():
        if p.get("draft"):
            continue
        for w in list_works(Path(p["path"])):
            out.append({**w, "project": p["id"], "project_name": p["name"]})
    return sorted(out, key=lambda w: str(w.get("created") or ""), reverse=True)
