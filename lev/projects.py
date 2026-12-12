"""项目管理：所有项目放在固定位置 ~/lev/projects/<项目名>/，命令行和网页共用。

和 Claude Code 的会话一样：每次启动新建一个项目（名字是时间，如 20261207-153012），
用 /resume 回到以前的项目；退出时空项目（没有素材、成片）自动删除。

<项目名>/
    media/                  素材（用户放进来的，开拍只读不改）
    output/                 成片
    .lev/                   开拍的数据（都放这里，不放到项目外层）
        project.json        项目信息（id、名称、创建时间；draft：首页加了素材、还没按「开始」）
        index/<素材>.json    素材理解：基本信息、画面描述、镜头切换、静音段（lev/media_index.py）
        timelines/v<n>.json 剪辑单（lev.cut@1），每改一次存一个新版本，旧版本不动（lev/cut.py）
        sessions/<id>.jsonl 对话记录：每段对话一个文件，每轮一行（lev/sessions.py）
        cache/              缩略图 thumbs/、抽帧 frames/、各版剪辑单的小样 previews/v<n>.mp4，删了能重建

原则：文件是唯一的依据，命令行、智能体、网页都只读写这些文件；素材只读，成片只由时间线生成；
cache/ 可以随时删，index/、timelines/、sessions/ 是要保留的工作成果。

开拍的全局文件也在 ~/lev/ 下（可用环境变量 LEV_HOME 改位置）：
    state.json          上次打开的项目、第一次用的引导做到哪了（onboarding）
    samples/            教程用的下载（lev/tutorial）
    history             命令行输入历史
    cache/render/       出片的中间画面（lev/render_cache.py，有总量上限，随时可以删）
    machine.json        这台机器的 ffmpeg 配置（核心数、编码器，lev/machine.py 自动探测）
    bin/                低优先级的 ffmpeg / ffprobe 包装脚本，智能体的 PATH 里排第一
"""

import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

LEV_HOME = Path(os.environ.get("LEV_HOME", Path.home() / "lev")).expanduser()
PROJECTS_DIR = LEV_HOME / "projects"
STATE_FILE = LEV_HOME / "state.json"
HISTORY_FILE = LEV_HOME / "history"
# 能当封面的文件（网页项目卡片用 ffmpeg 截一帧）
# 项目分类（自动起名时由模型选一个；网页按它筛选）
CATEGORIES = ("vlog", "talk", "ad", "montage", "event", "tutorial", "other")
VISUAL_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".flv",
               ".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
# 首页一加素材就建项目、马上上传（draft）；按「开始」或从别处打开它才算开始。
# 过了这么久还没开始的草稿项目连同上传的素材一起删掉（sweep_drafts）
DRAFT_HOURS = 24
# 浏览器能直接放的成片（首页放映厅用）
PLAYABLE_EXTS = {".mp4", ".mov", ".webm", ".m4v"}


class ProjectError(ValueError):
    pass


def _clean_name(name: str) -> str:
    """项目名就是文件夹名：允许中文、字母、数字、空格、- _ .，去掉其他字符。"""
    name = re.sub(r"[^\w\- .]", "", name.strip(), flags=re.UNICODE).strip(" .")
    if not name:
        raise ProjectError("Invalid project name")
    return name[:64]


def project_dir(name: str) -> Path:
    return PROJECTS_DIR / _clean_name(name)


def _info(path: Path) -> dict:
    meta_file = path / ".lev" / "project.json"
    try:
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    return {"id": path.name, "name": meta.get("name", path.name),
            "created": meta.get("created", ""), "opened": meta.get("opened", ""),
            "media": _count(path / "media"), "output": _count(path / "output"),
            "category": meta.get("category"), "cover": _cover(path), "path": str(path),
            "draft": bool(meta.get("draft")), "provisional": bool(meta.get("provisional")), "tutorial": meta.get("tutorial")}


def _cover(path: Path) -> str | None:
    """封面：最新的成片，没有成片就用第一个素材（相对项目的路径）。"""
    for folder in ("output", "media"):
        d = path / folder
        files = [p for p in d.iterdir() if p.is_file() and not p.name.startswith(".")
                 and p.suffix.lower() in VISUAL_EXTS] if d.is_dir() else []
        if files:
            f = max(files, key=lambda p: p.stat().st_mtime) if folder == "output" else min(files)
            return f"{folder}/{f.name}"
    return None


def _count(folder: Path) -> int:
    return sum(1 for p in folder.iterdir() if p.is_file()) if folder.is_dir() else 0


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def list_projects() -> list[dict]:
    """最近打开的在前。"""
    if not PROJECTS_DIR.is_dir():
        return []
    return sorted((_info(p) for p in PROJECTS_DIR.iterdir() if (p / ".lev").is_dir()),
                  key=lambda p: p["opened"] or p["created"], reverse=True)


def list_works() -> list[dict]:
    """作品：每个项目 output/ 里最新的一条视频（首页放映厅用），新的在前。
    title 是成片的文件名（智能体会给成片起片名），versions 是这个项目一共有几条成片视频。"""
    works = []
    if not PROJECTS_DIR.is_dir():
        return works
    for path in PROJECTS_DIR.iterdir():
        out = path / "output"
        if not (path / ".lev").is_dir() or not out.is_dir():
            continue
        vids = [f for f in out.iterdir() if f.is_file() and not f.name.startswith(".")
                and f.suffix.lower() in PLAYABLE_EXTS]
        if not vids:
            continue
        f = max(vids, key=lambda x: x.stat().st_mtime)
        info = _info(path)
        works.append({"project": path.name, "project_name": info["name"], "category": info["category"],
                      "title": f.stem, "path": f"output/{f.name}", "versions": len(vids),
                      "at": datetime.fromtimestamp(f.stat().st_mtime).astimezone().isoformat(timespec="seconds")})
    return sorted(works, key=lambda w: w["at"], reverse=True)


def exists(name: str) -> bool:
    try:
        return (project_dir(name) / ".lev").is_dir()
    except ProjectError:
        return False


def create_project(name: str, draft: bool = False) -> dict:
    path = project_dir(name)
    if (path / ".lev").is_dir():
        raise ProjectError(f"Project already exists: {path.name}")
    for sub in ("media", "output", ".lev"):
        (path / sub).mkdir(parents=True, exist_ok=True)
    meta = {"id": path.name, "name": path.name, "created": _now()}
    if draft:
        meta["draft"] = True
    (path / ".lev" / "project.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return _info(path)


def new_project(draft: bool = False) -> dict:
    """新建并打开一个以当前时间命名的项目。draft：首页一加素材就建的草稿项目，先不打开
    （打开时才算开始，见 open_project；DRAFT_HOURS 内没开始就被 sweep_drafts 删掉）。"""
    base = datetime.now().strftime("%Y%m%d-%H%M%S")
    name, n = base, 2
    while project_dir(name).exists():
        name, n = f"{base}-{n}", n + 1
    create_project(name, draft)
    return _info(project_dir(name)) if draft else open_project(name)


def open_project(name: str) -> dict:
    """打开已有项目（并补齐缺的子文件夹），记为「上次打开」。"""
    if not exists(name):
        raise ProjectError(f"No such project: {name}")
    path = project_dir(name)
    for sub in ("media", "output"):
        (path / sub).mkdir(exist_ok=True)
    meta_file = path / ".lev" / "project.json"
    try:
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {"id": path.name, "name": path.name}
    meta["opened"] = _now()
    meta.pop("draft", None)  # opened: it has started, it stays
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    _save_state({"last_project": path.name})
    return _info(path)


def is_unnamed(project: dict) -> bool:
    """还没正式起名：新建时的时间名字，或者临时拿第一句话当的名字（provisional）。"""
    return bool(project.get("provisional")) or project["name"] == project["id"] and bool(re.fullmatch(r"\d{8}-\d{6}(-\d+)?", project["id"]))


def set_name(project_id: str, name: str | None = None, category: str | None = None,
             provisional: bool = False) -> dict:
    """改项目的显示名和/或分类。provisional：临时名字，之后还会自动起名。文件夹名不变，所以地址、/resume 序号都不受影响。"""
    if name is not None:
        name = re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\"'`“”‘’「」《》]", "", name)).strip(" .。")[:40]
        if not name:
            raise ProjectError("Invalid project name")
    meta_file = project_dir(project_id) / ".lev" / "project.json"
    try:
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {"id": project_id}
    if name:
        meta["name"] = name
        meta.pop("provisional", None)
        if provisional:
            meta["provisional"] = True
    if category in CATEGORIES:
        meta["category"] = category
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return _info(project_dir(project_id))


def last_project() -> dict | None:
    """上次打开的项目（lev -c 用），没有就返回 None。"""
    last = _load_state().get("last_project")
    return open_project(last) if last and exists(last) else None


def find_project(key: str) -> dict:
    """按名字，或按 /resume 列表里的序号（1 起）找项目。"""
    if key.isdigit() and not exists(key):
        items = list_projects()
        i = int(key) - 1
        if 0 <= i < len(items):
            return items[i]
        raise ProjectError(f"No project #{key}")
    if not exists(key):
        named = [p for p in list_projects() if p["name"] == key]  # 也可以用起好的名字找
        if named:
            return named[0]
        raise ProjectError(f"No such project: {key}")
    return _info(project_dir(key))


def is_draft(name: str) -> bool:
    """首页一加素材就建的、还没开始的项目？"""
    try:
        return bool(json.loads((project_dir(name) / ".lev" / "project.json").read_text(encoding="utf-8")).get("draft"))
    except (OSError, ValueError, ProjectError):
        return False


def sweep_drafts() -> list[str]:
    """删掉放了 DRAFT_HOURS 还没开始的草稿项目（首页加了素材却没按「开始」就走了），返回删掉的 id。"""
    if not PROJECTS_DIR.is_dir():
        return []
    removed = []
    now = datetime.now().astimezone()
    for path in PROJECTS_DIR.iterdir():
        meta_file = path / ".lev" / "project.json"
        try:
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
            if not meta.get("draft"):
                continue
            created = datetime.fromisoformat(meta.get("created") or "")
            if created.tzinfo is None:
                created = created.astimezone()
        except (OSError, ValueError, TypeError):
            continue
        if (now - created).total_seconds() > DRAFT_HOURS * 3600:
            shutil.rmtree(path, ignore_errors=True)
            removed.append(path.name)
    return removed


def remove_if_empty(project: dict) -> bool:
    """项目里除了 .lev/project.json 什么都没有（没素材、没成片、没别的文件）就删掉。"""
    path = Path(project["path"])
    if not path.is_dir() or path.parent != PROJECTS_DIR:
        return False
    files = [p for p in path.rglob("*") if p.is_file()]
    if any(p != path / ".lev" / "project.json" for p in files):
        return False
    shutil.rmtree(path)
    if _load_state().get("last_project") == path.name:  # 「上次的项目」退回到剩下最近的那个
        rest = list_projects()
        _save_state({"last_project": rest[0]["id"] if rest else None})
    return True


def delete(pid: str) -> None:
    """删掉一个项目和里面的一切（素材、成片、对话记录……）。"""
    path = PROJECTS_DIR / pid
    if not pid or path.parent != PROJECTS_DIR or not path.is_dir():
        raise FileNotFoundError(f"No such project: {pid}")
    shutil.rmtree(path)
    if _load_state().get("last_project") == pid:
        rest = list_projects()
        _save_state({"last_project": rest[0]["id"] if rest else None})


def _load_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save_state(state: dict) -> None:
    LEV_HOME.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps({**_load_state(), **state}, ensure_ascii=False, indent=2), encoding="utf-8")


def onboarding() -> dict:
    """第一次用的引导做到哪了：{"done": 网页欢迎页做完或跳过的时间, "tutorial": 装过的教程项目 id,
    "cli_hint": 命令行提示过 lev tutorial}。"""
    return _load_state().get("onboarding") or {}


def set_onboarding(**fields) -> dict:
    state = {**onboarding(), **fields}
    _save_state({"onboarding": state})
    return state


def history_file() -> Path:
    """命令行输入历史；第一次用时把旧的 ~/.lev_history 搬过来。"""
    LEV_HOME.mkdir(parents=True, exist_ok=True)
    old = Path.home() / ".lev_history"
    if not HISTORY_FILE.exists() and old.exists():
        shutil.move(str(old), HISTORY_FILE)
    return HISTORY_FILE
