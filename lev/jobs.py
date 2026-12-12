"""Slow generation started now, collected later: for plugins whose tools wait on something else (an AI image or
video service, Codex), so the agent can go on with the voice-over, the transcript or the cut list meanwhile.

    jobs = Jobs("usehooo", resume=fn)
    jid = jobs.start("3 videos", [("opening", run), …])   # run(note) -> awaitable result (a dict with "path" …)
    await jobs.wait([jid], 300)                           # {"running": n, "jobs": [...]}: what is there by then

The work goes on inside the plugin's own process (asyncio tasks), between and during other tool calls. Each job is
kept in .lev/jobs/<plugin>-<id>.json, so paid work isn't lost when that process ends first (the conversation was
closed, 开拍 was updated): run() calls note(data) with what is needed to fetch the result later (the service's task),
and the next process of the plugin in this project picks such jobs up (adopt): it calls resume(data) for the ones
that had got that far. <id>.lock is held by the process working on a job, so two agents in one project never
take over each other's running jobs. A job's files are removed once its results were handed over.
"""

import asyncio
import json
import os
import time
import uuid
from pathlib import Path
from typing import Any, Awaitable, Callable

from .locks import lock
from .tool_errors import reason

MOST_WAIT = 600  # seconds one wait may take


class JobError(Exception):
    pass


class Jobs:
    def __init__(self, plugin: str, resume: Callable[[dict], Awaitable[dict]] | None = None):
        self.plugin = plugin
        self.resume = resume
        self.jobs: dict[str, dict] = {}  # id -> {"id", "what", "items": [{"label", "task", "result"}]}
        self._open: list[str] = []  # ids not handed over yet
        self._held: dict[str, Any] = {}  # id -> its open lock file
        self._tasks: set[asyncio.Task] = set()
        self._news = asyncio.Event()  # an item finished

    def _file(self, jid: str, ext: str = "json") -> Path:
        return Path.cwd() / ".lev" / "jobs" / f"{self.plugin}-{jid}.{ext}"

    def _save(self, job: dict) -> None:
        f = self._file(job["id"])
        tmp = f.with_suffix(".part")
        try:
            tmp.write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(tmp, f)
        except OSError:  # a full disk: the job goes on, it just couldn't be picked up later
            pass

    def _hold(self, jid: str) -> bool:
        f = None
        try:
            self._file(jid).parent.mkdir(parents=True, exist_ok=True)
            f = open(self._file(jid, "lock"), "a+")
            lock(f, blocking=False)
        except OSError:
            if f:
                f.close()
            return False
        self._held[jid] = f
        return True

    def _forget(self, jid: str) -> None:
        """The results were handed over (they stay in memory, in case the agent asks again)."""
        if jid in self._open:
            self._open.remove(jid)
        self._file(jid).unlink(missing_ok=True)
        if f := self._held.pop(jid, None):
            f.close()
            self._file(jid, "lock").unlink(missing_ok=True)

    def _run(self, job: dict, item: dict, work: Callable[[], Awaitable[dict]]) -> None:
        async def go() -> None:
            try:
                item["result"] = await work()
            except Exception as e:  # noqa: BLE001 — one item's trouble mustn't lose the others
                item["result"] = {"error": reason(e)}
            self._save(job)  # not reached when the process ends (cancelled): the item stays open, to be picked up
            self._news.set()

        t = asyncio.create_task(go())
        self._tasks.add(t)  # asyncio itself only keeps a weak reference
        t.add_done_callback(self._tasks.discard)

    def start(self, what: str, todo: list[tuple[str, Callable[[Callable[[dict], None]], Awaitable[dict]]]]) -> str:
        """Start the work and return the job's id right away. Each item of todo: (label, run)."""
        jid = uuid.uuid4().hex[:6]
        job = {"id": jid, "what": what, "items": [{"label": label, "task": None, "result": None} for label, _ in todo]}
        self._hold(jid)
        self.jobs[jid] = job
        self._open.append(jid)
        self._save(job)

        def noter(item: dict) -> Callable[[dict], None]:
            def note(data: dict) -> None:
                item["task"] = data
                self._save(job)
            return note

        for item, (_, run) in zip(job["items"], todo):
            self._run(job, item, lambda run=run, item=item: run(noter(item)))
        return jid

    def adopt(self) -> None:
        """Pick up the jobs an earlier process of this plugin left unfinished in this project."""
        for f in sorted((Path.cwd() / ".lev" / "jobs").glob(f"{self.plugin}-*.json")):
            jid = f.stem.removeprefix(f"{self.plugin}-")
            if jid in self.jobs or not self._hold(jid):
                continue
            try:
                job = json.loads(f.read_text(encoding="utf-8"))
                items = job["items"]
            except (OSError, ValueError, KeyError, TypeError):  # handed over just now by its owner, or unreadable
                self._forget(jid)
                continue
            self.jobs[jid] = job
            self._open.append(jid)
            for item in items:
                if item.get("result") is not None:
                    continue
                if self.resume and item.get("task"):
                    self._run(job, item, lambda data=item["task"]: self.resume(data))
                else:
                    item["result"] = {"error": "Stopped before it was made: the conversation it was started in was "
                                               "closed. Start it again if it's still needed."}

    async def wait(self, ids: list[str] | None = None, max_wait_s: float = 300) -> dict:
        """Wait until the jobs (default: every one not handed over yet) are done, at most max_wait_s seconds."""
        self.adopt()
        ids = [str(i) for i in ids or []] or list(self._open)
        unknown = [i for i in ids if i not in self.jobs]
        if unknown:
            raise JobError(f"No job {', '.join(unknown)}. Jobs here: {', '.join(self.jobs) or 'none'}.")
        end = time.monotonic() + min(max(0.0, float(max_wait_s)), MOST_WAIT)

        def left() -> int:
            return sum(x["result"] is None for i in ids for x in self.jobs[i]["items"])

        while left() and (rest := end - time.monotonic()) > 0:
            self._news.clear()
            try:
                await asyncio.wait_for(self._news.wait(), min(rest, 5))  # 5: several waits share one event
            except asyncio.TimeoutError:
                pass
        out = []
        for i in ids:
            job = self.jobs[i]
            open_ = [x["label"] for x in job["items"] if x["result"] is None]
            out.append({"job": i, "what": job["what"], "done": not open_, **({"still_making": open_} if open_ else {}),
                        "results": [{"item": x["label"], **x["result"]} for x in job["items"] if x["result"] is not None]})
            if not open_:
                self._forget(i)
        return {"running": left(), "jobs": out}


def started(jid: str, n: int, tool: str) -> dict:
    """What a tool answers when it started a job."""
    return {"job": jid, "started": n,
            "next": f"It goes on by itself. Do now what doesn't need these files (voice-over, transcripts, music, the cut "
                    f"list …), then get them with {tool}. Don't end your turn without collecting them."}
