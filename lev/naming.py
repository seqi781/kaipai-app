"""自动给项目起名、分类（命令行和网页共用）。

1. 临时名字和分类：新项目用启动时间命名（如 20261207-153012）。用户发出第一句话时，马上先用这句话
   当名字（first_words，模型起名失败也不会留着时间名字），同时用一次便宜的模型调用（core.name_project）
   根据这句话和素材文件名起一个短名字、选一个分类。
   看不出内容（比如只说了「你好」）就等下一句，每个连接最多试 MAX_TRIES 次。
2. 最终名字：剪辑智能体按系统提示词给成片起名（output/<片名>.mp4）。每轮结束后调用
   name_from_output()，项目名改成最新成片的片名（去掉 v2 这类版本号）。
名字和分类都写在 .lev/project.json 里。
"""

import re
from pathlib import Path

from . import projects
from .core import name_project

MAX_TRIES = 3


def first_words(project: dict, request: str) -> dict | None:
    """还是时间名字的项目，先拿用户第一句话（第一行）当临时名字；不用改就返回 None。"""
    if not projects.is_unnamed(project) or project.get("provisional"):
        return None
    line = next((x.strip() for x in request.splitlines() if x.strip()), "")
    try:
        return projects.set_name(project["id"], line, provisional=True)
    except (projects.ProjectError, OSError):
        return None


class AutoNamer:
    def __init__(self) -> None:
        self.tries = 0

    def reset(self) -> None:  # switched to another project
        self.tries = 0

    def wanted(self, project: dict) -> bool:
        return projects.is_unnamed(project) and self.tries < MAX_TRIES

    async def run(self, project: dict, request: str, lang: str) -> tuple[dict | None, float]:
        """Returns (updated project info or None, cost in USD)."""
        self.tries += 1
        media = Path(project["path"]) / "media"
        files = sorted(p.name for p in media.iterdir() if p.is_file() and not p.name.startswith(".")) \
            if media.is_dir() else []
        try:
            r = await name_project(request, files, lang)
        except Exception:
            return None, 0.0
        cost = r.get("cost_usd") or 0.0
        if not r["name"] or not projects.exists(project["id"]):
            return None, cost
        current = projects.find_project(project["id"])
        # a finished video may have named the project meanwhile: then only take the category
        name = r["name"] if projects.is_unnamed(current) else None
        try:
            info = projects.set_name(project["id"], name, r["category"])
        except projects.ProjectError:
            return None, cost
        self.tries = MAX_TRIES  # done
        return info, cost


VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
# 没意义的成片文件名（不拿来当项目名）：output、final_2、trimmed、IMG_2231、纯数字……
_GENERIC = re.compile(r"(out(put)?|final|result|video|edit(ed)?|trim(med)?|cut|test|tmp|temp|merged|render(ed)?"
                      r"|img|dsc|mvi|vid|pxl)?[\W_]*\d*", re.I)
_VERSION = re.compile(r"[\s_\-]*(v|ver|version|版本?)\s*\d+$|\s*\(\d+\)$|[\s_\-]+\d{1,2}$", re.I)


def title_from_file(name: str) -> str:
    """'海边日落 v2.mp4' -> '海边日落'；'Beach_Sunset.mp4' -> 'Beach Sunset'；'output.mp4' -> ''。"""
    stem = _VERSION.sub("", Path(name).stem).replace("_", " ").strip(" -")
    return "" if _GENERIC.fullmatch(stem) else stem


def name_from_output(project: dict) -> dict | None:
    """项目名改成最新成片的片名；没有可用的片名、或者名字没变就返回 None。"""
    out = Path(project["path"]) / "output"
    videos = [p for p in out.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS
              and not p.name.startswith(".")] if out.is_dir() else []
    if not videos:
        return None
    title = title_from_file(max(videos, key=lambda p: p.stat().st_mtime).name)
    if not title or title == project["name"]:
        return None
    try:
        return projects.set_name(project["id"], title)
    except projects.ProjectError:
        return None

