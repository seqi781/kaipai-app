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
派活的规矩：
- 验收标准（accept）：派的时候写几条能查的话；干活的交付前逐条自查，workflow_done 的 checks 每条写查没查过、怎么查的。
- 验收：派活的对照着查，通过（accept_result，记下来）或带着意见退回（send_back：同一个任务在原地再做一轮，新一轮的
  智能体知道上次交了什么、为什么退回；记录的 returns 留下每次退回的意见和当时交的东西；最多退回 MAX_RETURNS 次）。
- 反问：对话里派的任务（by.tell），干活的拿不准、自己又定不了时用 task_ask 问派活的，问题和结束消息走同一条路
  （take / notice，马上说），派活的用 task_answer 回答；最多等 ASK_WAIT 秒，没等到就自己拿主意。
    ~/lev/tasks/<编号>.asks.json   问题和回答；<编号>.ask<n>.told：第 n 个问题已经转告过了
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

from . import locks, machine, projects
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
MAX_ACCEPT, MAX_RULE = 8, 300  # 验收标准最多几条、每条多长
MAX_RETURNS = 3  # 一个任务最多退回几次
MAX_ASKS = 5  # 一个任务最多反问几次（几轮加起来）
ASK_WAIT = 300  # 反问最多等几秒，没等到就自己拿主意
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
            "where": where, "deliver": deliver if where == "here" else "video",
            "accept": criteria(item.get("accept"), f"tasks[{i}].accept")}


def criteria(raw, what: str = "accept") -> list[str]:
    """Acceptance criteria: what the result must meet, each one a short sentence the helper and whoever asked can
    check ("3 seconds or shorter", "the logo is never cut off")."""
    items = [raw] if isinstance(raw, str) else raw if isinstance(raw, list) else [] if raw is None else None
    if items is None:
        raise TaskError(f"{what}: a list of short sentences, each one thing the result must meet.")
    out: list[str] = []
    for x in items:
        s = " ".join(str(x if x is not None else "").split())
        if not s:
            continue
        if len(s) > MAX_RULE:
            raise TaskError(f"{what}: at most {MAX_RULE} characters each (one thing to check per item).")
        if s.casefold() not in (o.casefold() for o in out):
            out.append(s)
    if len(out) > MAX_ACCEPT:
        raise TaskError(f"{what}: at most {MAX_ACCEPT}; keep the ones that matter most.")
    return out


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
        if x["accept"]:
            rec["accept"] = x["accept"]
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


def _checks(raw, accept: list[str]) -> list[dict]:
    """The helper's own check of its result against each acceptance criterion, in order: [{ok, how}]."""
    want = "\n".join(f"{i}. {a}" for i, a in enumerate(accept, 1))
    if isinstance(raw, dict):
        raw = [raw]
    if not isinstance(raw, list) or len(raw) != len(accept):
        raise TaskError(f"This task has {len(accept)} acceptance criteria. Check your result against each one, then "
                        'give checks: one {"ok": true or false, "how": how you checked it and what you found} per '
                        f"criterion, in this order:\n{want}")
    out = []
    for i, c in enumerate(raw):
        ok = c.get("ok") if isinstance(c, dict) else None
        if isinstance(ok, str) and ok.strip().lower() in ("true", "false", "yes", "no"):
            ok = ok.strip().lower() in ("true", "yes")
        how = " ".join(str((c or {}).get("how") or "").split()) if isinstance(c, dict) else ""
        if not isinstance(ok, bool) or len(how) < 3:
            raise TaskError(f'checks[{i}]: {{"ok": true or false, "how": how you checked "{accept[i]}" and what you '
                            "found}.")
        out.append({"ok": ok, "how": how[:400]})
    return out


def finish(tid: str, outputs, notes: str = "", checks=None) -> dict:
    """workflow_done in a background task: check what it delivers, keep it for the task's record. A task with
    acceptance criteria also needs the helper's own check of each (checks)."""
    rec = get(tid)
    if _done_file(tid).is_file():
        raise TaskError("Already delivered: stop here.")
    checked = _checks(checks, rec["accept"]) if rec.get("accept") else []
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
    W._write(_done_file(tid), {"status": "done", "outputs": got, "notes": str(notes or "").strip()[:4000],  # noqa: SLF001
                               **({"checks": checked} if checked else {})})
    return rec


def fail(tid: str, reason: str) -> dict:
    """workflow_fail in a background task."""
    rec = get(tid)
    if _done_file(tid).is_file():
        raise TaskError("Already delivered: stop here.")
    W._write(_done_file(tid), {"status": "failed", "error": str(reason or "").strip()[:2000] or "No reason given."})  # noqa: SLF001
    return rec


# ---------- the rules of handing out work: accept it, send it back, ask back ----------

def _mine(tid: str, what: str) -> dict:
    """A task whose record this 开拍 may change (not a newer one's), from outside the task itself."""
    if os.environ.get("LEV_TASK_ID"):
        raise TaskError(f"This is a background task: it can't {what} tasks.")
    rec = get(tid)
    if _version(rec) > FORMAT_VERSION:
        raise TaskError(f"Task {tid} was made by a newer version of 开拍; update 开拍 to {what} it.")
    return rec


def accept_result(tid: str, note: str = "", by: str = "agent") -> dict:
    """Whoever asked checked the result and takes it: recorded with the task (rounds and reasons stay too)."""
    rec = _mine(tid, "accept")
    if rec.get("status") != "done":
        raise TaskError(f"Task {tid} is {rec.get('status')}: only a delivered result can be accepted.")
    note = str(note or "").strip()
    rec["accepted"] = {"at": _now(), "by": by, **({"note": note[:1000]} if note else {})}
    W._write(_file(tid), rec)  # noqa: SLF001
    return rec


def send_back(tid: str, feedback: str, max_cost_usd=None, by: str = "agent") -> dict:
    """Whoever asked checked the result and it misses something: the task goes back to work in the same place
    (a new round: its agent is told what it delivered and what to fix). Also for a task that failed, once the cause
    is dealt with. What it delivered and the feedback are kept in returns. Returns the record, queued again:
    start() it."""
    rec = _mine(tid, "send back")
    if rec.get("status") not in ("done", "failed"):
        raise TaskError(f"Task {tid} is {rec.get('status')}: only a task that delivered (or failed) can be sent back"
                        + (": wait for it to end." if rec.get("status") in ("queued", "running") else "."))
    text = str(feedback or "").strip()
    if len(text) < 5:
        raise TaskError("feedback: what's wrong and what to do, for an agent that only knows its brief.")
    past = list(rec.get("returns") or [])
    if len(past) >= MAX_RETURNS:
        raise TaskError(f"Task {tid} has been sent back {len(past)} times already: finish it yourself, or start a "
                        "new task with a clearer brief.")
    try:
        cost = round(float(max_cost_usd or rec.get("max_cost_usd") or DEFAULT_COST), 2)
    except (TypeError, ValueError):
        cost = -1.0
    if not 0.05 <= cost <= MAX_COST:
        raise TaskError(f"max_cost_usd: dollars for the new round, between 0.05 and {MAX_COST:g}.")
    if _open_count() >= MAX_OPEN:
        raise TaskError(f"{MAX_OPEN} tasks are waiting or running already; send it back when some have ended.")
    work = Path((rec.get("project") or {}).get("path") or "/nonexistent")
    if not (work / ".lev" / "project.json").is_file():
        raise TaskError(f"Task {tid}'s project is gone: start a new task instead.")
    if rec.get("deliver") == "part" and sum(
            1 for r in all_tasks(200) if r.get("status") in ("queued", "running") and r.get("deliver") == "part"
            and (r.get("project") or {}).get("path") == str(work)) >= MAX_PARTS:
        raise TaskError(f"At most {MAX_PARTS} helpers making parts in one project at a time: send it back when one "
                        "has ended.")
    past.append({"at": _now(), "by": by, "feedback": text[:4000], "status": rec.get("status"),
                 "outputs": rec.get("outputs") or [], "notes": rec.get("notes") or "",
                 "checks": rec.get("checks") or [], "error": rec.get("error") or "",
                 "cost_usd": rec.get("cost_usd") or 0})
    for k in ("started", "finished", "seconds", "outputs", "notes", "checks", "error", "pid", "unit", "accepted"):
        rec.pop(k, None)
    rec.update(status="queued", queued=_now(), returns=past, max_cost_usd=cost)
    for f in (_done_file(tid), _told(tid)):
        with contextlib.suppress(OSError):
            f.unlink()
    if rec.get("where") == "new":  # its project is a task's again until this round ends
        state = W._read(work / ".lev" / "run.json") or {"id": tid, "task": tid, "outputs": DELIVER}  # noqa: SLF001
        W._write(work / ".lev" / "run.json", {**state, "status": "queued", "finished": False})  # noqa: SLF001
    W._write(_file(tid), rec)  # noqa: SLF001
    return rec


def _asks_file(tid: str) -> Path:
    return _file(tid).with_name(f"{tid}.asks.json")


def _ask_told(tid: str, n) -> Path:
    return _file(tid).with_name(f"{tid}.ask{int(n)}.told")


def _ask_lock(tid: str):
    """Held while the questions change (the helper asks and gives up waiting, whoever asked answers)."""
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    f = open(_file(tid).with_name(f".{tid}.asks.lock"), "a+")  # noqa: SIM115  closed by the caller's with
    locks.lock(f)
    return f


def asks(tid: str) -> list[dict]:
    """A task's questions, oldest first: {n, q, at, round, a?, a_at?, a_by?, gave_up?}."""
    d = W._read(_asks_file(tid)) or {}  # noqa: SLF001
    return [a for a in d.get("asks") or [] if isinstance(a, dict) and a.get("q")]


def _waiting(items: list[dict], rec: dict) -> list[dict]:
    """The questions still waiting for an answer (this round's: one from a round that was cut short isn't)."""
    if rec.get("status") != "running":
        return []
    n = len(rec.get("returns") or []) + 1
    return [a for a in items if not a.get("a") and not a.get("gave_up") and a.get("round", 1) == n]


def open_asks(rec: dict) -> list[dict]:
    """Questions of a running task still waiting for an answer."""
    return _waiting(asks(rec["id"]), rec) if rec.get("status") == "running" else []


def ask(tid: str, question: str) -> int:
    """task_ask in a background task: the question goes to the conversation that started it (take / notice).
    Returns its number; the helper then waits (answer_to) and gives up after ASK_WAIT (stop_waiting)."""
    rec = get(tid)
    if not (rec.get("by") or {}).get("tell"):
        raise TaskError("Nobody can answer questions for this task: decide yourself, and say in the notes what you "
                        "chose.")
    q = str(question or "").strip()
    if len(q) < 5:
        raise TaskError("question: what you need to know, and the options you see.")
    with _ask_lock(tid):
        items = asks(tid)
        if len(items) >= MAX_ASKS:
            raise TaskError(f"This task has asked {MAX_ASKS} questions already: decide the rest yourself, and say in "
                            "the notes what you chose.")
        n = max((int(a.get("n") or 0) for a in items), default=0) + 1
        items.append({"n": n, "q": q[:1500], "at": _now(), "round": len(rec.get("returns") or []) + 1})
        W._write(_asks_file(tid), {"asks": items})  # noqa: SLF001
    return n


def answer_to(tid: str, n: int) -> str | None:
    return next((a["a"] for a in asks(tid) if a.get("n") == n and a.get("a")), None)


def stop_waiting(tid: str, n: int) -> str | None:
    """The helper waited long enough: the answer if it came just now, otherwise the question is closed (a late
    answer is refused, so nobody thinks it was followed)."""
    with _ask_lock(tid):
        items = asks(tid)
        for a in items:
            if a.get("n") == n:
                if a.get("a"):
                    return a["a"]
                a["gave_up"] = _now()
        W._write(_asks_file(tid), {"asks": items})  # noqa: SLF001
    return None


def answer(tid: str, text: str, by: str = "agent") -> dict:
    """Answer the oldest question a running task is waiting on. Returns the question, answered."""
    rec = _mine(tid, "answer")
    t = str(text or "").strip()
    if not t:
        raise TaskError("answer: what the helper should do.")
    with _ask_lock(tid):
        items = asks(tid)
        waiting = _waiting(items, rec)
        if not waiting:
            late = [a for a in items if a.get("gave_up")]
            raise TaskError(f"Task {tid} isn't waiting for an answer"
                            + (" (it stopped waiting and decided itself: its notes say what it chose; if that turns "
                               "out wrong, send its result back with the answer)" if late else "") + ".")
        a = waiting[0]
        a.update(a=t[:4000], a_at=_now(), a_by=by)
        W._write(_asks_file(tid), {"asks": items})  # noqa: SLF001
    return a


def mark_asked(tid: str, qs: list[dict]) -> None:
    """These questions reached whoever asked (task_wait showed them): 开拍 doesn't pass them on again."""
    for a in qs:
        with contextlib.suppress(OSError):
            _ask_told(tid, a["n"]).touch()


def _untold(rec: dict) -> list[dict]:
    return [a for a in open_asks(rec) if not _ask_told(rec["id"], a["n"]).exists()]


async def wait(ids: list[str], seconds: float) -> list[dict]:
    """Wait until these tasks have ended, one of them asks something (a question not passed on yet, or asked while
    waiting: a message saying so can't reach the agent until this returns), or seconds have passed; returns their
    records."""
    end, since = time.time() + max(1.0, seconds), _now()
    while True:
        recs = [get(t) for t in ids]
        if all(r.get("status") not in ("queued", "running") for r in recs) or time.time() >= end or any(
                str(a.get("at") or "") >= since or not _ask_told(r["id"], a["n"]).exists()
                for r in recs for a in open_asks(r)):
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


def _claim(path: Path) -> bool:
    try:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return True
    except OSError:  # taken by another conversation just now (or can't be marked: then not now)
        return False


def take(project: str) -> tuple[list[dict], int]:
    """What to tell this project's conversation about the tasks it started (by.tell), once it is time:
    - questions a helper is waiting on (task_ask): right away, as the record with "asking": [the questions];
    - tasks that ended and it wasn't told yet: when all of them ended, or one failed.
    They're marked told here, by whoever takes them first (two tabs or the web and the command line on one project:
    only one gets them). Returns (them, how many are still queued or running); ([], n) when there's nothing to tell
    now. Undo with untake if it can't be passed on."""
    mine = [r for r in all_tasks(200) if (r.get("by") or {}).get("tell") and (r.get("by") or {}).get("project") == project]
    left = sum(r.get("status") in ("queued", "running") for r in mine)
    got = []
    for r in mine:
        qs = [a for a in _untold(r) if _claim(_ask_told(r["id"], a["n"]))]
        if qs:
            got.append({**r, "asking": qs})
    ended = [r for r in mine if _tells(r) and not _told(r["id"]).exists()]
    if ended and not (left and not any(r.get("status") == "failed" for r in ended)):
        got += [r for r in ended if _claim(_told(r["id"]))]
    return got, left


def untake(recs: list[dict]) -> None:
    """They weren't passed on after all (the turn ended or was stopped first): tell them next time."""
    for r in recs:
        for f in [_ask_told(r["id"], a["n"]) for a in r["asking"]] if r.get("asking") else [_told(r["id"])]:
            with contextlib.suppress(OSError):
                f.unlink()


def accept_lines(rec: dict, zh: bool = False) -> list[str]:
    """The acceptance criteria with the helper's own check of each (✓ / ✗ / ? not checked yet)."""
    acc, checks = rec.get("accept") or [], rec.get("checks") or []
    if not acc:
        return []
    out = ["  验收标准（✓ ✗ 是它自己查的）：" if zh else "  acceptance criteria (✓ ✗: its own check):"]
    for i, a in enumerate(acc):
        c = checks[i] if i < len(checks) else None
        out.append(f"   {i + 1}. {'?' if not c else '✓' if c.get('ok') else '✗'} {a}"
                   + (f" — {c['how']}" if c and c.get("how") else ""))
    return out


def notice(recs: list[dict], left: int = 0, lang: str = "en") -> str:
    """开拍's message to the conversation that started these tasks (agent.say(note=True) mid-turn, or the request
    of a turn of its own): the questions helpers are waiting on, and how tasks ended."""
    zh = lang == "zh"
    asking = [r for r in recs if r.get("asking")]
    ended = [r for r in recs if not r.get("asking")]
    out = []
    if asking:
        out.append("（开拍发来的消息，不是用户说的：你派的后台任务有事问你。）" if zh else
                   "(From 开拍, not the user: background tasks you started are asking you something.)")
        for r in asking:
            n = len(r.get("returns") or []) + 1
            head = f"{r['id']} · {r.get('title')}" + ((f"（第 {n} 轮）" if zh else f" (round {n})") if n > 1 else "")
            out += [head + "\n  " + ("问：" if zh else "asks: ") + a["q"] for a in r["asking"]]
        out.append(f"现在就用 task_answer 回答（task 写它的编号）：它最多等 {ASK_WAIT // 60} 分钟，等不到就自己拿主意。只有用户能定的，"
                   "在回复里问用户，用户说了再转告它。" if zh else
                   f"Answer now with task_answer (task: its id): it waits up to {ASK_WAIT // 60} minutes, then decides "
                   "itself. If only the user can say, ask them in your reply and pass on what they say.")
    if not ended:
        return "\n".join(out)
    out.append("（开拍发来的消息，不是用户说的：你派的后台任务结束了。看看它们做出了什么，接着做用户要的事，再简单告诉用户结果。）"
               if zh else "(From 开拍, not the user: background tasks you started have ended. Look at what they made, carry "
               "on with what the user asked for, and tell the user briefly how it went.)")
    for r in ended:
        out.append(line(r) + (f"\n  notes: {r['notes'][:600]}" if r.get("notes") else ""))
        out += accept_lines(r, zh)
    if any(r.get("status") == "done" for r in ended):
        out.append("用之前先自己验收：打开它交的东西（看画面、听声音、量时长），对照它的验收标准逐条查，别只信它自己查的。"
                   "不合格的用 task_review 退回（accept=false，feedback 写清哪里不行、要改成什么样），别自己返工，"
                   f"一个任务最多退回 {MAX_RETURNS} 次；合格的用 task_review 记下通过（accept=true）。" if zh else
                   "Check each result yourself before using it: open what it delivered (look, listen, measure) and go "
                   "through its acceptance criteria one by one; don't just trust its own check. One that falls short "
                   "goes back with task_review (accept=false, feedback: what's wrong and what it should be) rather "
                   f"than you redoing it, at most {MAX_RETURNS} times a task; record one that's good with task_review "
                   "(accept=true).")
    if any(r.get("status") != "done" for r in ended):
        out.append("没做完的：task_status 加它的编号能看到原因（日志的最后几行）；还需要、原因也解决了，用 task_review 退回让它"
                   "再做（feedback 写清改了什么），或者重新派。" if zh else
                   "The ones that didn't finish: task_status with the id shows why (the end of its log); if it's still "
                   "needed and the cause is dealt with, send it back with task_review (feedback: what changed) or "
                   "start a new one.")
    if any(r.get("status") == "done" and r.get("deliver", "video") == "video" for r in ended):
        out.append("每条验收通过的视频，用用户的语言写发布文案（标题、一段简介、几个标签），存进 output/，文件名和视频一样、后缀 .md。"
                   if zh else "For each finished video you accept, write its publishing copy in the user's language "
                   "(a title, a short description, a few tags) into output/ as a .md file with the same name as the "
                   "video.")
    if left:
        out.append(f"还有 {left} 个在排队或在做，结束了会再告诉你。" if zh else
                   f"{left} more still waiting or running; you'll be told when they end.")
    return "\n".join(out)


def start(rec: dict) -> dict:
    """起后台进程（前面的跑完才开始；聊天结束、命令行退出、更新服务都不影响）。退回再做的每一轮用自己的 scope 名字。"""
    n = len(rec.get("returns") or []) + 1
    pid, unit = W.launch(["task", "--run", rec["id"]], TASKS_DIR / f"{rec['id']}.log",
                         f"lev-task-{rec['id']}" + (f"-{n}" if n > 1 else ""))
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
    "en": """This is a background task. {ask}

Asked by: {by}
Task:
{brief}

Files for it (already in media/): {files}
{here}{accept}{again}
When it's done, put the results in {where}/ (videos with cut_export; a text result as a .md file) and call \
workflow_done with outputs={{"result": [the files in {where}/]}} and notes: what you made and the choices you \
made{checks}. If it can't be done (a file is unusable, a tool keeps failing), call workflow_fail with what's wrong. \
Spending limit: ${cost:g}. You can't start other tasks from here.""",
    "zh": """这是一个后台任务。{ask}

派活的：{by}
任务：
{brief}

要用的文件（已经放在 media/ 里）：{files}
{here}{accept}{again}
做好后，把结果放进 {where}/（视频用 cut_export 导出；文字结果写成 .md 文件），然后调用 workflow_done：\
outputs={{"result": [{where}/ 里的文件]}}，notes 写你做了什么、做了哪些决定{checks}。如果做不成（文件不能用、工具一直出错），\
调用 workflow_fail 说明原因。最多花 ${cost:g}。这里不能再派别的任务。""",
}

_ASK = {
    ("en", False): "Nobody is watching and nobody can answer questions, so don't ask any: decide yourself, and say in "
                   "the notes what you chose.",
    ("zh", False): "没人在看，也没人能回答问题，所以不要提问：自己拿主意，把你做的决定写在 notes 里。",
    ("en", True): "Nobody is watching. If something you can't decide yourself stops you (the brief contradicts "
                  "itself, a file it names is missing or unusable, two readings of it would give very different "
                  f"results), ask the agent that asked with task_ask: it answers within minutes ({ASK_WAIT // 60} at "
                  "most, then you decide). Decide everything else yourself, and say in the notes what you chose.",
    ("zh", True): "没人在看。遇到自己定不了、又卡住你的事（任务说明前后矛盾、提到的文件没有或不能用、两种理解做出来差别很大），"
                  f"用 task_ask 问派活的，几分钟内会回答（最多等 {ASK_WAIT // 60} 分钟，等不到就自己定）。其余的都自己拿主意，"
                  "把你做的决定写在 notes 里。",
}


def _again(rec: dict, zh: bool) -> str:
    """For a task sent back: what it delivered each time before and why it was sent back."""
    past = rec.get("returns") or []
    if not past:
        return ""
    work = Path((rec.get("project") or {}).get("path") or "/nonexistent")

    def files(r: dict) -> str:
        out = []
        for o in r.get("outputs") or []:
            try:
                out.append(Path(o).relative_to(work).as_posix())
            except ValueError:
                out.append(str(o))
        return ", ".join(out) or ("（没有文件）" if zh else "(no files)")
    out = [f"\n这是第 {len(past) + 1} 轮：这个任务你做过，又被退回给你了。" if zh else
           f"\nThis is round {len(past) + 1}: you worked on this task before, and it was sent back to you."]
    for i, r in enumerate(past, 1):
        if r.get("status") == "failed":
            got = (f"第 {i} 轮没做成：{r.get('error') or '?'}" if zh else f"Round {i} failed: {r.get('error') or '?'}")
        else:
            got = (f"第 {i} 轮交了：{files(r)}" if zh else f"Round {i} delivered: {files(r)}") \
                + (f"\n  notes：{r['notes'][:800]}" if zh and r.get("notes") else
                   f"\n  notes: {r['notes'][:800]}" if r.get("notes") else "")
        out.append(got + ("\n  退回的意见：" if zh else "\n  Sent back with: ") + r.get("feedback", ""))
    out.append("从你做过的东西接着改（文件还在），照最后一次的意见改好（前面的意见也别再犯），再查一遍，然后重新交付："
               "交结果的全部文件，不只是改过的。\n" if zh else
               "Start from what you made (the files are still here), fix what the last feedback says (without going "
               "back on the earlier ones), check again, and deliver again: all the files of the result, not only the "
               "ones you changed.\n")
    return "\n".join(out)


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
    acc = rec.get("accept") or []
    accept = checks = ""
    if acc:
        accept = ("\n验收标准：派活的会对照每一条查你的结果，有一条不合格就退回重做。\n" if zh else
                  "\nAcceptance criteria: the agent that asked checks your result against each one, and sends it back "
                  "if one is missed.\n") + "\n".join(f"{i}. {a}" for i, a in enumerate(acc, 1)) + \
                 ("\n交付前自己逐条查一遍（看画面、听声音、量时长……），不合格的先改好。\n" if zh else
                  "\nBefore delivering, check your result against each one yourself (look at the frames, listen, "
                  "measure the length…) and fix what misses.\n")
        checks = ('，checks 按顺序每条验收标准写一个 {"ok": true 或 false, "how": 怎么查的、查到了什么}' if zh else
                  ', and checks: one {"ok": true or false, "how": how you checked it and what you found} per '
                  "acceptance criterion, in order")
    return _REQUEST[lang].format(by=who, brief=rec["brief"], files=files, cost=rec["max_cost_usd"], here=here,
                                 where=where, ask=_ASK[(lang, bool(by.get("tell")))], accept=accept,
                                 again=_again(rec, zh), checks=checks)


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
        m = re.search(rf"lev-task-{tid}(?:-\d+)?(?=\.scope)", Path("/proc/self/cgroup").read_text(encoding="utf-8"))
        if m:
            rec["unit"] = m.group(0)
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
    again = len(rec.get("returns") or [])  # rounds before this one (sent back)
    log(f"Project {rec['project']['name']}: {work}" + (f" (round {again + 1}, sent back)" if again else ""))
    step = _stepper(rec["id"])
    step({"k": "phase", "phase": "media"})
    new = rec.get("where", "new") == "new"  # a shared project's media was paid for by it
    before = W.describe_cost(work) if new and again else 0.0
    await asyncio.to_thread(media_index.sync, work, rec["lang"], None)  # 和平常一样，先看一遍素材
    step({"k": "phase", "phase": "agent"})
    seen = W.describe_cost(work) - before if new else 0.0
    prior = float(rec.get("cost_usd") or 0) if again else 0.0  # what the rounds before cost
    cost = 0.0
    try:
        meta = {"task": rec["id"], "title": rec.get("title"), "by": rec.get("by"), "deliver": rec.get("deliver"),
                **({"round": again + 1} if again else {})}
        cost, end, said = await W.drive(work, _request(rec), rec["lang"], max(0.05, rec["max_cost_usd"] - seen), log,
                                        meta, step)
    finally:
        rec["cost_usd"] = round(prior + seen + cost, 4)
    state = W._read(_done_file(rec["id"])) or {}  # noqa: SLF001
    if state.get("status") == "done":
        rec.update(status="done", outputs=[str(work / f) for f in state.get("outputs") or []],
                   notes=state.get("notes") or "", **({"checks": state["checks"]} if state.get("checks") else {}))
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
    """One line for lists: id · status · cost · title · results or error, then the round (when sent back), its
    own check against the acceptance criteria and whether whoever asked accepted it."""
    s = f"{rec['id']} · {rec.get('status')} · ${rec.get('cost_usd') or 0:.2f} · {rec.get('title')}"
    if rec.get("status") == "done":
        s += " · " + (", ".join(rec.get("outputs") or []) or "(no files)")
    elif rec.get("error"):
        s += " · " + rec["error"][:160]
    if rec.get("returns"):
        s += f" · round {len(rec['returns']) + 1} (sent back {len(rec['returns'])}×)"
    if rec.get("checks"):
        s += f" · own check {sum(bool(c.get('ok')) for c in rec['checks'])}/{len(rec['checks'])} met"
    if rec.get("accepted"):
        s += " · accepted"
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
    out += accept_lines(rec)
    for i, r in enumerate(rec.get("returns") or [], 1):
        out.append(f"round {i} {'failed' if r.get('status') == 'failed' else 'delivered'}, sent back ({r.get('at')}): "
                   + str(r.get("feedback") or "")[:600])
    if rec.get("accepted"):
        out.append(f"accepted ({rec['accepted'].get('at')})" + (f": {rec['accepted']['note']}"
                                                              if rec["accepted"].get("note") else ""))
    items = asks(rec["id"])
    waiting = {a["n"] for a in _waiting(items, rec)}
    for a in items:
        out.append(f"asked ({a.get('at')}): {a['q'][:600]}\n  " + (
            f"answer: {a['a'][:600]}" if a.get("a") else "no answer in time: it decided itself" if a.get("gave_up")
            else "waiting for an answer (task_answer)" if a["n"] in waiting else "no answer"))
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
           "finished", "seconds", "cost_usd", "max_cost_usd", "notes", "error", "accept", "checks", "accepted")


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
    if rec.get("returns"):  # why it was sent back each time (not the files it had then)
        out["returns"] = [{k: r.get(k) for k in ("at", "status", "feedback")} for r in rec["returns"]]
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
