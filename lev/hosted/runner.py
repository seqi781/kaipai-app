"""Each user's own 开拍 (lev-web with their LEV_HOME), started on their first visit and stopped when idle.

A runner starts and stops one user's 开拍 and says where it answers:
    ProcessRunner  a local process on 127.0.0.1. NOT isolated: the agent runs shell commands as whoever runs
                   the gateway and can read every user's files. For trying hosted 开拍 out on your own computer.
    (containers, one per user, come with the server setup)

The pool decides when: at most `max_running` at once; one with no open page or stream, no request for
`idle` seconds and no background agent or workflow run at work is stopped. When the pool is full the least
recently used such one makes room; if none can, the visitor is told to wait (Busy).
"""

import asyncio
import json
import os
import socket
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import httpx

from . import accounts

READY_TIMEOUT = 90  # seconds for a user's 开拍 to answer after starting
BUSY_STATES = ("queued", "running")
BUSY_FRESH = 6 * 3600  # a task or run record saying "running" but untouched for longer doesn't keep it up


class Busy(RuntimeError):
    pass


class StartError(RuntimeError):
    pass


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def working(home: Path) -> bool:
    """A background agent or workflow run of this user is queued or at work (their records say so)."""
    now = time.time()
    for folder in (home / "tasks", home / "runs"):
        try:
            files = list(folder.glob("*.json"))
        except OSError:
            continue
        for f in files:
            try:
                if now - f.stat().st_mtime > BUSY_FRESH:
                    continue
                if json.loads(f.read_text(encoding="utf-8")).get("status") in BUSY_STATES:
                    return True
            except (OSError, ValueError, AttributeError):
                continue
    return False


class ProcessRunner:
    name = "process"

    def __init__(self, python: str = sys.executable):
        self.python = python
        self.procs: dict[str, asyncio.subprocess.Process] = {}

    async def start(self, uid: str) -> str:
        home = accounts.home_of(uid)
        home.mkdir(parents=True, exist_ok=True)
        port = _free_port()
        env = {**os.environ, "LEV_HOME": str(home), "LEV_HOSTED": "1",
               "GH_CONFIG_DIR": str(home / ".gh")}  # not the gateway owner's GitHub sign-in
        env.pop("LEV_HOSTED_HOME", None)
        log = open(home / "web.log", "ab")
        try:
            proc = await asyncio.create_subprocess_exec(
                self.python, "-m", "lev.server", "--host", "127.0.0.1", "--port", str(port),
                cwd=str(home), env=env, stdout=log, stderr=log, stdin=asyncio.subprocess.DEVNULL,
                start_new_session=True)
        finally:
            log.close()
        self.procs[uid] = proc
        return f"127.0.0.1:{port}"

    def alive(self, uid: str) -> bool:
        p = self.procs.get(uid)
        return bool(p and p.returncode is None)

    async def stop(self, uid: str) -> None:
        p = self.procs.pop(uid, None)
        if not p or p.returncode is not None:
            return
        p.terminate()
        try:
            await asyncio.wait_for(p.wait(), 10)
        except asyncio.TimeoutError:
            p.kill()
            await p.wait()


@dataclass
class Instance:
    uid: str
    addr: str  # host:port where this user's 开拍 answers
    started: float = field(default_factory=time.time)
    last: float = field(default_factory=time.monotonic)
    open: int = 0  # pages, streams and websockets open right now


class Pool:
    def __init__(self, runner, max_running: int = 4, idle: int = 1800):
        self.runner = runner
        self.max_running = max(1, max_running)
        self.idle = idle
        self.live: dict[str, Instance] = {}
        self.locks: dict[str, asyncio.Lock] = {}
        self.client = httpx.AsyncClient(timeout=5)

    def touch(self, uid: str, delta: int = 0) -> None:
        inst = self.live.get(uid)
        if inst:
            inst.last = time.monotonic()
            inst.open = max(0, inst.open + delta)

    def _idle_for(self, inst: Instance) -> float:
        return time.monotonic() - inst.last if inst.open == 0 else 0.0

    async def get(self, uid: str) -> Instance:
        lock = self.locks.setdefault(uid, asyncio.Lock())
        async with lock:
            inst = self.live.get(uid)
            if inst and self.runner.alive(uid):
                inst.last = time.monotonic()
                return inst
            self.live.pop(uid, None)
            if len(self.live) >= self.max_running:
                await self._make_room()
            addr = await self.runner.start(uid)
            try:
                await self._ready(uid, addr)
            except StartError:
                await self.runner.stop(uid)
                raise
            inst = self.live[uid] = Instance(uid, addr)
            return inst

    async def _ready(self, uid: str, addr: str) -> None:
        deadline = time.monotonic() + READY_TIMEOUT
        while time.monotonic() < deadline:
            if not self.runner.alive(uid):
                raise StartError(f"{uid}'s 开拍 stopped while starting (see {accounts.home_of(uid) / 'web.log'})")
            try:
                r = await self.client.get(f"http://{addr}/api/version")
                if r.status_code < 500:
                    return
            except httpx.HTTPError:
                pass
            await asyncio.sleep(0.5)
        raise StartError(f"{uid}'s 开拍 didn't answer within {READY_TIMEOUT} s")

    async def _make_room(self) -> None:
        quiet = [i for i in self.live.values()
                 if self._idle_for(i) > 300 and not working(accounts.home_of(i.uid))]
        if not quiet:
            raise Busy("full")
        oldest = min(quiet, key=lambda i: i.last)
        await self.stop(oldest.uid)

    async def stop(self, uid: str) -> None:
        self.live.pop(uid, None)
        await self.runner.stop(uid)

    async def reap_forever(self) -> None:
        while True:
            await asyncio.sleep(60)
            for inst in list(self.live.values()):
                gone = not self.runner.alive(inst.uid)
                if gone or (self._idle_for(inst) > self.idle and not working(accounts.home_of(inst.uid))):
                    await self.stop(inst.uid)

    async def close(self) -> None:
        for uid in list(self.live):
            await self.stop(uid)
        await self.client.aclose()
