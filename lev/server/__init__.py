"""开拍 web entry (the second entry plugin): a FastAPI app serving a chat page.

    GET  /                         built frontend (web/dist)
    DELETE /api/projects/ID        delete a project and everything in it
    GET  /api/storage              {used_mb, limit_mb}: the storage cap on hosted 开拍 (limit 0: none, used not counted)
    GET  /api/projects             past projects, most recently opened first (with `cover`)
    POST /api/projects[?draft=1]   create a new project (the home page's "Start"); draft: made as soon as
                                   files are added on the home page, so they upload while the request is
                                   typed. It starts when opened; not started within a day, it's swept away
                                   (projects.sweep_drafts, on startup and with the project list)
    GET  /api/changelog            update notes (lev/changelog.json, newest first, zh + en)
    GET  /api/version              running version (git commit + latest changelog id)
    GET  /api/update/check         is there a newer version on GitHub? (see update.py)
    POST /api/update               start updating (pull, build, restart) in the background
    GET  /api/update/status        is the update running / did it fail (+ log tail)
    GET  /api/media?project=ID     files in <project>/media (name, size, mtime; plus kind, duration, width,
                                   height, summary from the media index once it's analysed)
    DELETE /api/media?project=ID&name=a.mp4   remove a file the home page uploaded (draft projects only)
    GET  /api/output?project=ID    files in <project>/output
    PUT  /api/upload?project=ID&name=a.mp4&lang=zh   raw file body -> <project>/media/ (never overwrites:
                                   a taken name gets " (2)"); returns the final name. Then the file is
                                   analysed in the background (lev/media_index.py; lang = description language)
    GET  /api/file?project=ID&path=output/x.mp4[&download=1]   play (Range supported) or download
                                   (media/, output/ and the cut previews in .lev/cache/previews/)
    GET  /api/thumb?project=ID&path=media/a.mp4[&t=2.5]    480px JPEG frame (at t seconds; also cut previews), in
                                   .lev/cache/thumbs/<path>/
    GET  /api/works[?project=ID&all=1]   finished videos (lev/works.py): one project's (all: also those marked not
                                   final), or every project's for the home page's screening room (a group together)
    PUT  /api/works?project=ID     {video, title?, group?, cover?, idea?, final?, sample?: idea id | false}
    GET  /api/ideas                the kinds of video 开拍 can make (lev/ideas.py), with what each lacks here
    POST /api/ideas/use?project=ID {id} the project makes this idea ("Try it once"; the idea's own files go into media/)
    POST /api/ideas/keep           {id, name?, replace?, lang?} keep an idea as a workflow of the user's own
    GET  /api/ideas/sample?id=ID   the example video a shared idea came with
    GET  /api/memory               what the user asked 开拍 to remember (lev/memory.py): {memories: [{name, text, updated}], dir}
    PUT  /api/memory               {name?, text, was?} add or change one (was: its name before, when renamed)
    DELETE /api/memory?name=NAME   forget one
    GET  /api/cuts?project=ID      versions of the cut (lev/cut.py): id, parent, by, created, title, note,
                                   segs, duration, preview (made yet?), rendering (being made), oldest first
    GET  /api/cut?project=ID&v=v3  one version of the cut (the latest without v)
    GET  /api/workflows            saved workflows + the last runs + the schedules (lev/workflows.py, lev/schedules.py)
    DELETE /api/workflows/NAME     delete a workflow (kept aside in ~/lev/workflows/.deleted/)
    PUT  /api/workflows/upload?name=a.mp4   raw file body -> an input for a run (~/lev/runs/uploads/), returns its path
    POST /api/workflows/NAME/run   {runs: [{input: value}]} start runs in the background (files: uploads only)
    GET  /api/sessions?project=ID  saved conversations with all their turns (lev/sessions.py), oldest first
    GET  /api/agents/live?project=ID   server-sent events: the background agents working in this project or started
                                   from it (lev/tasks.py Watch). First "snapshot" {tasks, events: {id: [steps]}}, then
                                   "task" (a record changed: status, results, parts made so far) and "ev" {task, ev}
                                   (a step, the moment the agent takes it); a comment line every 15 s keeps it open
    POST /api/agents/ID/stop       stop a background agent (queued or running)
    GET  /api/tutorial?project=ID  a tutorial project's {try, steps, title} (.lev/tutorial.json), {} otherwise
    GET  /api/onboarding           first-run state {done?, tutorial?} (the web's first-run guide starts until done)
    POST /api/onboarding           {done: true|false} the first-run guide started / finished (false starts it again)
    POST /api/guide/samples?project=ID&lang=zh   the guide's sample media into the project's media/ (lev/guide.py):
                                   {files: [{name, size}], credit}; 504 if it doesn't download within 20 s
    GET  /api/telemetry            usage data state {enabled, uploads, sent, notified} (lev/telemetry.py)
    POST /api/telemetry            {enabled?: bool, notified?: true} turn it on/off, the user has seen the notice
    GET  /api/telemetry/report     exactly what is sent (no conversations, file names, media or keys)
    GET  /api/tutorials            tutorials to install (lev/tutorial) + the install job {state, file, done, total,
                                   project?, error?}
    POST /api/tutorials/install    {id?, lang} install one in the background (downloads, then a new project)
    WS   /ws?lang=zh&project=ID    one agent per connection (protocol: see Connection);
                                   without project (or unknown) a new project is created

Projects live in ~/lev/projects/ (lev/projects.py), shared with the CLI.
The home page lists projects; "Start" there creates one. Empty projects are removed when left.
"""

import asyncio
import hashlib
import itertools
import json
import os
import secrets
import threading
from datetime import datetime
from pathlib import Path

import re

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
import starlette.websockets

from ..core import allowance
from ..hosted import quota
from .. import (cut, guide, hosted, ideas, machine, media_index, memory, plugins, projects, schedules, system, sessions, tasks,
                telemetry, tutorial, workflows, works)
from ..naming import AutoNamer, first_words, name_from_output
from . import update
from ..core import ASKER, create_agent, providers
from ..display import format_call, format_error, format_result

class Web(StaticFiles):
    """The built web app. assets/ have their content's hash in their names: kept a year; fonts a week; the page
    itself is checked every time, so an update shows at once."""

    async def get_response(self, path, scope):
        r = await super().get_response(path, scope)
        if r.status_code in (200, 304):
            r.headers["Cache-Control"] = ("public, max-age=31536000, immutable" if path.startswith("assets/")
                                          else "public, max-age=604800" if path.startswith("fonts/") else "no-cache")
        return r


DIST = Path(os.environ.get("LEV_WEB_DIST") or Path(__file__).resolve().parents[2] / "web" / "dist")  # set by the desktop build
CHANGELOG = Path(__file__).resolve().parents[1] / "changelog.json"
LANGS = ("zh", "en")
# Starlette 1.x: receiving after a send already failed (the page went away) raises this instead of WebSocketDisconnect
WebSocketGone = getattr(starlette.websockets, "WebSocketDisconnected", WebSocketDisconnect)


def list_files(folder: Path) -> list[dict]:
    """All files (not hidden ones like half-finished uploads), by name."""
    if not folder.is_dir():
        return []
    return [
        {"name": p.name, "size": st.st_size, "mtime": st.st_mtime}
        for p in sorted(folder.iterdir())
        if p.is_file() and not p.name.startswith(".") and (st := p.stat())
    ]


def media_files(workdir: Path) -> list[dict]:
    """media/ files plus what the media index knows (kind, duration, size, summary), for the media bin."""
    files = list_files(workdir / "media")
    for f in files:
        try:
            e = json.loads((media_index.index_dir(workdir) / (f["name"] + ".json")).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        v = e.get("video") or {}
        f.update(kind=e.get("kind"), duration=e.get("duration_s"), width=v.get("width"), height=v.get("height"),
                 summary=e.get("summary") or "")
    return files


def _safe_name(name: str) -> str:
    """Keep just a plain file name: no folders, control characters or leading dots."""
    name = re.sub(r"[\x00-\x1f/\\]", "", Path(name.replace("\\", "/")).name).strip().lstrip(".")
    return name[-200:] or "upload"


def _unique(path: Path) -> Path:
    n = 2
    while path.exists():
        path = path.with_name(f"{path.stem.removesuffix(f' ({n - 1})')} ({n}){path.suffix}")
        n += 1
    return path


class Connection:
    """One browser tab <-> one agent.

    Client -> server:
        {type:"user", text}            send a request; while a turn is running, it goes to the agent mid-turn
                                       (agent.say: after the current step; an "event" steer when it's passed on)
        {type:"stop"}                  stop the running turn; the conversation stays (its done event has stopped)
        {type:"approve", id, allow[, answer]}    answer an approval_request (answer: the reply to an ask_user question)
        {type:"reset"}                 new session (clears the conversation)
        {type:"lang", lang:"zh"|"en"}  switch language mode (restarts the session)
        {type:"project", id}           open a past project ("" = new project); restarts the session
        {type:"model", provider, model} use this provider + model (saved as the choice); same provider:
                                        the conversation goes on, another provider: a new session
    Server -> client:
        {type:"event", kind, text, data, call?, result?}   every core Event;
              tool_call gets `call` (one-line string), tool_result gets `call` + `result` (lines)
              and `media` when the call made material (["media/b.png"])
        {type:"approval_request", id, tool, summary, detail, reason[, question, options]}  (the last two: ask_user)
        {type:"approval_closed", id}    the request was cancelled (turn stopped / reset)
        {type:"turn_start"} / {type:"turn_end"[, media]}    media: new material no call was found for
              a turn 开拍 starts by itself (background tasks this project started have ended: tasks.take) begins
              with an event note (text: its message to the agent); one said mid-turn comes as an event note too
        {type:"indexing", done, total}  new media being looked at before the agent starts (turn start)
        {type:"status", core, model, mode, context_pct, cost_usd, lang, workdir}
        {type:"project", id, name, category, path, ...}   current project (on connect, after switching,
                                        and when it gets its automatic name)
        {type:"reset_done"} / {type:"lang_done", lang}
        {type:"model_done", provider, model, restarted} / {type:"model_error", text}
        {type:"error", text}            server-side problem (not from the agent)
    """

    def __init__(self, ws: WebSocket, project: dict, lang: str):
        self.ws = ws
        self.project = project
        self.workdir = Path(project["path"])
        self.lang = lang if lang in LANGS else "en"
        self.agent = None
        self.cost = 0.0
        self.turn: asyncio.Task | None = None
        self.in_agent = False  # the running turn is with the agent (not still looking at new media)
        self.early: list[str] = []  # said mid-turn before the agent started on it
        self.wrapping = False  # the turn is over, only naming the project / the status are left
        self.approvals: dict[str, asyncio.Future] = {}
        self.ids = itertools.count(1)
        self.send_lock = asyncio.Lock()
        self.closed = False
        self.namer = AutoNamer()  # names + categorizes a new project from the first request
        self.lock = asyncio.Lock()  # one handle() at a time: the page's messages and the task watcher's
        self.noted: list[dict] = []  # ended tasks said to the agent mid-turn, not passed on yet (tasks.take)

    async def send(self, msg: dict) -> None:
        if self.closed:
            return
        try:
            async with self.send_lock:
                await self.ws.send_text(json.dumps(msg, ensure_ascii=False, default=str))
        except Exception:
            self.closed = True

    # ---- agent lifecycle ----

    async def start_agent(self) -> None:
        self.agent = create_agent(str(self.workdir), self.ask, self.lang)
        self.record = sessions.Recorder(self.workdir, self.lang)  # a new agent = a new conversation
        await self.agent.start()

    async def stop_agent(self) -> None:
        if self.agent:
            try:
                await self.agent.stop()
            except Exception:
                pass
            self.agent = None

    async def send_status(self) -> None:
        info = {}
        if self.agent:
            try:
                info = await self.agent.status()
            except Exception:
                pass
        await self.send({"type": "status", **info, "cost_usd": self.cost,
                         "lang": self.lang, "workdir": str(self.workdir)})

    # ---- approvals ----

    async def ask(self, tool: str, tool_input: dict, reason: str) -> bool | str:
        """An approval (the page answers allow: true / false) or, for ask_user, a question with choices (the page
        answers with the text picked or typed)."""
        aid = str(next(self.ids))
        fut = asyncio.get_running_loop().create_future()
        self.approvals[aid] = fut
        detail = tool_input.get("command") or json.dumps(tool_input, ensure_ascii=False, indent=2)
        await self.send({"type": "approval_request", "id": aid, "tool": tool,
                         "summary": format_call(tool, tool_input), "detail": detail[:4000],
                         "reason": reason,
                         **({"question": tool_input.get("question", ""), "options": tool_input.get("options") or []}
                            if tool == ASKER else {})})
        if self.closed:
            return False
        try:
            return await fut
        finally:
            self.approvals.pop(aid, None)

    async def auto_name(self, text: str) -> None:
        first = first_words(self.project, text)  # the user's own words at once; the model's short name follows
        if first:
            self.project = first
            await self.send({"type": "project", **first})
        info, cost = await self.namer.run(self.project, text, self.lang)
        self.cost += cost
        if info and info["id"] == self.project["id"]:  # still in that project
            self.project = info
            await self.send({"type": "project", **info})
            await self.send_status()

    def deny_all(self) -> None:
        for aid, fut in list(self.approvals.items()):
            if not fut.done():
                fut.set_result(False)
                asyncio.ensure_future(self.send({"type": "approval_closed", "id": aid}))

    # ---- turns ----

    async def run_turn(self, text: str, note: bool = False) -> None:
        """note: 开拍 starts this turn itself; text is its message (background tasks ended), not the user's."""
        self.wrapping = False
        await self.send({"type": "turn_start"})
        if note:
            await self.send({"type": "event", "kind": "note", "text": text, "data": {}})
        calls: dict[str, tuple[str, dict]] = {}
        turn = self.record.turn(text, note)  # .lev/sessions/ (lev/sessions.py)
        try:
            # keep .lev/index/ up to date (new media get looked at first); the page shows the progress
            loop = asyncio.get_running_loop()

            def progress(done: int, total: int, _file: str) -> None:
                asyncio.run_coroutine_threadsafe(self.send({"type": "indexing", "done": done, "total": total}), loop)

            await asyncio.to_thread(quota.check, self.lang)  # hosted 开拍: no new turn when the storage is full
            allowance.check(self.lang)  # … nor when the trial allowance on the shared key is used up
            await asyncio.to_thread(media_index.sync, self.workdir, self.lang, progress)
            self.in_agent = True
            for said in self.early:
                self.agent.say(said)
            self.early.clear()
            async for ev in self.agent.run(text):
                made = turn.event(ev)
                msg = {"type": "event", "kind": ev.kind, "text": ev.text, "data": ev.data}
                if ev.kind == "tool_call":
                    args = ev.data.get("input") or {}
                    calls[ev.data.get("id", "")] = (ev.text, args)
                    msg["call"] = format_call(ev.text, args)
                elif ev.kind == "tool_result":
                    name, args = calls.pop(ev.data.get("id", ""), (ev.data.get("name", ""), {}))
                    msg["call"] = format_call(name, args)
                    if made:
                        msg["media"] = made
                    if ev.data.get("is_error"):
                        msg["result"] = format_error(ev.text)
                    else:
                        msg["result"] = format_result(name, ev.text) if ev.text else []
                elif ev.kind == "done" and ev.data.get("cost_usd") is not None:
                    self.cost += ev.data["cost_usd"]
                elif ev.kind == "note":
                    self.noted = []  # the ended tasks reached the agent
                await self.send(msg)
        except asyncio.CancelledError:
            turn.finish(stopped=True)
            raise
        except (quota.QuotaError, allowance.AllowanceError) as e:
            turn.finish(error=str(e))
            await self.send({"type": "event", "kind": "error", "text": str(e), "data": {}})
        except Exception as e:
            turn.finish(error=f"{type(e).__name__}: {e}")
            await self.send({"type": "event", "kind": "error", "text": f"{type(e).__name__}: {e}",
                             "data": {}})
        finally:
            self.in_agent = False
            self.wrapping = True
            if self.noted:  # the turn ended before they were passed on: told in a turn of their own instead
                tasks.untake(self.noted)
                self.noted = []
            turn.finish()
            self.deny_all()
            await self.send({"type": "turn_end", **({"media": turn.rest} if turn.rest else {})})
        # the agent names its finished video (output/<title>.mp4); the project takes that name
        info = await asyncio.to_thread(name_from_output, self.project)
        if info:
            self.project = info
            await self.send({"type": "project", **info})
        await self.send_status()

    async def watch_tasks(self) -> None:
        """Every few seconds: have background tasks started from this project ended? Then tell the agent."""
        while not self.closed:
            await asyncio.sleep(tasks.TELL_EVERY)
            try:
                async with self.lock:
                    await self.tell_tasks()
            except Exception:  # noqa: BLE001 — a failed check must never break the conversation
                pass

    async def tell_tasks(self) -> None:
        """Ended tasks this project started (tasks.take): mid-turn they're said to the agent (after its current
        step), otherwise a turn starts for them, so it looks at what they made and tells the user."""
        if not self.agent or self.closed or self.noted:
            return
        if self.turn and not self.turn.done() and (not self.in_agent or self.wrapping):
            return  # the agent isn't on this turn yet, or it's just ending: next time
        recs, left = await asyncio.to_thread(tasks.take, self.project["id"])
        if not recs:
            return
        text = tasks.notice(recs, left, self.lang)
        if not (self.turn and not self.turn.done()):
            self.turn = asyncio.create_task(self.run_turn(text, note=True))
        elif self.in_agent and not self.wrapping and self.agent:
            self.noted = recs
            self.agent.say(text, note=True)
        else:  # the turn changed while they were being looked up
            tasks.untake(recs)

    async def cancel_turn(self) -> None:
        """Stop a running turn (used by reset / language switch)."""
        self.deny_all()
        if self.turn and not self.turn.done():
            self.turn.cancel()
            try:
                await self.turn
            except BaseException:
                pass  # run_turn's finally already sent turn_end
        self.turn = None

    # ---- main loop ----

    async def handle(self, msg: dict) -> None:
        t = msg.get("type")
        if t == "user":
            text = (msg.get("text") or "").strip()
            if not text:
                return
            if self.turn and not self.turn.done() and self.wrapping:
                try:  # the turn just ended (the page already saw turn_end): a new request
                    await self.turn
                except BaseException:  # noqa: BLE001
                    pass
            if self.turn and not self.turn.done():
                if self.agent and self.in_agent:
                    self.agent.say(text)  # mid-turn: passed on after the current step
                else:  # still looking at new media: kept until the agent starts
                    self.early.append(text)
                return
            if not self.agent:
                await self.start_agent()
            if self.namer.wanted(self.project):
                asyncio.create_task(self.auto_name(text))  # runs alongside the turn
            self.turn = asyncio.create_task(self.run_turn(text))
        elif t == "stop":
            if not (self.turn and not self.turn.done()):
                return
            self.deny_all()
            self.early.clear()
            if self.agent and self.in_agent:
                await self.agent.interrupt()
            else:  # the agent hasn't started on it yet (new media being looked at): drop the turn
                await self.cancel_turn()
        elif t == "approve":
            fut = self.approvals.get(str(msg.get("id")))
            if fut and not fut.done():
                answer = msg.get("answer")  # ask_user: the choice picked, or what was typed instead
                fut.set_result(answer.strip() if isinstance(answer, str) and answer.strip() else bool(msg.get("allow")))
        elif t == "reset":
            await self.cancel_turn()
            # a fresh agent is the safest reset (a cancelled turn may leave the old one mid-stream)
            await self.stop_agent()
            await self.start_agent()
            await self.send({"type": "reset_done"})
            await self.send_status()
        elif t == "project":
            pid = str(msg.get("id") or "")
            if pid == self.project["id"]:
                return
            if pid and not projects.exists(pid):
                await self.send({"type": "error", "text": f"No such project: {pid}"})
                return
            await self.cancel_turn()
            await self.stop_agent()
            projects.remove_if_empty(self.project)
            self.project = projects.open_project(pid) if pid else projects.new_project()
            self.workdir = Path(self.project["path"])
            self.namer.reset()
            await self.start_agent()
            await self.send({"type": "project", **self.project})
            await self.send_status()
        elif t == "model":
            pid, model = str(msg.get("provider") or ""), str(msg.get("model") or "")
            try:
                r = await asyncio.to_thread(providers.select, pid, model)
            except providers.ProviderError as e:
                await self.send({"type": "model_error", "text": str(e)})
                return
            running = (await self.agent.status()).get("provider") if self.agent else None
            if running == pid:  # same provider: even mid-turn, the next round just uses the new model
                await self.agent.set_model(r["model"])
                restarted = False
            else:
                await self.cancel_turn()
                await self.stop_agent()
                await self.start_agent()
                restarted = True
            await self.send({"type": "model_done", "provider": pid, "model": r["model"], "restarted": restarted})
            await self.send_status()
        elif t == "lang":
            lang = msg.get("lang")
            if lang not in LANGS:
                return
            await self.cancel_turn()
            await self.stop_agent()
            self.lang = lang
            await self.start_agent()
            await self.send({"type": "lang_done", "lang": lang})
            await self.send_status()

    async def serve(self) -> None:
        watcher = None
        try:
            await self.send({"type": "project", **self.project})  # first: the page needs it right away
            try:
                await self.start_agent()
            except Exception as e:
                await self.send({"type": "error", "text": f"Agent failed to start: {e}"})
            await self.send_status()
            watcher = asyncio.create_task(self.watch_tasks())
            while not self.closed:  # a failed send means the page is gone
                raw = await self.ws.receive_text()
                try:
                    msg = json.loads(raw)
                except ValueError:
                    continue
                try:
                    async with self.lock:
                        await self.handle(msg)
                except Exception as e:
                    await self.send({"type": "error", "text": f"{type(e).__name__}: {e}"})
        except (WebSocketDisconnect, WebSocketGone):
            pass
        finally:
            self.closed = True
            if watcher:
                watcher.cancel()
            self.deny_all()
            if self.turn and not self.turn.done():
                self.turn.cancel()
                try:
                    await self.turn
                except BaseException:
                    pass
            await self.stop_agent()
            projects.remove_if_empty(self.project)


def _project_path(project: str) -> Path:
    if not projects.exists(project):
        raise HTTPException(404, "No such project")
    return projects.project_dir(project)


SERVED = ("media", "output", ".lev/cache/previews")  # folders /api/file may read


def _project_file(project: str, path: str, folders: tuple[str, ...] = SERVED) -> Path:
    """A file inside one of the project's served folders (nothing else is served)."""
    root = _project_path(project).resolve()
    p = (root / path).resolve()
    if not any(p.is_relative_to(root / d) for d in folders) or not p.is_file():
        raise HTTPException(404, "No such file")
    return p


def _thumb(project: str, path: str, t: float | None = None) -> Path:
    src = _project_file(project, path)  # media/, output/, and the cut previews (the canvas's version cards)
    st = src.stat()
    key = hashlib.sha1(f"{path}|{st.st_size}|{st.st_mtime}".encode()).hexdigest()[:16]  # this version of the file
    at = "" if t is None else f"@{t:.2f}"  # the timeline asks for the frame at a segment's in point
    rel = src.relative_to(_project_path(project).resolve())
    folder = _project_path(project) / ".lev" / "cache" / "thumbs" / rel  # one folder per file: old versions
    out = folder / f"{key}{at}.jpg"                                      # get replaced, removed files swept
    if out.exists():                                                     # (media_index._clean_thumbs)
        return out
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.jpg"):  # thumbnails of an older version of this file
        if not old.name.startswith(key):
            old.unlink(missing_ok=True)
    tmp = out.with_name(f"{key}{at}.tmp.jpg")
    first = ["-ss", f"{t:.2f}"] if t is not None else ["-ss", "1"]  # 1s in skips black first frames
    for seek in (first, []):  # short clips and images need no seek
        r = machine.run(["ffmpeg", "-v", "error", "-y", *seek, "-i", str(src), "-frames:v", "1",
                         "-vf", "scale=480:-2", str(tmp)], capture_output=True, timeout=60)
        if r.returncode == 0 and tmp.exists() and tmp.stat().st_size:
            tmp.rename(out)
            return out
    tmp.unlink(missing_ok=True)
    raise HTTPException(404, "No picture in this file")


PREVIEW_SECONDS = 6  # one wall clip
PREVIEW_SEGMENTS = 4  # clips cut from different points of a long video, so a few videos can fill a wall


def _duration(src: Path) -> float:
    r = machine.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                    capture_output=True, text=True, timeout=30, encoding="utf-8", errors="replace")
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


_preview_locks: dict[Path, threading.Lock] = {}


def _preview(project: str, path: str, seg: int, fmt: str = "mp4") -> Path:
    """A small silent clip for the home video wall: 480 px wide, PREVIEW_SECONDS long, starting at
    seg/PREVIEW_SEGMENTS of the video; cached in .lev/cache/previews/ (keyed by size + mtime).
    fmt: mp4 (H.264, plays everywhere) or webm (VP9, for browsers without H.264)."""
    fmt = "webm" if fmt == "webm" else "mp4"
    src = _project_file(project, path, ("media", "output"))  # not the cut previews in .lev/cache/previews/
    st = src.stat()
    seg = max(0, min(PREVIEW_SEGMENTS - 1, seg))
    key = hashlib.sha1(f"{path}|{st.st_size}|{st.st_mtime}".encode()).hexdigest()[:16]
    rel = src.relative_to(_project_path(project).resolve())
    folder = _project_path(project) / ".lev" / "cache" / "previews" / rel
    out = folder / f"{key}-{seg}.{fmt}"
    if out.exists():
        return out
    with _preview_locks.setdefault(out, threading.Lock()):  # two tabs asking for the same clip: make it once
        if out.exists():
            return out
        return _make_preview(src, folder, key, seg, fmt, out)


def _make_preview(src: Path, folder: Path, key: str, seg: int, fmt: str, out: Path) -> Path:
    for old in folder.glob("*.*"):  # clips of an older version of this file
        if not old.name.startswith(key):
            old.unlink(missing_ok=True)
    folder.mkdir(parents=True, exist_ok=True)
    dur = _duration(src)
    start = dur * seg / PREVIEW_SEGMENTS if dur > PREVIEW_SECONDS * 2 else 0
    tmp = out.with_name(f"{key}-{seg}.tmp.{fmt}")
    enc = (["-c:v", "libvpx-vp9", "-deadline", "realtime", "-cpu-used", "8", "-crf", "38", "-b:v", "0"] if fmt == "webm"
           else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-movflags", "+faststart"])
    r = machine.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.2f}", "-i", str(src), "-t", str(PREVIEW_SECONDS),
                     "-an", "-vf", "scale=480:-2,fps=25", *enc, "-pix_fmt", "yuv420p", str(tmp)],
                    capture_output=True, timeout=120)
    if r.returncode == 0 and tmp.exists() and tmp.stat().st_size:
        tmp.rename(out)
        return out
    tmp.unlink(missing_ok=True)
    raise HTTPException(404, "No video in this file")


def _reel() -> list[dict]:
    """The home page's screening room: every finished video of every project (lev/works.py), newest first; the
    videos of one project's group (episodes, versions for other platforms) sit together, where the newest of
    them is. Each also has its project's category."""
    cats = {p["id"]: p.get("category") for p in projects.list_projects()}
    out, at = [], {}
    for w in works.all_works():
        key = (w["project"], w.get("group") or f"#{w['id']}")
        if key not in at:
            at[key] = len(out)
            out.append([])
        out[at[key]].append({**w, "category": cats.get(w["project"])})
    return [w for grp in out for w in grp]


def _wall_videos() -> list[dict]:
    """Every playable finished video (newest first); if there are few, footage from media/ too."""
    def collect(folder: str) -> list[dict]:
        out = []
        for p in projects.list_projects():
            d = Path(p["path"]) / folder
            if not d.is_dir():
                continue
            for f in d.iterdir():
                if f.is_file() and not f.name.startswith(".") and f.suffix.lower() in projects.PLAYABLE_EXTS:
                    out.append({"project": p["id"], "path": f"{folder}/{f.name}", "mtime": f.stat().st_mtime})
        return sorted(out, key=lambda v: v["mtime"], reverse=True)
    vids = collect("output")
    if len(vids) < 6:
        vids += collect("media")
    return [{"project": v["project"], "path": v["path"]} for v in vids[:40]]


async def _room(request: Request, lang: str = "en") -> int | None:
    """Bytes an upload may still take under the hosted storage cap (None: no cap); 413 if it can't fit."""
    size = int(request.headers.get("content-length") or 0)
    try:
        await run_in_threadpool(quota.check, lang, size / 2**20)
    except quota.QuotaError as e:
        raise HTTPException(413, {"detail": str(e), "code": "storage_full"})
    return quota.room_bytes()


async def _receive(request: Request, f, room: int | None, lang: str = "en") -> None:
    """Write the request body into f, stopping with 413 past `room` bytes."""
    got = 0
    async for chunk in request.stream():
        got += len(chunk)
        if room is not None and got > room:
            raise HTTPException(413, {"detail": quota.message(lang, quota.LIMIT_MB), "code": "storage_full"})
        f.write(chunk)
    quota.forget()


def create_app() -> FastAPI:
    app = FastAPI(title="开拍")
    if hosted.ON:  # one user's 开拍 on a hosted server (lev/hosted): no updating, no setting up the computer
        app.add_middleware(hosted.Guard)
    projects.sweep_drafts()  # home page uploads that never started
    threading.Thread(target=system.detect, daemon=True).start()  # what this computer has (lev/system.py)
    threading.Thread(target=schedules.loop, daemon=True).start()  # workflows that run every day (lev/schedules.py)
    telemetry.upload_soon()  # usage data, at most once a day, installed builds only (lev/telemetry.py)

    # ---- providers and models (lev/core/providers.py); keys go in, never come out ----

    def _p(fn, *a, **kw):
        try:
            return fn(*a, **kw)
        except providers.ProviderError as e:
            raise HTTPException(400, str(e))

    @app.get("/api/providers")
    def providers_list():
        return {"current": providers.current(), "providers": providers.list_providers()}

    @app.put("/api/providers/{pid}")
    async def providers_save(pid: str, request: Request):
        body = await request.json()
        fields = {k: body[k] for k in ("name", "base_url", "api_key", "models") if k in body}
        return _p(providers.save_provider, pid, **fields)

    @app.delete("/api/providers/{pid}")
    def providers_remove(pid: str):
        _p(providers.remove_provider, pid)
        return {"ok": True}

    @app.get("/api/providers/{pid}/models")
    def providers_remote(pid: str):
        return {"models": _p(providers.remote_models, pid)}

    @app.post("/api/providers/{pid}/test")
    async def providers_test(pid: str, request: Request):
        body = await request.json()
        return await run_in_threadpool(providers.test, pid, str(body.get("model") or ""))

    @app.post("/api/providers/select")
    async def providers_select(request: Request):
        body = await request.json()
        return _p(providers.select, str(body.get("provider") or ""), str(body.get("model") or ""))

    @app.get("/api/changelog")
    def changelog():
        try:
            return {"entries": json.loads(CHANGELOG.read_text(encoding="utf-8"))}
        except (OSError, ValueError):
            return {"entries": []}

    @app.get("/api/version")
    def version():
        return update.version()

    @app.get("/api/update/check")
    async def update_check():
        return await run_in_threadpool(update.check)

    @app.post("/api/update")
    def update_start():
        try:
            update.start()
        except update.UpdateError as e:
            raise HTTPException(409, {"code": e.code, "detail": e.detail})
        return {"started": True}

    @app.get("/api/update/status")
    def update_status():
        return update.status()

    # ---- plugins (lev/plugins: the kernel; this is only the web side) ----
    plugin_jobs: dict[str, dict] = {}  # name -> {state: running|done|failed, log: [...], error?}

    def plugin_error(e: Exception):
        return HTTPException(400, {"detail": str(e)})

    # ---- this computer (lev/system.py): hardware, tools, logins, keys (masked) and what 开拍 can set up ----

    @app.get("/api/system")
    def system_info(fresh: bool = False):
        info = system.detect() if fresh else system.cached()
        return {**info, "suggestions": system.suggestions(info), "hosted": hosted.ON}

    @app.post("/api/system/apply")
    def system_apply(body: dict):
        """Keys are set right away; plugin installs run as install jobs (progress on the market cards)."""
        ids = body.get("ids")
        todo = [s for s in system.suggestions() if ids is None or s["id"] in ids]
        installs = [s["plugin"] for s in todo if s["kind"] == "install"]
        log: list[str] = []
        results = system.apply([s["id"] for s in todo if s["kind"] != "install"], log.append)
        if installs:
            if any(j["state"] == "running" for j in plugin_jobs.values()):
                raise HTTPException(409, {"detail": "busy"})
            jobs = {n: {"state": "queued", "log": []} for n in installs}
            plugin_jobs.update(jobs)

            def work():
                for n, job in jobs.items():
                    job["state"] = "running"
                    try:
                        plugins.install(n, log=job["log"].append)  # also sets the keys found here
                        job["state"] = "done"
                    except Exception as e:  # noqa: BLE001
                        job.update(state="failed", error=str(e))
            threading.Thread(target=work, daemon=True).start()
        return {"results": results, "installing": installs, "log": log}

    @app.get("/api/plugins")
    def plugin_list():
        try:
            market = plugins.market()
        except plugins.PluginError:
            market = []
        return {"installed": plugins.list_plugins(), "market": market, "jobs": plugin_jobs}

    @app.post("/api/plugins/{name}/enabled")
    def plugin_enable(name: str, body: dict):
        try:
            plugins.set_enabled(name, bool(body.get("enabled")))
        except plugins.PluginError as e:
            raise plugin_error(e)
        return {"ok": True}

    @app.post("/api/plugins/{name}/env")
    def plugin_env(name: str, body: dict):
        try:
            plugins.set_env(name, str(body.get("var", "")), str(body.get("value", "")).strip())
        except plugins.PluginError as e:
            raise plugin_error(e)
        return {"ok": True}

    @app.post("/api/plugins/{name}/install")
    def plugin_install(name: str):
        if any(j["state"] == "running" for j in plugin_jobs.values()):
            raise HTTPException(409, {"detail": "busy"})
        job = plugin_jobs[name] = {"state": "running", "log": []}

        def work():
            try:
                plugins.install(name, log=job["log"].append)
                job["state"] = "done"
            except Exception as e:  # noqa: BLE001
                job.update(state="failed", error=str(e))
        threading.Thread(target=work, daemon=True).start()
        return {"started": True}

    @app.delete("/api/plugins/{name}")
    def plugin_remove(name: str):
        try:
            plugins.uninstall(name)
        except plugins.PluginError as e:
            raise plugin_error(e)
        plugin_jobs.pop(name, None)
        return {"ok": True}

    # ---------- workflows (lev/workflows.py): made and changed by talking to the agent; the page lists, runs, deletes ----------

    def _run_view(r: dict) -> dict:
        """A run for the page: inputs as file names or text, outputs as files of its project or text, the end of
        its log when it failed."""
        home = Path((r.get("project") or {}).get("path") or "/nonexistent")

        def short(v):
            if isinstance(v, list):
                return [short(x) for x in v]
            return Path(v).name if isinstance(v, str) and Path(v).is_absolute() else str(v)

        outs = []
        for k, v in (r.get("outputs") or {}).items():
            for x in v if isinstance(v, list) else [v]:
                f = Path(str(x))
                if f.is_absolute() and home in f.parents and f.is_file():
                    outs.append({"name": k, "path": f.relative_to(home).as_posix()})
                else:
                    outs.append({"name": k, "text": str(x)})
        view = {k: r.get(k) for k in ("id", "workflow", "status", "queued", "started", "finished", "seconds",
                                       "cost_usd", "max_cost_usd", "error", "notes", "project")}
        view.update(inputs={k: short(v) for k, v in (r.get("inputs") or {}).items()}, outputs=outs)
        if r.get("status") == "failed":
            try:
                view["log_tail"] = Path(r.get("log") or "").read_text(encoding="utf-8",
                                                                       errors="replace").splitlines()[-15:]
            except OSError:
                pass
        return view

    def wf_error(e: Exception) -> HTTPException:
        return HTTPException(400, {"detail": str(e)})

    @app.get("/api/workflows")
    def workflow_list():
        workflows.sweep_uploads()
        return {"workflows": workflows.list_all(), "runs": [_run_view(r) for r in workflows.runs(30)],
                "schedules": [{**x, "next": (n.isoformat(timespec="minutes") if (n := schedules.next_run(x)) else None)}
                              for x in schedules.schedules()]}

    @app.delete("/api/workflows/{name}")
    def workflow_delete(name: str):
        try:
            workflows.delete(name)
        except workflows.WorkflowError as e:
            raise wf_error(e)
        return {"ok": True}

    @app.put("/api/workflows/upload")
    async def workflow_upload(name: str, request: Request):
        room = await _room(request)
        folder = workflows.UPLOADS_DIR / secrets.token_hex(6)
        folder.mkdir(parents=True, exist_ok=True)
        dst = folder / _safe_name(name)
        try:
            with open(dst, "wb") as f:
                await _receive(request, f, room)
        except HTTPException:
            dst.unlink(missing_ok=True)
            raise
        return {"path": str(dst), "size": dst.stat().st_size}

    @app.post("/api/workflows/{name}/run")
    def workflow_run(name: str, body: dict, lang: str = "en"):
        try:
            quota.check(lang)
        except quota.QuotaError as e:
            raise HTTPException(413, {"detail": str(e), "code": "storage_full"})
        try:
            wf = workflows.load(name)
            kinds = {x["name"]: x["kind"] for x in wf["inputs"]}
            items = body.get("runs") if isinstance(body.get("runs"), list) else []
            if not items:
                raise workflows.WorkflowError("Nothing to run.")
            if len(items) > workflows.MAX_RUNS:
                raise workflows.WorkflowError(f"At most {workflows.MAX_RUNS} runs at once.")
            up = workflows.UPLOADS_DIR.resolve()
            for item in items:
                item = item if isinstance(item, dict) else {}
                for k, v in item.items():  # the page can only use files it uploaded, not others on this computer
                    if kinds.get(k, "text") != "text":
                        for f in v if isinstance(v, list) else [v]:
                            if up not in Path(str(f)).resolve().parents:
                                raise workflows.WorkflowError(f"Input {k!r}: upload the file first.")
                workflows.resolve_inputs(wf, item)
            recs = [workflows.queue(wf["name"], item) for item in items]
        except workflows.WorkflowError as e:
            raise wf_error(e)
        for rec in recs:
            workflows.start(rec)
        return {"runs": [r["id"] for r in recs]}

    # ---- usage data (lev/telemetry.py) ----

    @app.get("/api/telemetry")
    def telemetry_get():
        st = telemetry.settings()
        return {"enabled": telemetry.enabled(), "uploads": telemetry.uploads(),
                "sent": st.get("sent"), "notified": bool(st.get("notified"))}

    @app.post("/api/telemetry")
    def telemetry_set(body: dict):
        if isinstance(body.get("enabled"), bool):
            telemetry.set_enabled(body["enabled"])
        if body.get("notified"):
            telemetry.set_notified()
        return telemetry_get()

    @app.get("/api/telemetry/report")
    def telemetry_report():
        return telemetry.report()

    # ---- first run: the welcome steps and the tutorial (lev/tutorial) ----
    tutorial_job: dict = {}

    @app.get("/api/onboarding")
    def onboarding_get():
        return projects.onboarding()

    @app.post("/api/onboarding")
    def onboarding_set(body: dict):
        done = datetime.now().astimezone().isoformat(timespec="seconds") if body.get("done") else None
        return projects.set_onboarding(done=done)

    @app.post("/api/guide/samples")
    def guide_samples(project: str, lang: str = "en"):
        workdir = _project_path(project)
        try:
            files = guide.add_to(workdir)
        except guide.GuideError as e:
            raise HTTPException(504, {"detail": str(e)})
        # look at the new files in the background, like uploads, so they're ready when the first turn starts
        threading.Thread(target=media_index.sync, args=(workdir, lang if lang in LANGS else "en"), daemon=True).start()
        return {"files": files, "credit": guide.CREDIT}

    @app.get("/api/tutorials")
    def tutorials_list():
        try:
            items = tutorial.available()
        except tutorial.TutorialError:
            items = []
        return {"tutorials": items, "job": tutorial_job}

    @app.post("/api/tutorials/install")
    def tutorials_install(body: dict):
        if tutorial_job.get("state") == "running":
            raise HTTPException(409, {"detail": "busy"})
        lang = body.get("lang") if body.get("lang") in LANGS else "en"
        key = body.get("id") or None
        try:
            tutorial.find(key)
        except tutorial.TutorialError as e:
            raise HTTPException(400, {"detail": str(e)})
        tutorial_job.clear()
        tutorial_job.update(state="running", id=key, file=None, done=0, total=0)

        def progress(name: str, done: int, total: int) -> None:
            tutorial_job.update(file=name if done < total else None, done=done, total=total)

        def work():
            try:
                p = tutorial.install(key, lang, progress)
                tutorial_job.update(state="done", project=p["id"], file=None)
            except Exception as e:  # noqa: BLE001
                tutorial_job.update(state="failed", error=str(e), file=None)
        threading.Thread(target=work, daemon=True).start()
        return {"started": True}

    # ---- the video craft knowledge base (lev/knowledge.py): the map, a note, search ----

    def _kl(lang: str) -> str:
        return "zh" if lang == "zh" else "en"

    @app.get("/api/knowledge/graph")
    def knowledge_graph(lang: str = "en"):
        from .. import knowledge

        return knowledge.graph(_kl(lang))

    @app.get("/api/knowledge/note")
    def knowledge_note(ref: str, lang: str = "en"):
        from .. import knowledge

        try:
            return knowledge.read(ref, _kl(lang), 80_000)
        except knowledge.KnowledgeError as e:
            raise HTTPException(404, str(e))

    @app.get("/api/knowledge/search")
    def knowledge_search(q: str, lang: str = "en", where: str = "all", topic: str = ""):
        from .. import knowledge

        where = where if where in ("all", "notes", "sources") else "all"
        return {"results": knowledge.search(q[:300], _kl(lang), where, topic if topic in knowledge.TOPICS else "", 24)}

    @app.get("/api/projects")
    def project_list():
        projects.sweep_drafts()
        return {"projects": projects.list_projects()}

    @app.get("/api/works")
    def works_list(project: str | None = None, all: bool = False):
        if project:
            shown = {(s.get("project"), s.get("file")): i for i, s in ideas.samples().items()}
            return {"works": [{**w, "sample_of": shown.get((project, w["file"]))}
                              for w in works.list_works(_project_path(project), all)]}
        return {"works": _reel()}

    @app.put("/api/works")
    async def works_update(project: str, request: Request):
        body = await request.json()
        path = _project_path(project)
        fields = {k: body[k] for k in ("title", "group", "cover", "idea", "final") if k in body}

        def run():
            w = works.update(path, str(body.get("video") or ""), **fields)
            if body.get("sample"):  # show it as the example of an idea (the home page plays it)
                ideas.set_sample(str(body.get("sample")), project, w["file"])
            elif body.get("sample") is False and w.get("idea"):  # no longer the example (only if it is it)
                if ideas.find(w["idea"]).get("sample") == {"project": project, "file": w["file"]}:
                    ideas.set_sample(w["idea"], None)
            return w
        try:
            return await run_in_threadpool(run)
        except (works.WorksError, ideas.IdeaError, ValueError) as e:
            raise HTTPException(400, str(e))

    @app.get("/api/ideas")
    def ideas_list():
        return {"ideas": ideas.list_ideas()}

    @app.post("/api/ideas/use")
    async def ideas_use(project: str, request: Request):
        body = await request.json()
        _project_path(project)
        try:
            return await run_in_threadpool(ideas.attach, project, str(body.get("id") or ""))
        except (ideas.IdeaError, projects.ProjectError) as e:
            raise HTTPException(400, str(e))

    @app.post("/api/ideas/keep")
    async def ideas_keep(request: Request):
        body = await request.json()
        try:
            r = await run_in_threadpool(ideas.keep, str(body.get("id") or ""), str(body.get("name") or "") or None,
                                        bool(body.get("replace")), "zh" if body.get("lang") == "zh" else "en")
        except (ideas.IdeaError, ValueError) as e:
            raise HTTPException(400, str(e))
        return {"workflow": r["workflow"]["name"], "replaced": r["replaced"], "installed": r["installed"],
                "not_ready": r["not_ready"]}

    @app.get("/api/ideas/sample")
    def ideas_sample(id: str):
        try:
            f = ideas.find(id).get("sample_file")
        except ideas.IdeaError as e:
            raise HTTPException(404, str(e))
        if not f or not Path(f).is_file():
            raise HTTPException(404, "This idea has no example video.")
        return FileResponse(f, headers={"Cache-Control": "max-age=3600"})

    @app.get("/api/memory")
    def memory_list():
        return {"memories": [{k: e[k] for k in ("name", "text", "updated")} for e in memory.entries()],
                "dir": str(memory.DIR)}

    @app.put("/api/memory")
    async def memory_put(request: Request):
        body = await request.json()
        was = str(body.get("was") or "")
        try:
            e, new = memory.save(str(body.get("text") or ""), str(body.get("name") or was))
            if was and memory.name_of(was).lower() != e["name"].lower() and memory.find(was):
                memory.remove(was)
        except memory.MemoryError_ as err:
            raise HTTPException(400, str(err))
        return {"memory": {k: e[k] for k in ("name", "text", "updated")}, "new": new}

    @app.delete("/api/memory")
    def memory_delete(name: str):
        try:
            memory.remove(name)
        except memory.MemoryError_ as err:
            raise HTTPException(404, str(err))
        return {"ok": True}

    @app.delete("/api/projects/{pid}")
    def project_delete(pid: str):
        try:
            projects.delete(pid)
        except FileNotFoundError:
            raise HTTPException(404, "No such project")
        quota.forget()
        return {"ok": True}

    @app.get("/api/storage")
    def storage():
        return quota.status()

    @app.get("/api/allowance")
    def trial_allowance():
        """{limit_usd, spent_usd, shared}: the trial allowance on the server's shared key (limit_usd 0: none)."""
        return allowance.status()

    @app.post("/api/projects")
    def project_new(draft: bool = False):
        projects.sweep_drafts()
        return projects.new_project(draft)

    @app.get("/api/thumb")
    def thumb(project: str, path: str, t: float | None = None):
        if t is not None and not (0 <= t < 1e6):
            raise HTTPException(400, "Bad t")
        return FileResponse(_thumb(project, path, t), headers={"Cache-Control": "max-age=86400"})

    @app.get("/api/wall")
    def wall():
        return {"videos": _wall_videos(), "segments": PREVIEW_SEGMENTS}

    @app.get("/api/preview")
    def preview(project: str, path: str, seg: int = 0, fmt: str = "mp4"):
        out = _preview(project, path, seg, fmt)
        return FileResponse(out, media_type=f"video/{out.suffix[1:]}",
                            headers={"Cache-Control": "max-age=86400"})

    @app.get("/api/media")
    def media(project: str):
        return {"folder": "media", "files": media_files(_project_path(project))}

    @app.delete("/api/media")
    def media_delete(project: str, name: str):
        path = _project_path(project)
        if not projects.is_draft(project):  # only files just added on the home page; media/ is the user's
            raise HTTPException(403, "Only a project that hasn't started yet")
        f = path / "media" / _safe_name(name)
        if not f.is_file():
            raise HTTPException(404, "No such file")
        f.unlink()
        return {"ok": True}

    @app.get("/api/cuts")
    def cut_versions(project: str):
        return {"versions": cut.versions(_project_path(project))}

    @app.get("/api/cut")
    def cut_version(project: str, v: str | None = None):
        path = _project_path(project)
        try:
            c = cut.load(path, v)
        except cut.CutError as e:
            raise HTTPException(404, str(e))
        if c.get("captions") == "auto":  # subtitles made from the transcripts: work out the lines for the desk
            c["captions"] = [{k: x[k] for k in ("start", "end", "text")} for x in cut.auto_captions(path, c)]
            c["captions_auto"] = True
        return c

    @app.get("/api/tutorial")
    def project_tutorial(project: str):
        """A tutorial project's suggestions and guide steps (.lev/tutorial.json, written by lev/tutorial)."""
        try:
            return json.loads((_project_path(project) / ".lev" / "tutorial.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    @app.get("/api/sessions")
    def session_records(project: str):
        """Every saved conversation of the project, oldest first, with all its turns (the canvas)."""
        return {"sessions": sessions.load_all(_project_path(project))}

    @app.get("/api/agents/live")
    async def agents_live(project: str, request: Request):
        """The project's background agents, live (see the module docstring)."""
        _project_path(project)
        watch = tasks.Watch(project)

        def sse(kind: str, data) -> str:
            return f"event: {kind}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

        async def stream():
            yield sse("snapshot", await run_in_threadpool(watch.snapshot))
            beat = 0.0
            while not await request.is_disconnected():
                await asyncio.sleep(0.25)
                beat += 0.25
                for kind, data in await run_in_threadpool(watch.poll):
                    yield sse(kind, data)
                if beat >= 15:
                    beat = 0.0
                    yield ": still here\n\n"
        return StreamingResponse(stream(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.post("/api/agents/{tid}/stop")
    async def agent_stop(tid: str):
        try:
            return tasks.public(await run_in_threadpool(tasks.stop, tid))
        except tasks.TaskError as e:
            raise HTTPException(409, str(e))

    @app.get("/api/output")
    def output(project: str):
        return {"folder": "output", "files": list_files(_project_path(project) / "output")}

    indexing: set[asyncio.Task] = set()  # background media analysis started by uploads

    @app.put("/api/upload")
    async def upload(project: str, name: str, request: Request, lang: str = "en"):
        folder = _project_path(project) / "media"
        room = await _room(request, lang)
        folder.mkdir(exist_ok=True)
        dst = _unique(folder / _safe_name(name))
        tmp = folder / f".{dst.name}.uploading"  # hidden until complete
        try:
            with open(tmp, "wb") as f:
                await _receive(request, f, room, lang)
            if (folder / dst.name).exists():  # another upload took the name meanwhile
                dst = _unique(dst)
            tmp.rename(dst)
        finally:
            tmp.unlink(missing_ok=True)
        # look at the new file in the background, so it's ready when the next turn starts
        task = asyncio.create_task(asyncio.to_thread(media_index.sync, folder.parent, lang if lang in LANGS else "en"))
        indexing.add(task)
        task.add_done_callback(indexing.discard)
        return {"name": dst.name, "size": dst.stat().st_size}

    @app.get("/api/file")
    def file(project: str, path: str, download: bool = False):
        p = _project_file(project, path)
        return FileResponse(p, filename=p.name if download else None)

    @app.websocket("/ws")
    async def ws_endpoint(ws: WebSocket):
        await ws.accept()
        pid = ws.query_params.get("project", "")
        project = projects.open_project(pid) if pid and projects.exists(pid) \
            else projects.new_project()
        await Connection(ws, project, ws.query_params.get("lang", "en")).serve()

    if DIST.is_dir():
        app.mount("/", Web(directory=DIST, html=True), name="web")
    else:
        @app.get("/")
        def no_build():
            return HTMLResponse("<p>Frontend not built. Run <code>npm run build</code> in web/.</p>")

    return app
