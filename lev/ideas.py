"""玩法：开拍能做的一种视频（口播精剪、照片配乐成片、故事短视频……），给用户看「我能做出什么」。

一个玩法 = {"id": "talk-cut",
            "i18n": {"zh": {"name", "about"（一句话）, "needs"（要准备什么）, "request"（「做同款」时发给开拍的话）},
                     "en": {同上}},
            "plugins": [还要哪些插件，声明它的插件不用写]}
从三个地方来：
  内核自带的通用玩法   BUILTIN（下面）
  插件声明的          清单 metadata.lev.ideas（领域的玩法跟着插件走，见 lev/plugins/__init__.py declared_ideas）
  工作流              用户把存下的工作流标成玩法（mark_workflow），id 是 "workflow:<名字>"；做同款 = 跑这个工作流
用户的设置在 ~/lev/ideas.json：{"version": 1, "workflows": [工作流名, …], "samples": {玩法 id: {"project", "file"}}}
示例成片（sample）：用户觉得哪条成片好，就设成这个玩法的示例（项目里的成片）；以后网页上放的就是它。
开始一个玩法（start）：新项目，.lev/project.json 记下 idea，素材拷进 media/；之后导出的成片自动标上这个玩法（lev/works.py）。
"""

import json
import re
import shutil
from pathlib import Path

from .projects import LEV_HOME

STATE = LEV_HOME / "ideas.json"
VERSION = 1
_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")

BUILTIN = [
    {"id": "photo-music",
     "i18n": {
         "zh": {"name": "照片配乐成片",
                "about": "几张照片加一首歌，跟着节拍剪成一条有推拉、有标题的配乐短片。",
                "needs": "5～20 张照片（可以夹几段短视频），一首歌",
                "request": "把 media/ 里的照片剪成一条配乐短片：跟着音乐的节拍换图，加一点推拉，开头一句标题，竖屏 9:16。"
                           "剪好先给我看小样。"},
         "en": {"name": "Photos to music",
                "about": "A few photos and a song, cut to the beat into a short with gentle zooms and a title.",
                "needs": "5–20 photos (a few short clips are fine too), one song",
                "request": "Cut the photos in media/ into a short video to the music: change pictures on the beat, add "
                           "gentle zooms and a one-line title at the start, vertical 9:16. Show me a preview first."}},
     "plugins": []},
]


class IdeaError(ValueError):
    pass


# ---------- 设置 ----------

def _load() -> dict:
    try:
        data = json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data.setdefault("version", VERSION)
    if not isinstance(data.get("workflows"), list):
        data["workflows"] = []
    if not isinstance(data.get("samples"), dict):
        data["samples"] = {}
    return data


def _save(data: dict) -> None:
    if _load()["version"] > VERSION:
        raise IdeaError("~/lev/ideas.json was written by a newer 开拍; update 开拍 to change it.")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps({**data, "version": VERSION}, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STATE)


# ---------- 列出 ----------

def _valid(idea) -> bool:
    if not isinstance(idea, dict) or not _ID.fullmatch(str(idea.get("id") or "")):
        return False
    i18n = idea.get("i18n")
    return isinstance(i18n, dict) and all(isinstance(i18n.get(l), dict) and i18n[l].get("name")
                                          and i18n[l].get("request") for l in ("zh", "en"))


def _workflow_idea(name: str) -> dict | None:
    from . import workflows

    try:
        wf = workflows.load(name)
    except workflows.WorkflowError:
        return None
    needs = "; ".join(f"{i['name']}" + (f" ({i['about']})" if i.get("about") else "")
                      for i in wf.get("inputs") or [] if isinstance(i, dict))
    text = {"name": wf["name"], "about": wf.get("description") or "", "needs": needs,
            "request": f"Run the saved workflow “{wf['name']}”."}
    return {"id": f"workflow:{wf['name']}", "i18n": {"zh": text, "en": text},
            "plugins": [p for p in wf.get("plugins") or [] if isinstance(p, str)], "workflow": wf["name"],
            "inputs": wf.get("inputs") or []}


def list_ideas() -> list[dict]:
    """所有玩法：自带的、插件的、标成玩法的工作流。每个带 source（builtin / plugin / workflow）、
    missing（这台电脑还缺的插件，「名字 (原因)」，空 = 能做）、sample（示例成片 {project, file} 或 null）。"""
    from . import plugins, workflows

    state = _load()
    out, seen = [], set()

    def add(idea: dict, source: str, plugin: str | None = None) -> None:
        if idea["id"] in seen:
            return
        seen.add(idea["id"])
        needed = ([plugin] if plugin else []) + [p for p in idea.get("plugins") or [] if p != plugin]
        sample = state["samples"].get(idea["id"])
        out.append({**idea, "source": source, "plugin": plugin, "plugins": needed,
                    "missing": workflows.plugins_not_ready(needed),
                    "sample": sample if isinstance(sample, dict) else None})

    for idea in BUILTIN:
        add(idea, "builtin")
    for name, ideas in plugins.declared_ideas():
        for idea in ideas:
            if _valid(idea):
                add(idea, "plugin", name)
    for name in state["workflows"]:
        idea = _workflow_idea(str(name))
        if idea:
            add(idea, "workflow")
    return out


def find(idea_id: str) -> dict:
    key = str(idea_id or "").strip()
    all_ = list_ideas()
    for idea in all_:
        if idea["id"] == key or idea["id"].casefold() == key.casefold():
            return idea
    raise IdeaError(f"No idea {idea_id!r} (have: {', '.join(i['id'] for i in all_)}).")


def text(idea: dict, lang: str, key: str) -> str:
    i18n = idea.get("i18n") or {}
    return str((i18n.get(lang) or i18n.get("en") or {}).get(key) or "")


def samples() -> dict:
    """{玩法 id: {"project", "file"}}：设成示例的成片。"""
    return {k: v for k, v in _load()["samples"].items() if isinstance(v, dict)}


# ---------- 改 ----------

def set_sample(idea_id: str, project: str | None, file: str | None = None) -> dict:
    """把一条成片设成玩法的示例（project=None 清掉）。成片要真在那个项目的 output/ 里。"""
    from . import projects

    idea = find(idea_id)
    data = _load()
    if project is None:
        data["samples"].pop(idea["id"], None)
    else:
        p = projects.find_project(project)
        f = str(file or "")
        if not f.startswith("output/"):
            f = f"output/{f}"
        path = Path(p["path"]) / f
        if not path.is_file() or not path.resolve().is_relative_to((Path(p["path"]) / "output").resolve()):
            raise IdeaError(f"{f} is not a video in project {p['name']}'s output/.")
        data["samples"][idea["id"]] = {"project": p["id"], "file": f}
    _save(data)
    return find(idea["id"])


def mark_workflow(name: str, on: bool = True) -> list[str]:
    """把存下的工作流标成玩法（on=False 取消）。返回现在标着的工作流。"""
    from . import workflows

    data = _load()
    if on:
        wf = workflows.load(name)  # 没有就报错
        if wf["name"] not in data["workflows"]:
            data["workflows"].append(wf["name"])
    else:
        key = str(name).casefold()
        data["workflows"] = [n for n in data["workflows"] if str(n).casefold() != key]
    _save(data)
    return data["workflows"]


def attach(project: str, idea_id: str) -> dict:
    """这个项目在做哪个玩法（.lev/project.json 的 idea）：之后导出的成片自动标上它。网页的「做同款」用。"""
    from . import projects

    idea = find(idea_id)
    path = Path(projects.find_project(project)["path"])
    meta_file = path / ".lev" / "project.json"
    try:
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {"id": path.name}
    meta["idea"] = idea["id"]
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return idea


def start(idea_id: str, files: list[str] | None = None) -> tuple[dict, dict]:
    """开始做一个玩法（不是工作流的）：新项目，记下玩法，素材拷进 media/。返回 (项目, 玩法)。"""
    from . import projects

    idea = find(idea_id)
    if idea.get("workflow"):
        raise IdeaError(f"{idea['id']} is a workflow: start it with `lev run {idea['workflow']} INPUT=VALUE …`.")
    for f in files or []:
        if not Path(f).is_file():
            raise IdeaError(f"No such file: {f}")
    project = projects.new_project()
    path = Path(project["path"])
    attach(project["id"], idea["id"])
    for f in files or []:
        src = Path(f)
        dst, n = path / "media" / src.name, 2
        while dst.exists():
            dst, n = path / "media" / f"{src.stem} ({n}){src.suffix}", n + 1
        shutil.copy2(src, dst)
    return project, idea
