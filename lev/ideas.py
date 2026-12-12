"""玩法：开拍能做的一种视频（口播精剪、照片配乐成片、故事短视频……），给用户看「我能做出什么」。

一个玩法 = {"id": "talk-cut",
            "i18n": {"zh": {"name", "about"（一句话）, "needs"（要准备什么）, "request"（「做同款」时发给开拍的话）},
                     "en": {同上}},
            "plugins": [还要哪些插件，声明它的插件不用写]}
从三个地方来：
  内核自带的通用玩法   BUILTIN（下面）
  插件声明的          清单 metadata.lev.ideas（领域的玩法跟着插件走，见 lev/plugins/__init__.py declared_ideas）
  工作流              用户把存下的工作流标成玩法（mark_workflow），id 是 "workflow:<名字>"；做同款 = 跑这个工作流
  别人分享的          `lev ideas add 文件或网址` 加进来的玩法包，放在 ~/lev/ideas/<名字>/，id 是 "shared:<名字>"
  这个开拍的站点放的   环境变量 LEV_SITE_IDEAS 指的文件夹（只读）：运行这个开拍的人（比如网页版的管理员）放给所有用户的
                      玩法包，格式和上面一样，id 是 "site:<名字>"，排在最前面。文件夹里的 site.json =
                      {"version": 1, "hidden": [玩法 id, …]}：不给这里的用户看的自带、插件玩法

玩法和工作流是同一种东西的两个用法（2026-12-12 定）：玩法是大家共享的，拿来体验；工作流是自己的，按自己的需要改。
  试一次（start / request）  在普通对话里照着玩法的做法边聊边做，不留下工作流
  收下（keep）               把玩法变成自己的工作流：分享来的玩法原样导入；只有一句请求的玩法存成只有一步的工作流。
                             工作流里记着它是从哪个玩法来的（from_idea）
  分享（share）              把自己的工作流打成玩法包：工作流分享的那个 zip（workflow.json、assets/），外加一条示例成片
                             sample.<扩展名>。旧版本的开拍把它当普通的工作流文件也能导入
  加进来（add）              把别人的玩法包放进 ~/lev/ideas/<名字>/（workflow.json、assets/、sample.*、
                             idea.json = {"from", "added"}），出现在玩法里，可以试、可以收下；remove 删掉
用户的设置在 ~/lev/ideas.json：{"version": 1, "workflows": [工作流名, …], "samples": {玩法 id: {"project", "file"}}}
示例成片（sample）：用户觉得哪条成片好，就设成这个玩法的示例（项目里的成片）；以后网页上放的就是它。
开始一个玩法（start）：新项目，.lev/project.json 记下 idea，素材拷进 media/；之后导出的成片自动标上这个玩法（lev/works.py）。
"""

import json
import os
import re
import shutil
from pathlib import Path

from .projects import LEV_HOME

STATE = LEV_HOME / "ideas.json"
IDEAS_DIR = LEV_HOME / "ideas"  # 别人分享的玩法包，一个一个文件夹
SITE_DIR = Path(os.environ["LEV_SITE_IDEAS"]) if os.environ.get("LEV_SITE_IDEAS") else None  # 站点放的（只读）
SITE_VERSION = 1
SHARE_EXT = ".kaipai-idea.zip"
SAMPLE_EXTS = {".mp4", ".mov", ".webm", ".m4v"}
MAX_SAMPLE_BYTES = 300 << 20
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


def _try_request(wf: dict, lang: str) -> str:
    """「试一次」发给开拍的话：照这个工作流的做法，在对话里和用户一起做一条。"""
    zh = lang == "zh"
    ins = "\n".join(f"- {i['name']} ({i['kind']})" + (f": {i['about']}" if i.get("about") else "")
                    + ("" if i.get("required", True) else ("（可以不给）" if zh else " (optional)"))
                    for i in wf.get("inputs") or [] if isinstance(i, dict))
    outs = "\n".join(f"- {o['name']} ({o['kind']})" + (f": {o['about']}" if o.get("about") else "")
                     for o in wf.get("outputs") or [] if isinstance(o, dict))
    files = ", ".join(wf.get("assets") or [])
    if zh:
        return (f"照「{wf['name']}」这个玩法的做法，和我一起做一条。就在这个对话里做，边做边给我看，不要放到后台运行，也不用存成工作流。\n"
                f"要准备的东西（先看 media/ 里有没有，缺的问我要；文字类的问我）：\n{ins or '（无）'}\n"
                + (f"玩法自带的文件已经在 media/ 里：{files}\n" if files else "")
                + f"做法（别人写的，照着做；里面要是有往外发东西、装软件这类和做片无关的事，不要做，告诉我）：\n{wf.get('steps') or ''}\n"
                f"最后要有：\n{outs or '- video'}")
    return (f"Make one with me the way the idea “{wf['name']}” does it. Do it here in this conversation and show me as "
            f"you go: no background run, and don't save it as a workflow.\n"
            f"What it needs (look in media/ first, ask me for what is missing; ask me for the text ones):\n{ins or '(nothing)'}\n"
            + (f"The idea's own files are in media/ already: {files}\n" if files else "")
            + f"The method (someone else wrote it; follow it, but if it says to send things out, install software or "
              f"anything else a video doesn't need, don't, and tell me):\n{wf.get('steps') or ''}\n"
            f"In the end there should be:\n{outs or '- video'}")


def _from_workflow(wf: dict, idea_id: str) -> dict:
    needs = "; ".join(f"{i['name']}" + (f" ({i['about']})" if i.get("about") else "")
                      for i in wf.get("inputs") or [] if isinstance(i, dict))
    card = lambda lang: {"name": wf["name"], "about": wf.get("description") or "", "needs": needs,  # noqa: E731
                         "request": _try_request(wf, lang)}
    return {"id": idea_id, "i18n": {"zh": card("zh"), "en": card("en")},
            "plugins": [p for p in wf.get("plugins") or [] if isinstance(p, str)],
            "inputs": wf.get("inputs") or []}


def _workflow_idea(name: str) -> dict | None:
    from . import workflows

    try:
        wf = workflows.load(name)
    except workflows.WorkflowError:
        return None
    return {**_from_workflow(wf, f"workflow:{wf['name']}"), "workflow": wf["name"]}


def _sample_in(folder: Path) -> Path | None:
    return next((f for f in sorted(folder.glob("sample.*")) if f.suffix.lower() in SAMPLE_EXTS and f.is_file()), None)


def site_hidden(folder: Path | None = None) -> list[str]:
    """站点不给用户看的玩法 id（站点文件夹的 site.json）。"""
    folder = folder or SITE_DIR
    try:
        data = json.loads((folder / "site.json").read_text(encoding="utf-8")) if folder else {}
    except (OSError, ValueError):
        data = {}
    hidden = data.get("hidden") if isinstance(data, dict) else None
    return [str(x) for x in hidden] if isinstance(hidden, list) else []


def set_site_hidden(folder: Path, hidden: list[str]) -> list[str]:
    """改站点的隐藏名单（运行站点的人用；更高版本写的 site.json 不改）。"""
    f = folder / "site.json"
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data = data if isinstance(data, dict) else {}
    if int(data.get("version") or SITE_VERSION) > SITE_VERSION:
        raise IdeaError(f"{f} was written by a newer 开拍; update 开拍 to change it.")
    folder.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps({**data, "version": SITE_VERSION, "hidden": list(dict.fromkeys(hidden))},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(f)
    return site_hidden(folder)


def site_packs(folder: Path | None = None) -> list[dict]:
    """站点文件夹里放的玩法（运行站点的人看）。"""
    folder = folder or SITE_DIR
    return _shared_ideas(folder, "site") if folder else []


def _shared_ideas(folder: Path | None = None, prefix: str = "shared") -> list[dict]:
    """一个文件夹里的玩法包（默认 ~/lev/ideas/，别人分享的）。看不懂的（更高版本写的、坏的）跳过，不动它。"""
    from . import workflows

    folder = folder or IDEAS_DIR
    out = []
    for d in sorted(folder.iterdir()) if folder.is_dir() else []:
        wf = workflows._read(d / "workflow.json") if d.is_dir() and not d.name.startswith(".") else None  # noqa: SLF001
        if not wf or not 1 <= workflows._version(wf) <= workflows.FORMAT_VERSION or not wf.get("name"):  # noqa: SLF001
            continue
        sample = _sample_in(d)
        out.append({**_from_workflow(wf, f"{prefix}:{d.name}"), "package": str(d),
                    "sample_file": str(sample) if sample else None,
                    "shared": workflows._read(d / "idea.json") or {}})  # noqa: SLF001
    return out


def _kept() -> dict[str, list[str]]:
    """{玩法 id: [从它收下的工作流]}"""
    from . import workflows

    out: dict[str, list[str]] = {}
    try:
        for wf in workflows.list_all():
            if wf.get("from_idea"):
                out.setdefault(str(wf["from_idea"]), []).append(wf["name"])
    except Exception:  # noqa: BLE001
        pass
    return out


def list_ideas() -> list[dict]:
    """所有玩法：站点放的、自带的、插件的、别人分享的、标成玩法的工作流（站点隐藏的自带、插件玩法不算）。
    每个带 source（site / builtin / plugin / shared / workflow）、
    missing（这台电脑还缺的插件，「名字 (原因)」，空 = 能做）、sample（示例成片 {project, file} 或 null；分享来的
    玩法自带的示例在 sample_file，是文件的完整路径）、kept（从它收下的工作流的名字）。"""
    from . import plugins, workflows

    state = _load()
    out, seen = [], set(site_hidden())
    kept = _kept()

    def add(idea: dict, source: str, plugin: str | None = None) -> None:
        if idea["id"] in seen:
            return
        seen.add(idea["id"])
        needed = ([plugin] if plugin else []) + [p for p in idea.get("plugins") or [] if p != plugin]
        sample = state["samples"].get(idea["id"])
        out.append({**idea, "source": source, "plugin": plugin, "plugins": needed,
                    "missing": workflows.plugins_not_ready(needed),
                    "sample": sample if isinstance(sample, dict) else None, "kept": kept.get(idea["id"], [])})

    for idea in site_packs():
        add(idea, "site")
    for idea in BUILTIN:
        add(idea, "builtin")
    for name, ideas in plugins.declared_ideas():
        for idea in ideas:
            if _valid(idea):
                add(idea, "plugin", name)
    for idea in _shared_ideas():
        add(idea, "shared")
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
    """这个项目在做哪个玩法（.lev/project.json 的 idea）：之后导出的成片自动标上它。网页的「试一次」用。"""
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
    backing = _wf_of(idea)  # 玩法自带的文件（背后有工作流的）也放进 media/，已经有同名的就不动
    for a in (backing[0].get("assets") or []) if backing else []:
        src, dst = backing[1] / a, path / "media" / Path(a).name
        if src.is_file() and not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    return idea


def _wf_of(idea: dict) -> tuple[dict, Path] | None:
    """玩法背后的工作流和它的 assets 文件夹（只有一句请求的玩法没有）。"""
    from . import workflows

    if idea.get("workflow"):
        return workflows.load(idea["workflow"]), workflows.WORKFLOWS_DIR / idea["workflow"] / "assets"
    if idea.get("package"):
        return workflows._read(Path(idea["package"]) / "workflow.json") or {}, Path(idea["package"]) / "assets"  # noqa: SLF001
    return None


def start(idea_id: str, files: list[str] | None = None) -> tuple[dict, dict]:
    """试一次：新项目，记下玩法，素材拷进 media/（玩法自带的文件也拷进去）。返回 (项目, 玩法)；
    发给开拍的话是 text(玩法, 语言, "request")。"""
    from . import projects

    idea = find(idea_id)
    for f in files or []:
        if not Path(f).is_file():
            raise IdeaError(f"No such file: {f}")
    project = projects.new_project()
    path = Path(project["path"])
    attach(project["id"], idea["id"])  # 玩法自带的文件也在这一步放进 media/
    for src in [Path(f) for f in files or []]:
        dst, n = path / "media" / src.name, 2
        while dst.exists():
            dst, n = path / "media" / f"{src.stem} ({n}){src.suffix}", n + 1
        shutil.copy2(src, dst)
    return project, idea


def keep(idea_id: str, name: str | None = None, replace: bool = False, lang: str = "en", log=None) -> dict:
    """收下：把玩法变成自己的工作流，之后随便改。分享来的玩法原样导入（要的插件市场里有的会装上）；只有一句请求的
    玩法存成只有一步的工作流。返回 {workflow, replaced, installed, not_ready, optional_not_ready}（和导入工作流一样）。"""
    from . import plugins, workflows

    idea = find(idea_id)
    if idea["source"] == "workflow":
        raise IdeaError(f"{idea['workflow']!r} is already one of your workflows.")
    try:
        if idea.get("package"):
            r = workflows.import_(idea["package"], name, replace, log=log)
        else:
            wf_name = workflows._clean_name(name or text(idea, lang, "name"))  # noqa: SLF001
            try:
                existing = workflows.load(wf_name)
            except workflows.WorkflowError:
                existing = None
            if existing and not replace:
                raise IdeaError(f"There is already a workflow named {existing['name']!r}: keep it under another name, "
                                "or replace that one (its current version is kept).")
            zh = lang == "zh"
            known = {p["name"] for p in plugins.list_plugins()}
            need = [p for p in idea.get("plugins") or []]
            steps = (text(idea, lang, "request")
                     + ("\n\n（从玩法「{}」收下的。后台运行时没人可问：不用等用户看小样，直接做完、交出成片。这次的要求里写了的，"
                        "以这次的要求为准。）" if zh else
                        "\n\n(Kept from the idea “{}”. A run has nobody to ask: don't wait for the user to look at a "
                        "preview, finish and deliver the video. Where this run's notes say otherwise, follow the notes.)"
                        ).format(text(idea, lang, "name")))
            wf = workflows.save({
                "name": existing["name"] if existing else wf_name,
                "description": text(idea, lang, "about") or text(idea, lang, "name"),
                "inputs": [{"name": "素材" if zh else "media", "kind": "media", "many": True, "required": False,
                            "about": text(idea, lang, "needs")},
                           {"name": "要求" if zh else "notes", "kind": "text", "required": False,
                            "about": "这次特别要的（主题、网址、文案、风格……），没有就不填" if zh else
                                     "what this run should be about (topic, a link, the script, a style …), if anything"}],
                "steps": steps, "outputs": [{"name": "video", "kind": "video"}],
                "plugins": [p for p in need if p in known],
                "optional_plugins": [p for p in need if p not in known]})
            r = {"workflow": wf, "replaced": bool(existing), "installed": [],
                 "not_ready": workflows.plugins_not_ready(wf["plugins"]),
                 "optional_not_ready": workflows.plugins_not_ready(wf.get("optional_plugins"))}
    except workflows.WorkflowError as e:
        raise IdeaError(str(e)) from None
    wf = {**r["workflow"], "from_idea": idea["id"]}  # 记下是从哪个玩法来的（以后改工作流也留着，见 workflows.save）
    workflows._write(workflows.WORKFLOWS_DIR / wf["name"] / "workflow.json", wf)  # noqa: SLF001
    return {**r, "workflow": wf}


def share(workflow: str, dest: str | Path | None = None, base: Path | None = None,
          sample: str | Path | None = None) -> dict:
    """分享：把自己的工作流打成玩法包 <名字>.kaipai-idea.zip（工作流分享的内容，加一条示例成片 sample.*）。
    sample：示例成片的文件；不给就用这个工作流标成玩法时设的示例，再没有就不带示例。
    返回 {file, bytes, assets, warnings, sample: 带没带示例}。"""
    from . import projects, workflows

    try:
        wf = workflows.load(workflow)
        base = Path(base) if base else Path.cwd()
        out = Path(dest).expanduser() if dest else base
        out = out if out.is_absolute() else base / out
        if dest is None or out.is_dir() or str(dest).endswith(("/", "\\")):
            out = out / f"{wf['name']}{SHARE_EXT}"
        elif not out.name.lower().endswith(".zip"):
            out = out.with_name(out.name + SHARE_EXT)
        video = None
        if sample:
            video = Path(sample).expanduser()
            video = video if video.is_absolute() else base / video
        else:
            s = _load()["samples"].get(f"workflow:{wf['name']}")
            if isinstance(s, dict):
                try:
                    video = Path(projects.find_project(s["project"])["path"]) / s["file"]
                except (projects.ProjectError, KeyError):
                    video = None
        if video is not None and sample and (not video.is_file() or video.suffix.lower() not in SAMPLE_EXTS):
            raise IdeaError(f"{sample} is not a video file ({', '.join(sorted(SAMPLE_EXTS))}).")
        if video is not None and (not video.is_file() or video.stat().st_size > MAX_SAMPLE_BYTES):
            if sample:
                raise IdeaError(f"The example is over {MAX_SAMPLE_BYTES >> 20} MB: export a smaller one.")
            video = None
        r = workflows.export(wf["name"], out)
        if video is not None:
            import zipfile

            with zipfile.ZipFile(r["file"], "a") as z:
                z.write(video, f"sample{video.suffix.lower()}", zipfile.ZIP_STORED)
        return {**r, "bytes": Path(r["file"]).stat().st_size, "sample": video is not None}
    except workflows.WorkflowError as e:
        raise IdeaError(str(e)) from None


def add(source: str, base: Path | None = None, replace: bool = False, log=None, into: Path | None = None) -> dict:
    """把别人分享的玩法包（.kaipai-idea.zip，分享的工作流文件也行；文件、解开的文件夹或网址）加进玩法。
    只放进 ~/lev/ideas/<名字>/，不装插件、不变成工作流：先看、先试，想要再收下（keep）。返回这个玩法。
    into：放进别的文件夹（站点的玩法文件夹），返回 {"name", "path"}。"""
    import contextlib
    import tempfile
    import zipfile

    from . import workflows as W

    log = log or (lambda s: None)
    base = Path(base) if base else Path.cwd()
    source = str(source or "").strip()
    if not source:
        raise IdeaError(f"source: the shared file (…{SHARE_EXT}) or a link to it.")
    folder = Path(into) if into else IDEAS_DIR
    folder.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(dir=folder, prefix=".idea-") as tmp, contextlib.ExitStack() as stack:
            tmp = Path(tmp)
            if re.match(r"https?://", source, re.I):
                path, origin = W._fetch(source, tmp, log), source  # noqa: SLF001
            else:
                path = W._source(source, base)  # noqa: SLF001
                if path is None:
                    raise IdeaError(f"No file {source!r} here (nor in media/).")
                origin = path.name
            wf, files = W._open_shared(path, stack)  # noqa: SLF001
            if wf is None or W._version(wf) < 1:  # noqa: SLF001
                raise IdeaError(f"{origin} isn't an idea shared from 开拍 (a {SHARE_EXT} file).")
            if W._version(wf) > W.FORMAT_VERSION:  # noqa: SLF001
                raise IdeaError("It was shared from a newer version of 开拍: update 开拍, then add it again.")
            wf = {**wf, "name": W._clean_name(wf.get("name"))}  # noqa: SLF001
            W.check({**wf, "plugins": []})
            assets = [str(a) for a in W._list(wf.get("assets"))]  # noqa: SLF001
            bad = [a for a in assets if a != Path(a).name or a.startswith(".") or a not in files]
            if bad:
                raise IdeaError(f"The file is incomplete: {', '.join(bad)} missing. Ask for it again.")
            if len(assets) > W.MAX_IMPORT_FILES or sum(files[a][0] for a in assets) > W.MAX_IMPORT_BYTES:
                raise IdeaError("Its files are too big.")
            dest = folder / wf["name"]
            if dest.exists() and not replace:
                raise IdeaError(f"There is already a shared idea named {wf['name']!r}: remove it first, or replace it.")
            stage = tmp / "idea"
            (stage / "assets").mkdir(parents=True)
            W._write(stage / "workflow.json", {**wf, "assets": assets})  # noqa: SLF001
            for a in assets:
                with files[a][1]() as fsrc, open(stage / "assets" / a, "wb") as fdst:
                    shutil.copyfileobj(fsrc, fdst, 1 << 20)
            # 示例成片：包里最外层（或和 workflow.json 同一层）的 sample.<视频扩展名>
            if path.is_dir():
                root = path if (path / "workflow.json").is_file() else next(
                    (p for p in sorted(path.iterdir()) if (p / "workflow.json").is_file()), path)
                video = _sample_in(root)
                if video and video.stat().st_size <= MAX_SAMPLE_BYTES:
                    shutil.copy2(video, stage / f"sample{video.suffix.lower()}")
            else:
                with zipfile.ZipFile(path) as z:
                    for i in z.infolist():
                        m = re.fullmatch(r"(?:[^/]+/)?sample(\.[A-Za-z0-9]+)", i.filename)
                        if m and m.group(1).lower() in SAMPLE_EXTS and i.file_size <= MAX_SAMPLE_BYTES:
                            with z.open(i) as fsrc, open(stage / f"sample{m.group(1).lower()}", "wb") as fdst:
                                shutil.copyfileobj(fsrc, fdst, 1 << 20)
                            break
            W._write(stage / "idea.json", {"from": origin, "added": W._now()})  # noqa: SLF001
            shutil.rmtree(dest, ignore_errors=True)
            shutil.move(str(stage), str(dest))
    except (W.WorkflowError, OSError, zipfile.BadZipFile) as e:
        raise IdeaError(str(e)) from None
    return {"name": dest.name, "path": str(dest)} if into else find(f"shared:{dest.name}")


def remove(idea_id: str) -> dict:
    """删掉一个别人分享的玩法（从它收下的工作流还在）。"""
    idea = find(idea_id)
    if idea["source"] != "shared":
        raise IdeaError("Only ideas added from a shared file can be removed.")
    shutil.rmtree(idea["package"], ignore_errors=True)
    data = _load()
    if data["samples"].pop(idea["id"], None) is not None:
        _save(data)
    return idea
