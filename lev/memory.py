"""长期记忆：用户让开拍记住的话（偏好、固定要求、常用信息），以后每个项目、每次对话都带着。

只在用户提到时才保存（「记住……」「以后都……」）：智能体不自己往里写。保存用记忆插件（lev/plugins/memory/）的
memory_save，或者 `lev memory add`；用户也可以直接改文件。
    ~/lev/memory/<名字>.md    一条记忆一个文件，里面就是那段话（纯文字 / Markdown，没有文件头）；名字是简短的
                              标题（中文、英文都行），改名、删文件、用任何编辑器改内容都可以
每次对话开始时，所有记忆写进系统提示词（prompt()，两套内核共用 lev/core/claude_sdk.py 的 system_prompt）；
太长的只放开头，其余让智能体用 memory_list 读。对话中途新存的，下一次对话才进系统提示词（这次对话里它本来就知道）。
"""

import re
from datetime import datetime
from pathlib import Path

from .projects import LEV_HOME

DIR = LEV_HOME / "memory"
MAX_TEXT = 4000  # 一条记忆最多这么长（字符）
PROMPT_EACH = 600  # 系统提示词里每条最多放这么长
PROMPT_TOTAL = 6000  # 系统提示词里所有记忆加起来最多这么长
_BAD = re.compile(r"[\\/:*?\"<>|\x00-\x1f]+")  # 文件名里不能有的字符


class MemoryError_(ValueError):
    pass


def name_of(text: str) -> str:
    """A file name for a memory: what is given, without characters a file name can't have, at most 40."""
    s = re.sub(r"\s+", " ", _BAD.sub(" ", str(text or ""))).strip(" .")[:40].strip(" .")
    return s


def _path(name: str) -> Path:
    n = name_of(name.removesuffix(".md"))
    if not n:
        raise MemoryError_("A memory needs a name.")
    return DIR / f"{n}.md"


def entries() -> list[dict]:
    """Every memory, oldest first: [{"name", "text", "updated", "path"}]. Empty files are skipped."""
    out = []
    for p in sorted(DIR.glob("*.md"), key=lambda p: (p.stat().st_mtime, p.name)) if DIR.is_dir() else []:
        try:
            text = p.read_text(encoding="utf-8", errors="replace").strip()
            when = datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")
        except OSError:
            continue
        if text:
            out.append({"name": p.stem, "text": text, "updated": when, "path": str(p)})
    return out


def find(name: str) -> dict | None:
    """The memory with this name (case and a trailing .md don't matter)."""
    want = name_of(str(name or "").removesuffix(".md")).lower()
    return next((e for e in entries() if e["name"].lower() == want), None)


def save(text: str, name: str = "") -> tuple[dict, bool]:
    """Keep a memory; the same name replaces the old one. Without a name, the first line names it.
    Returns (the memory, new?)."""
    text = str(text or "").strip()
    if not text:
        raise MemoryError_("There is nothing to remember: the text is empty.")
    if len(text) > MAX_TEXT:
        raise MemoryError_(f"Too long for one memory ({len(text)} characters, at most {MAX_TEXT}): keep the point, "
                           f"or split it into several.")
    name = name_of(name) or name_of(text.splitlines()[0].lstrip("#-* "))
    old = find(name)
    path = Path(old["path"]) if old else _path(name)
    DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text + "\n", encoding="utf-8")
    tmp.replace(path)
    return find(path.stem) or {"name": path.stem, "text": text, "updated": "", "path": str(path)}, old is None


def remove(name: str) -> dict:
    """Forget a memory (the file is deleted)."""
    e = find(name)
    if not e:
        raise MemoryError_(f"No memory named {name!r}. There are: " + (", ".join(x["name"] for x in entries()) or "none"))
    Path(e["path"]).unlink(missing_ok=True)
    return e


def prompt(lang: str = "en") -> str:
    """The memories as a part of the system prompt ("" when there are none)."""
    es = entries()
    if not es:
        return ""
    lines, used, left_out = [], 0, 0
    for e in es:
        text = e["text"] if len(e["text"]) <= PROMPT_EACH else e["text"][:PROMPT_EACH].rstrip() + " …"
        if used + len(text) > PROMPT_TOTAL:
            left_out += 1
            continue
        used += len(text)
        cut = len(text) < len(e["text"])
        lines.append(f"- [{e['name']}]" + (" (cut short)" if cut else "") + " " + text.replace("\n", "\n  "))
    if lang == "zh":
        head = ("# 用户让你记住的事\n下面是用户以前让你记住的（长期记忆，每个项目都适用；用户可以自己查看和修改这些"
                "记忆）。照着做，不用再问；和用户这次说的冲突时，以这次说的为准。")
        more = f"\n（还有 {left_out} 条没列出、有的只列了开头：需要时用 memory_list 读全。）" if left_out or "(cut short)" in "".join(lines) else ""
    else:
        head = ("# What the user asked you to remember\nThe user told you to remember these earlier (long-term memory, "
                "for every project; the user can read and change them). Follow them without "
                "asking again; when they conflict with what the user says now, what the user says now wins.")
        more = (f"\n({left_out} more not listed, and some are cut short: read them in full with memory_list when you "
                f"need them.)") if left_out or "(cut short)" in "".join(lines) else ""
    return head + "\n" + "\n".join(lines) + more + "\n"
