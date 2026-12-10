"""后台任务：把一件活交给一个后台智能体（和前台是同一种智能体）。

谁都能派：人在命令行用 `lev task`，智能体用工作流插件里的 task_start / task_wait / task_status / task_stop。
    ~/lev/tasks/<编号>.json        一个任务：要求、文件、状态（queued → running → done / failed / stopped）、结果、花费
    ~/lev/tasks/<编号>.log         后台智能体做了什么
    ~/lev/tasks/<编号>.done.json   它交付的东西（workflow_done / workflow_fail 写，后台进程结束时收进记录）
    ~/lev/tasks/<编号>.events.jsonl  它的每一步，发生时就追加（后台进程写，不是智能体写；网页实时看，见 Watch）
任务记录有自己的文件夹，不和工作流运行（~/lev/runs）放在一起：旧版本的开拍不读它，也就不会改坏它。
在哪做（where）：
- here：就在派活的人所在的项目里（一个项目里可以有好几个智能体）。deliver = video：做一条视频，导出到
  output/；deliver = part：给派活的人做一块（看素材的记录、片头动画、配乐……），文件放进 media/parts/<名字>/。
- new：开一个新项目（派的时候就建好，文件硬链接进 media/，项目里写 .lev/run.json 标记它）。
后台智能体靠进程里的 LEV_TASK_ID 认自己（插件也拿得到）：交付记在自己的任务里；剪辑工具默认用自己的版本
（lev/cut.py _latest）；它不能再派任务、不能跑工作流。
后台任务和工作流运行共用名额（workflows.take_slot）：同时跑几个看这台电脑的内存和核数（machine.max_agents），
其余排队（顺序不保证）。
对话里派的任务（task_start，by.tell）结束后告诉派它的那个项目的对话（take / notice，网页和命令行的对话每几秒查一次）：
这个项目派的都结束了才说一次，有失败的马上说。智能体正在干活就插进去，空着就开一轮，没人开着这个项目就等下次打开。
    ~/lev/tasks/<编号>.told        已经告诉过了（或者智能体用 task_wait / task_status 看到了它的结局），不再说
"""

import asyncio
import contextlib
import json
import os
import re
import secrets
import signal
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from . import machine, projects
from . import workflows as W
from .projects import LEV_HOME

FORMAT = "lev.task@1"
FORMAT_VERSION = 1
TASKS_DIR = LEV_HOME / "tasks"
DEFAULT_COST, MAX_COST = 2.0, 20.0
MAX_AT_ONCE = 10  # 一次最多派这么多
MAX_OPEN = 10  # 还没结束的（排队的 + 在跑的）最多这么多
ID = re.compile(r"\d{8}-\d{6}-[0-9a-f]{4}")
MAX_PARTS = 3  # 一个项目里同时最多几个做零件的助手
ENDED = ("done", "failed", "stopped")
TELL_EVERY = 5  # 对话每隔几秒看一次有没有派出去的任务结束了（take）
# marker in a new project's .lev/run.json (older code reads its outputs)
DELIVER = [{"name": "result", "kind": "file", "about": "the files you made, in output/"}]


class TaskError(ValueError):
    pass


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _file(tid: str) -> Path:
    if not ID.fullmatch(str(tid or "")):
        raise TaskError(f"No task {tid!r}.")
    return TASKS_DIR / f"{tid}.json"


def _version(rec: dict) -> int:
    m = re.fullmatch(r"lev\.task@(\d+)", str(rec.get("format") or ""))
    return int(m.group(1)) if m else 0


def _alive(pid) -> bool:
    try:
        os.kill(int(pid), 0)
    except (OSError, TypeError, ValueError):
        return False
    return True


def _close_project(rec: dict) -> None:
    """The task is over: its project is an ordinary project again (chat, edit; run.json says finished)."""
    work = Path((rec.get("project") or {}).get("path") or "/nonexistent")
    state = W._read(work / ".lev" / "run.json")  # noqa: SLF001
    if state and state.get("task") == rec["id"] and not state.get("finished"):
        W._write(work / ".lev" / "run.json", {**state, "finished": True})  # noqa: SLF001


def get(tid: str) -> dict:
    """一个任务的记录。进程已经没了还写着 queued / running 的（关机、被杀），改成失败。
    更新的开拍写的记录只读，不改。"""
    path = _file(tid)
    rec = W._read(path)  # noqa: SLF001
    if not rec:
        raise TaskError(f"No task {tid!r}.")
    if _version(rec) > FORMAT_VERSION:
        return rec
    if rec.get("status") in ("queued", "running"):
        never = not rec.get("pid") and time.time() - os.path.getmtime(path) > 600
        if never or (rec.get("pid") and not _alive(rec["pid"])):
            rec.update(status="failed", error="It stopped before finishing (the computer or 开拍 was restarted, "
                                              "or the task was killed).", finished=_now())
            W._write(path, rec)  # noqa: SLF001
            _close_project(rec)
    return rec


def all_tasks(last: int = 20) -> list[dict]:
    """最近的任务，新的在前。"""
    files = sorted(TASKS_DIR.glob("*.json"), key=lambda p: p.stem, reverse=True) if TASKS_DIR.is_dir() else []
    out = []
    for p in files:
        if len(out) >= max(1, last):
            break
        try:
            out.append(get(p.stem))
        except TaskError:
            pass
    return out


def is_task(key: str) -> bool:
    return bool(ID.fullmatch(str(key or ""))) and (TASKS_DIR / f"{key}.json").is_file()


def _open_count() -> int:
    if not TASKS_DIR.is_dir():
        return 0
    n = 0
    for p in TASKS_DIR.glob("*.json"):
        try:
            n += get(p.stem).get("status") in ("queued", "running")
        except TaskError:
            pass
    return n


def _title(brief: str, title) -> str:
    """The given title, or the brief's first line; links are taken out (a brief that starts "Remake https://…"
    was named after the link's letters)."""
    def clean(s: str) -> str:
        s = re.sub(r"[:：]?\s*(?:https?://|www\.)\S+", " ", s)  # the link, and a colon just before it
        s = re.sub(r"\s+", " ", re.sub(r'[\x00-\x1f<>:"/\\|?*`]', "", s))
        s = re.sub(r" (?=[（「『【《])", "", s)  # "视频 （YouTube…" → "视频（YouTube…"
        return s.strip(" .。:：,，;；-—()（）")
    t = clean(str(title or "")) or next((c for c in map(clean, brief.splitlines()) if c), "")
    return t[:40] or "Task"


def _check(item, base: Path | None, i: int) -> dict:
    if not isinstance(item, dict):
        raise TaskError(f"tasks[{i}] must be an object: {{brief, files, title, max_cost_usd}}.")
    brief = str(item.get("brief") or "").strip()
    if len(brief) < 10:
        raise TaskError(f"tasks[{i}].brief: say what to do, for an agent that has never seen this conversation.")
    if len(brief) > 20000:
        raise TaskError(f"tasks[{i}].brief: at most 20000 characters.")
    files = []
    raw = item.get("files") or []
    for f in [raw] if isinstance(raw, str) else raw if isinstance(raw, list) else []:
        p = W._find_file(str(f), base)  # noqa: SLF001
        if not p:
            raise TaskError(f"tasks[{i}].files: there is no file {f}.")
        files.append(str(p))
    try:
        cost = round(float(item.get("max_cost_usd") or DEFAULT_COST), 2)
    except (TypeError, ValueError):
        cost = -1.0
    if not 0.05 <= cost <= MAX_COST:
        raise TaskError(f"tasks[{i}].max_cost_usd: dollars, between 0.05 and {MAX_COST:g}.")
    where = item.get("where") or "here"
    if where not in ("here", "new"):
        raise TaskError(f'tasks[{i}].where: "here" (this project) or "new" (a new project).')
    deliver = item.get("deliver") or "video"
    if deliver not in ("video", "part"):
        raise TaskError(f'tasks[{i}].deliver: "video" (a finished video in output/) or "part" (files for you, in '
                        "media/parts/).")
    return {"brief": brief, "files": files, "title": _title(brief, item.get("title")), "max_cost_usd": cost,
            "where": where, "deliver": deliver if where == "here" else "video"}


def _new_project(title: str) -> dict:
    base = datetime.now().strftime("%Y%m%d-%H%M%S")
    pid, n = base, 2
    while True:
        try:
            projects.create_project(pid)  # 不「打开」：用户的「上次的项目」不变
            break
        except projects.ProjectError:
            pid, n = f"{base}-{n}", n + 1
    try:
        return projects.set_name(pid, title)
    except projects.ProjectError:
        return projects._info(projects.project_dir(pid))  # noqa: SLF001


def _slug(title: str) -> str:
    s = re.sub(r"[^\w一-鿿-]+", "-", title).strip("-")[:30]
    return s or "part"


def _media_rel(f: str, work: Path) -> str | None:
    """f as media/… when it is already a file in this project's media/ (no need to link it in again)."""
    try:
        return "media/" + Path(f).resolve().relative_to((work / "media").resolve()).as_posix()
    except ValueError:
        return None


def queue(items: list, by: dict, base: Path | None = None) -> list[dict]:
    """派一批任务（先全部检查，再一起建），记录写成 queued；还没开始跑：调 start() 起后台进程。
    by：谁派的 {"kind": "human" | "agent", "project": 派的人所在的项目 id, "tell"?: true（结束后告诉那个项目的对话，
    见 take）}。where = here 时 base 就是那个项目。"""
    if os.environ.get("LEV_TASK_ID"):
        raise TaskError("This is a background task: it can't start other tasks. Do the job yourself.")
    if not isinstance(items, list) or not items:
        raise TaskError("No tasks given.")
    if len(items) > MAX_AT_ONCE:
        raise TaskError(f"At most {MAX_AT_ONCE} tasks at once.")
    checked = [_check(x, base, i) for i, x in enumerate(items)]
    here = Path(base).resolve() if base else None
    if any(x["where"] == "here" for x in checked):
        if not here or not (here / ".lev" / "project.json").is_file() or by.get("kind") != "agent":
            raise TaskError('where "here" works from inside a project; use "new".')
        parts = sum(x["deliver"] == "part" for x in checked) + sum(
            1 for r in all_tasks(200) if r.get("status") in ("queued", "running") and r.get("deliver") == "part"
            and (r.get("project") or {}).get("path") == str(here))
        if parts > MAX_PARTS:
            raise TaskError(f"At most {MAX_PARTS} helpers making parts in one project at a time.")
    open_now = _open_count()
    if open_now + len(checked) > MAX_OPEN:
        raise TaskError(f"{open_now} tasks are still waiting or running; at most {MAX_OPEN} at a time. "
                        "Wait for some to finish (lev task) or stop some.")
    out = []
    for x in checked:
        tid = f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(2)}"
        if x["where"] == "here":
            info = projects._info(here)  # noqa: SLF001
            project = {"id": info["id"], "name": info["name"], "path": str(here)}
        else:
            project = _new_project(x["title"])
        work = Path(project["path"])
        media = [(_media_rel(f, work) if x["where"] == "here" else None) or W._copy_in(Path(f), work)  # noqa: SLF001
                 for f in x["files"]]
        lang = "zh" if re.search(r"[一-鿿]", x["brief"]) else "en"
        rec = {"format": FORMAT, "id": tid, "title": x["title"], "brief": x["brief"], "files": x["files"],
               "media": media, "lang": lang, "by": by, "where": x["where"], "deliver": x["deliver"],
               "status": "queued", "queued": _now(),
               "project": {"id": project["id"], "name": project["name"], "path": project["path"]},
               "max_cost_usd": x["max_cost_usd"], "cost_usd": 0.0, "log": str(TASKS_DIR / f"{tid}.log")}
        if x["deliver"] == "part":
            rec["parts_dir"] = f"media/parts/{_slug(x['title'])}-{tid[-4:]}"
            (work / rec["parts_dir"]).mkdir(parents=True, exist_ok=True)
        if x["where"] == "new":  # the new project knows it's a task from the start (not taken for an empty one)
            W._write(work / ".lev" / "run.json", {"id": tid, "task": tid, "outputs": DELIVER, "status": "queued"})  # noqa: SLF001
        W._write(_file(tid), rec)  # noqa: SLF001
        out.append(rec)
    return out


def _done_file(tid: str) -> Path:
    return _file(tid).with_name(f"{tid}.done.json")


def _events_file(tid: str) -> Path:
    return _file(tid).with_name(f"{tid}.events.jsonl")


def _stepper(tid: str):
    """Writes the agent's steps to the task's events file as they happen (see workflows.drive's on_step)."""
    path = _events_file(tid)

    def write(d: dict) -> None:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": round(time.time(), 2), **d}, ensure_ascii=False) + "\n")
    return write


def finish(tid: str, outputs, notes: str = "") -> dict:
    """workflow_done in a background task: check what it delivers, keep it for the task's record."""
    rec = get(tid)
    if _done_file(tid).is_file():
        raise TaskError("Already delivered: stop here.")
    work = Path(rec["project"]["path"]).resolve()
    v = (outputs or {}).get("result") if isinstance(outputs, dict) else outputs
    files = v if isinstance(v, list) else [v] if v else []
    where = work / (rec.get("parts_dir") or "output") if rec.get("deliver") == "part" else work / "output"
    got, errs = [], []
    for f in files:
        p = W._in(where, work, str(f)) or (W._in(work / "output", work, str(f)) if rec.get("deliver") == "part"  # noqa: SLF001
                                           else None)
        if p:
            got.append(p.relative_to(work).as_posix())
        else:
            errs.append(f"{f} is not a file in {where.relative_to(work).as_posix()}/.")
    if not got and not errs:
        errs.append(f'Nothing delivered: outputs={{"result": [files in {where.relative_to(work).as_posix()}/]}}.')
    if errs:
        raise TaskError("\n".join(errs))
    W._write(_done_file(tid), {"status": "done", "outputs": got, "notes": str(notes or "").strip()[:4000]})  # noqa: SLF001
    return rec


def fail(tid: str, reason: str) -> dict:
    """workflow_fail in a background task."""
    rec = get(tid)
    if _done_file(tid).is_file():
        raise TaskError("Already delivered: stop here.")
    W._write(_done_file(tid), {"status": "failed", "error": str(reason or "").strip()[:2000] or "No reason given."})  # noqa: SLF001
    return rec


async def wait(ids: list[str], seconds: float) -> list[dict]:
    """Wait until these tasks have ended, or seconds have passed; returns their records."""
    end = time.time() + max(1.0, seconds)
    while True:
        recs = [get(t) for t in ids]
        if all(r.get("status") not in ("queued", "running") for r in recs) or time.time() >= end:
            return recs
        await asyncio.sleep(3)


# ---------- telling the conversation that started them ----------

def _told(tid: str) -> Path:
    return _file(tid).with_name(f"{tid}.told")


def _tells(rec: dict) -> bool:
    return bool((rec.get("by") or {}).get("tell")) and rec.get("status") in ENDED


def mark_told(recs: list[dict], project: str) -> None:
    """The agent in this project saw how these ended (task_wait, task_status): nobody needs to tell it again.
    Tasks started from other projects still get told there."""
    for r in recs:
        if _tells(r) and (r.get("by") or {}).get("project") == project:
            with contextlib.suppress(OSError):
                _told(r["id"]).touch()


def take(project: str) -> tuple[list[dict], int]:
    """Tasks started from this project's conversation (by.tell) that ended and it wasn't told yet, once it is time
    to tell it: all of them ended, or one failed. They're marked told here, by whoever takes them first (two tabs
    or the web and the command line on one project: only one gets them). Returns (them, how many are still
    queued or running); ([], n) when there's nothing to tell now. Undo with untake if it can't be passed on."""
    mine = [r for r in all_tasks(200) if (r.get("by") or {}).get("tell") and (r.get("by") or {}).get("project") == project]
    left = sum(r.get("status") in ("queued", "running") for r in mine)
    ended = [r for r in mine if _tells(r) and not _told(r["id"]).exists()]
    if not ended or (left and not any(r.get("status") == "failed" for r in ended)):
        return [], left
    got = []
    for r in ended:
        try:
            os.close(os.open(_told(r["id"]), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except OSError:  # taken by another conversation just now (or can't be marked: then not now)
            continue
        got.append(r)
    return got, left


def untake(recs: list[dict]) -> None:
    """They weren't passed on after all (the turn ended or was stopped first): tell them next time."""
    for r in recs:
        with contextlib.suppress(OSError):
            _told(r["id"]).unlink()


def notice(recs: list[dict], left: int = 0, lang: str = "en") -> str:
    """开拍's message to the conversation that started these tasks, saying how they ended (agent.say(note=True)
    mid-turn, or the request of a turn of its own)."""
    zh = lang == "zh"
    out = [("（开拍发来的消息，不是用户说的：你派的后台任务结束了。看看它们做出了什么，接着做用户要的事，再简单告诉用户结果。）"
            if zh else "(From 开拍, not the user: background tasks you started have ended. Look at what they made, carry "
            "on with what the user asked for, and tell the user briefly how it went.)")]
    out += [line(r) + (f"\n  notes: {r['notes'][:600]}" if r.get("notes") else "") for r in recs]
    if any(r.get("status") != "done" for r in recs):
        out.append("没做完的：task_status 加它的编号能看到原因（日志的最后几行）；还需要、原因也解决了，再重新派。" if zh else
                   "The ones that didn't finish: task_status with the id shows why (the end of its log); start one "
                   "again only if it's still needed and the cause is dealt with.")
    if any(r.get("status") == "done" and r.get("deliver", "video") == "video" for r in recs):
        out.append("每条做好的视频，用用户的语言写发布文案（标题、一段简介、几个标签），存进 output/，文件名和视频一样、后缀 .md。"
                   if zh else "For each finished video, write its publishing copy in the user's language (a title, a "
                   "short description, a few tags) into output/ as a .md file with the same name as the video.")
    if left:
        out.append(f"还有 {left} 个在排队或在做，结束了会再告诉你。" if zh else
                   f"{left} more still waiting or running; you'll be told when they end.")
    return "\n".join(out)


def start(rec: dict) -> dict:
    """起后台进程（前面的跑完才开始；聊天结束、命令行退出、更新服务都不影响）。"""
    pid, unit = W.launch(["task", "--run", rec["id"]], TASKS_DIR / f"{rec['id']}.log", f"lev-task-{rec['id']}")
    cur = W._read(_file(rec["id"])) or rec  # noqa: SLF001
    if cur.get("status") == "queued" and not cur.get("pid"):  # the worker may already have written its own
        cur.update(pid=pid, unit=unit)
        W._write(_file(rec["id"]), cur)  # noqa: SLF001
    return cur


_HERE = {
    ("en", "video"): """You work in the same project as the agent that asked, and other agents may be working here \
at the same time: use the files you need, but don't change or delete files you didn't make. Your cut versions are \
yours: cut_read / cut_edit / cut_export without a version use your own latest. Export your video with cut_export (into \
output/), and deliver it. Don't write publishing copy (the agent that asked does).""",
    ("zh", "video"): """你和派活的智能体在同一个项目里，别的智能体也可能同时在这里干活：需要的文件尽管用，但不要改\
或删不是你做的文件。你的剪辑版本是你自己的：cut_read / cut_edit / cut_export 不写版本号时，用的是你自己最新的那版。视频用 \
cut_export 导出（放进 output/），再交付。不用写发布文案（派活的智能体会写）。""",
    ("en", "part"): """You make one part for the agent that asked; it is making the video in this project and will \
use what you make. Other agents may be working here at the same time: don't change or delete files you didn't make, \
don't make cut versions or export videos unless the task says so. Put every file you make in {parts}/ (a list of \
moments goes in a .md file there, with times as seconds in the source file), and deliver those files.""",
    ("zh", "part"): """你给派活的智能体做一块零件；它在这个项目里做视频，会用你做的东西。别的智能体也可能同时在这里\
干活：不要改或删不是你做的文件；除非任务里说了，不要做剪辑版本、不要导出视频。你做的每个文件都放进 {parts}/（挑出\
的镜头、时间点写成那里的一个 .md 文件，时间写成原素材里的第几秒），然后交付这些文件。""",
}

_REQUEST = {
    "en": """This is a background task. Nobody is watching and nobody can answer questions, so don't ask any: \
decide yourself, and say in the notes what you chose.

Asked by: {by}
Task:
{brief}

Files for it (already in media/): {files}
{here}
When it's done, put the results in {where}/ (videos with cut_export; a text result as a .md file) and call \
workflow_done with outputs={{"result": [the files in {where}/]}} and notes: what you made and the choices you made. \
If it can't be done (a file is unusable, a tool keeps failing), call workflow_fail with what's wrong. \
Spending limit: ${cost:g}. You can't start other tasks from here.""",
    "zh": """这是一个后台任务。没人在看，也没人能回答问题，所以不要提问：自己拿主意，把你做的决定写在 notes 里。

派活的：{by}
任务：
{brief}

要用的文件（已经放在 media/ 里）：{files}
{here}
做好后，把结果放进 {where}/（视频用 cut_export 导出；文字结果写成 .md 文件），然后调用 workflow_done：\
outputs={{"result": [{where}/ 里的文件]}}，notes 写你做了什么、做了哪些决定。如果做不成（文件不能用、工具一直出错），\
调用 workflow_fail 说明原因。最多花 ${cost:g}。这里不能再派别的任务。""",
}


def _request(rec: dict) -> str:
    zh = rec.get("lang") == "zh"
    by = rec.get("by") or {}
    if by.get("kind") == "agent":
        who = (f"另一个智能体（在项目 {by.get('project')} 里）" if zh else f"another agent (in project {by.get('project')})")
    else:
        who = "用户" if zh else "the user"
    files = ", ".join(rec.get("media") or []) or ("（没有）" if zh else "(none)")
    lang = "zh" if zh else "en"
    here = ""
    if rec.get("where") == "here":
        here = "\n" + _HERE[(lang, rec.get("deliver") or "video")].format(parts=rec.get("parts_dir") or "") + "\n"
    where = rec.get("parts_dir") or "output" if rec.get("deliver") == "part" else "output"
    return _REQUEST[lang].format(by=who, brief=rec["brief"], files=files, cost=rec["max_cost_usd"], here=here,
                                 where=where)


async def execute(tid: str, log=None) -> dict:
    """后台进程（lev task --run ID）：等名额，然后让智能体做。返回结束时的记录。"""
    log = log or (lambda s: print(s, file=sys.stderr, flush=True))
    rec = get(tid)
    if _version(rec) > FORMAT_VERSION:
        raise TaskError(f"Task {tid} was made by a newer version of 开拍.")
    if rec.get("status") != "queued":
        raise TaskError(f"Task {tid} is {rec.get('status')}, not queued.")
    os.environ["LEV_TASK_ID"] = tid  # its agent (and the agent's shell commands) can't start other tasks
    rec = W._read(_file(tid)) or rec  # noqa: SLF001
    rec["pid"] = os.getpid()
    try:  # started in its own systemd scope (inside lev-web): stop() stops the whole scope
        if f"lev-task-{tid}.scope" in Path("/proc/self/cgroup").read_text(encoding="utf-8"):
            rec["unit"] = f"lev-task-{tid}"
    except OSError:
        pass
    W._write(_file(tid), rec)  # noqa: SLF001
    me = asyncio.current_task()
    if os.name != "nt" and me:  # `lev task ID --stop` / systemctl stop: stop the agent cleanly, then record it
        asyncio.get_running_loop().add_signal_handler(signal.SIGTERM, me.cancel)
    t0 = None
    slot = None
    try:
        try:
            slot = await W.wait_slot(log, "Waiting for a free slot (this computer runs "
                                     f"{machine.max_agents()} agents at a time)…",  # shared with workflow runs
                                     again=["task", "--run", tid])
            rec = W._read(_file(tid)) or rec  # noqa: SLF001
            rec.update(status="running", started=_now())
            W._write(_file(tid), rec)  # noqa: SLF001
            t0 = time.time()
            await _run(rec, log)
        except asyncio.CancelledError:
            rec.update(status="stopped", error=rec.get("error") or "Stopped.")
        except Exception as e:  # noqa: BLE001  记下来，别让记录停在 running
            rec.update(status="failed", error=f"{type(e).__name__}: {e}"[-500:])
        rec.update(finished=_now())
        if t0:
            rec["seconds"] = round(time.time() - t0, 1)
        _close_project(rec)
        W._write(_file(tid), rec)  # noqa: SLF001
    finally:
        if slot:
            slot.close()
    log(f"Task {tid}: {rec['status']}" + (f" ({rec['error']})" if rec.get("error") else ""))
    return rec


async def _run(rec: dict, log) -> None:
    from . import media_index

    work = Path(rec["project"]["path"])
    if rec.get("where", "new") == "new":
        state = W._read(work / ".lev" / "run.json") or {"id": rec["id"], "task": rec["id"], "outputs": DELIVER}  # noqa: SLF001
        W._write(work / ".lev" / "run.json", {**state, "status": "running"})  # noqa: SLF001
    log(f"Project {rec['project']['name']}: {work}")
    step = _stepper(rec["id"])
    step({"k": "phase", "phase": "media"})
    await asyncio.to_thread(media_index.sync, work, rec["lang"], None)  # 和平常一样，先看一遍素材
    step({"k": "phase", "phase": "agent"})
    seen = W.describe_cost(work) if rec.get("where", "new") == "new" else 0.0  # a shared project's media was paid for
    cost = 0.0
    try:
        meta = {"task": rec["id"], "title": rec.get("title"), "by": rec.get("by"), "deliver": rec.get("deliver")}
        cost, end, said = await W.drive(work, _request(rec), rec["lang"], max(0.05, rec["max_cost_usd"] - seen), log,
                                        meta, step)
    finally:
        rec["cost_usd"] = round(seen + cost, 4)
    state = W._read(_done_file(rec["id"])) or {}  # noqa: SLF001
    if state.get("status") == "done":
        rec.update(status="done", outputs=[str(work / f) for f in state.get("outputs") or []],
                   notes=state.get("notes") or "")
    elif state.get("status") == "failed":
        rec.update(status="failed", error=state.get("error") or "")
    elif end is not None and "budget" in str(end.data.get("subtype") or ""):
        rec.update(status="failed", error=f"It reached the spending limit (${rec['max_cost_usd']:g}) before finishing.")
    else:
        rec.update(status="failed", error="The agent stopped without delivering."
                   + (f" Its last words: {said[-300:]}" if said else ""))


def stop(tid: str) -> dict:
    """停掉一个排队或在跑的任务（连同它的智能体和插件），记成 stopped。"""
    if os.environ.get("LEV_TASK_ID"):
        raise TaskError("This is a background task: it can't stop tasks.")
    rec = get(tid)
    if _version(rec) > FORMAT_VERSION:
        raise TaskError(f"Task {tid} was made by a newer version of 开拍; update 开拍 to stop it.")
    if rec.get("status") not in ("queued", "running"):
        raise TaskError(f"Task {tid} is already {rec.get('status')}.")
    pid, unit = rec.get("pid"), rec.get("unit")
    if unit and shutil.which("systemctl"):
        try:  # the whole scope: the worker, its agent, plugins, ffmpeg
            subprocess.run(["systemctl", "stop", f"{unit}.scope"], capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            pass
    if pid and _alive(pid):
        try:
            if os.name == "nt":
                os.kill(int(pid), signal.SIGTERM)
            else:
                os.killpg(int(pid), signal.SIGTERM)  # its own process group (started in a new session)
        except (OSError, ValueError):
            pass
        for _ in range(30):  # it stops its agent and records "stopped" itself
            if not _alive(pid):
                break
            time.sleep(0.5)
        else:
            try:
                os.killpg(int(pid), signal.SIGKILL) if os.name != "nt" else None
            except (OSError, ValueError):
                pass
    rec = W._read(_file(tid)) or rec  # noqa: SLF001
    if rec.get("status") in ("queued", "running"):
        rec.update(status="stopped", error=rec.get("error") or "Stopped.", finished=_now())
        W._write(_file(tid), rec)  # noqa: SLF001
        _close_project(rec)
    return rec


def line(rec: dict) -> str:
    """One line for lists: id · status · cost · title · results or error."""
    s = f"{rec['id']} · {rec.get('status')} · ${rec.get('cost_usd') or 0:.2f} · {rec.get('title')}"
    if rec.get("status") == "done":
        s += " · " + (", ".join(rec.get("outputs") or []) or "(no files)")
    elif rec.get("error"):
        s += " · " + rec["error"][:160]
    return s


def detail(rec: dict, log_lines: int = 15) -> str:
    """A task in full, for people and agents: what was asked, where, what came out, the end of its log."""
    out = [line(rec),
           f"project: {(rec.get('project') or {}).get('name')} ({(rec.get('project') or {}).get('path')})",
           f"asked by: {(rec.get('by') or {}).get('kind')}" + (f" in project {rec['by']['project']}"
                                                              if (rec.get("by") or {}).get("project") else ""),
           ("works in: " + ("the project of the agent that asked" if rec.get("where") == "here" else "a new project")
            + ("; makes a part for it, in " + rec["parts_dir"] if rec.get("deliver") == "part" else "; makes a video")),
           f"spending limit: ${rec.get('max_cost_usd'):g}; queued {rec.get('queued')}"
           + (f", started {rec['started']}" if rec.get("started") else "")
           + (f", finished {rec['finished']}" if rec.get("finished") else ""),
           "brief: " + rec.get("brief", "")[:1500]]
    if rec.get("outputs"):
        out.append("results: " + ", ".join(rec["outputs"]))
    if rec.get("notes"):
        out.append("notes: " + rec["notes"])
    if rec.get("error") and rec.get("status") != "done":
        out.append("error: " + rec["error"])
    if rec.get("status") in ("running", "failed", "stopped") and log_lines:
        try:
            tail = Path(rec.get("log") or "").read_text(encoding="utf-8", errors="replace").splitlines()[-log_lines:]
        except OSError:
            tail = []
        if tail:
            out.append("end of the log:\n" + "\n".join("  " + s[:300] for s in tail))
    return "\n".join(out)


# ---------- watching live (the web's canvas and desk) ----------

_PUBLIC = ("id", "title", "brief", "status", "where", "deliver", "parts_dir", "by", "lang", "media", "queued", "started",
           "finished", "seconds", "cost_usd", "max_cost_usd", "notes", "error")


def _parts(rec: dict) -> list[dict]:
    """Files in a part-making task's folder so far (name relative to the project, mtime)."""
    if not rec.get("parts_dir"):
        return []
    work = Path((rec.get("project") or {}).get("path") or "/nonexistent")
    d = work / rec["parts_dir"]
    try:
        return sorted(({"path": f"{rec['parts_dir']}/{e.name}", "mtime": e.stat().st_mtime} for e in os.scandir(d)
                       if e.is_file() and not e.name.startswith(".")), key=lambda x: x["mtime"])
    except OSError:
        return []


def public(rec: dict) -> dict:
    """What the web may see of a task: no process ids or log paths; results relative to its project."""
    out = {k: rec[k] for k in _PUBLIC if k in rec}
    pr = rec.get("project") or {}
    out["project"] = {"id": pr.get("id"), "name": pr.get("name")}
    out["brief"] = str(out.get("brief") or "")[:3000]
    work = Path(pr.get("path") or "/nonexistent")
    rel = []
    for o in rec.get("outputs") or []:
        try:
            rel.append(Path(o).relative_to(work).as_posix())
        except ValueError:
            rel.append(str(o))
    out["outputs"] = rel
    out["files"] = _parts(rec)
    for k in ("queued", "started", "finished"):  # as seconds since 1970 too: the browser may be in another time zone
        try:
            out[k + "_t"] = datetime.fromisoformat(str(rec[k])).timestamp()
        except (KeyError, ValueError):
            pass
    return out


def _squeeze(evs: list[dict]) -> list[dict]:
    """Drop the "saying" snapshots a later say or saying replaced (they are only for watching it being written)."""
    keep = []
    for i, e in enumerate(evs):
        if e.get("k") == "saying" and any(x.get("k") in ("say", "saying") for x in evs[i + 1:i + 400]):
            continue
        keep.append(e)
    return keep


class Watch:
    """Follows the tasks of one project (working in it or started from it) for a live view: snapshot() once, then
    poll() often; each returns [("task", public record) | ("ev", {"task", "ev"})]. Reads files only."""

    def __init__(self, project_id: str):
        self.pid = project_id
        self.seen: dict[str, int] = {}  # tid -> record mtime_ns last sent
        self.mine: dict[str, bool] = {}  # tid -> about this project?
        self.offsets: dict[str, int] = {}  # tid -> bytes of its events file already sent
        self.parts: dict[str, tuple] = {}  # tid -> files in its parts folder last sent
        self.recs: dict[str, dict] = {}
        self.checked = 0.0

    def _about(self, rec: dict) -> bool:
        return self.pid in ((rec.get("project") or {}).get("id"), (rec.get("by") or {}).get("project"))

    def _scan(self) -> list[tuple]:
        out = []
        if not TASKS_DIR.is_dir():
            return out
        for e in os.scandir(TASKS_DIR):
            tid = e.name[:-5] if e.name.endswith(".json") else ""
            if not ID.fullmatch(tid) or self.mine.get(tid) is False:
                continue
            try:
                m = e.stat().st_mtime_ns
            except OSError:
                continue
            if self.seen.get(tid) == m:
                continue
            rec = W._read(Path(e.path))  # noqa: SLF001
            if not rec:
                continue
            self.seen[tid] = m
            if tid not in self.mine:
                self.mine[tid] = self._about(rec)
                if not self.mine[tid]:
                    continue
            self.recs[tid] = rec
            out.append(("task", public(rec)))
        # now and then: a worker that died (shut down, killed) is recorded as failed (get does that)
        if time.time() - self.checked > 10:
            self.checked = time.time()
            for tid, rec in list(self.recs.items()):
                if rec.get("status") in ("queued", "running"):
                    try:
                        get(tid)
                    except TaskError:
                        pass
        # a helper's parts appear as it makes them
        for tid, rec in self.recs.items():
            if rec.get("parts_dir") and rec.get("status") in ("queued", "running"):
                files = _parts(rec)
                sig = tuple((f["path"], f["mtime"]) for f in files)
                if self.parts.get(tid, ()) != sig:
                    self.parts[tid] = sig
                    if not any(x[0] == "task" and x[1]["id"] == tid for x in out):
                        out.append(("task", public(rec)))
        return out

    def _events(self, tid: str) -> list[dict]:
        path = _events_file(tid)
        off = self.offsets.get(tid, 0)
        try:
            size = path.stat().st_size
            if size <= off:
                return []
            with open(path, "rb") as f:
                f.seek(off)
                data = f.read(min(size - off, 4_000_000))
        except OSError:
            return []
        end = data.rfind(b"\n")
        if end < 0:
            return []
        self.offsets[tid] = off + end + 1
        out = []
        for line in data[:end].splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if isinstance(d, dict):
                out.append(d)
        return out

    def snapshot(self) -> dict:
        tasks = [x[1] for x in self._scan()]
        events = {t["id"]: _squeeze(self._events(t["id"]))[-500:] for t in tasks}
        return {"tasks": sorted(tasks, key=lambda t: t["id"]), "events": events,
                "slots": machine.max_agents()}  # how many work at once on this computer (the rest wait)

    def poll(self) -> list[tuple]:
        out = self._scan()
        for tid in self.recs:
            for ev in self._events(tid):
                out.append(("ev", {"task": tid, "ev": ev}))
        return out


def to_json(rec: dict) -> str:
    return json.dumps(rec, ensure_ascii=False, indent=1)
