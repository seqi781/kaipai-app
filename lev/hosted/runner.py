"""Each user's own 开拍 (lev-web with their LEV_HOME), started on their first visit and stopped when idle.

A runner starts and stops one user's 开拍 and says where it answers:
    ProcessRunner  a local process on 127.0.0.1. NOT isolated: the agent runs shell commands as whoever runs
                   the gateway and can read every user's files. For trying hosted 开拍 out on your own computer.
    DockerRunner   one container per user (the server setup in the development repo's hosted/ builds the image
                   and the firewall): only that user's 开拍 home is mounted, capped memory, CPU and processes,
                   no privileges, no traffic between containers. It answers on 127.0.0.1:<port> here. Containers
                   outlive a gateway restart (an update): the new gateway takes over the ones still running.

The pool decides when: at most `max_running` at once; one with no open page or stream, no request for
`idle` seconds and no background agent or workflow run at work is stopped. When the pool is full the least
recently used such one makes room; if none can, the visitor is told to wait (Busy).
"""

import asyncio
import contextlib
import json
import os
import socket
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import httpx

from . import accounts, settings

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


def site_ideas() -> Path:
    """Ideas the site's admins put up for everyone (lev/ideas.py SITE_DIR), read-only in each user's 开拍."""
    folder = accounts.HOME / "ideas"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def trial_usd(uid: str, default_cents: int) -> str:
    """LEV_TRIAL_USD for this user's 开拍: the site's trial allowance on the shared keys (lev/core/allowance.py);
    admins have none (0: shared keys used freely)."""
    if accounts.is_admin(uid):
        return "0"
    return f"{settings.get('trial_cents', default_cents) / 100:g}"


class ProcessRunner:
    name = "process"

    def __init__(self, python: str = sys.executable, quota_mb: int = 0, trial_cents: int = 0):
        self.python = python
        self.quota_mb = quota_mb
        self.trial_cents = trial_cents
        self.procs: dict[str, asyncio.subprocess.Process] = {}

    async def start(self, uid: str) -> str:
        home = accounts.home_of(uid)
        home.mkdir(parents=True, exist_ok=True)
        port = _free_port()
        site = site_ideas()
        env = {**os.environ, "LEV_HOME": str(home), "LEV_HOSTED": "1",
               "LEV_QUOTA_MB": str(settings.get("quota_mb", self.quota_mb)), "LEV_SITE_IDEAS": str(site),
               "LEV_TRIAL_USD": trial_usd(uid, self.trial_cents),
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


class DockerRunner:
    name = "docker"
    LABEL = "kaipai.hosted"

    def __init__(self, image: str = "kaipai-user:latest", memory: str = "3g", cpus: str = "2",
                 network: str = "kaipai", user: int = 1000, pids: int = 1024, env_file: str = "",
                 quota_mb: int = 0, trial_cents: int = 0):
        self.quota_mb = quota_mb  # storage cap of each user's 开拍 (lev/hosted/quota.py)
        self.trial_cents = trial_cents  # trial allowance on the shared keys (lev/core/allowance.py)
        self.image, self.memory, self.cpus, self.network, self.user, self.pids = image, memory, cpus, network, user, pids
        self.env_file = env_file  # the server's shared model keys (LEV_<PROVIDER>_API_KEY …), given to every user
        self.running: set[str] = set()

    @staticmethod
    async def _docker(*args: str, check: bool = True) -> str:
        p = await asyncio.create_subprocess_exec("docker", *args, stdout=asyncio.subprocess.PIPE,
                                                 stderr=asyncio.subprocess.PIPE)
        out, err = await p.communicate()
        if check and p.returncode:
            raise StartError(f"docker {args[0]}: {err.decode(errors='replace')[-400:]}")
        return out.decode(errors="replace")

    @staticmethod
    def _name(uid: str) -> str:
        return f"kaipai-{uid}"

    def _own(self, home: Path) -> None:
        """The container runs as `user`; a home the gateway (root) made is handed over once."""
        if home.stat().st_uid == self.user:
            return
        for root, dirs, files in os.walk(home):
            for path in (root, *(os.path.join(root, f) for f in dirs + files)):
                with contextlib.suppress(OSError):
                    os.lchown(path, self.user, self.user)

    async def start(self, uid: str) -> str:
        home = accounts.home_of(uid)
        home.mkdir(parents=True, exist_ok=True)
        self._own(home)
        name = self._name(uid)
        await self._docker("rm", "-f", name, check=False)
        port = _free_port()
        args = ["run", "-d", "--rm", "--name", name, "--hostname", "kaipai",
                "--label", f"{self.LABEL}=1", "--label", f"kaipai.uid={uid}", "--label", f"kaipai.addr=127.0.0.1:{port}",
                "--network", self.network, "-p", f"127.0.0.1:{port}:8790",
                "--memory", self.memory, "--memory-swap", self.memory, "--cpus", self.cpus,
                "--pids-limit", str(self.pids), "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "--user", f"{self.user}:{self.user}", "-v", f"{home}:/data/lev",
                "-e", "LEV_HOME=/data/lev", "-e", "LEV_HOSTED=1",
                "-e", f"LEV_QUOTA_MB={settings.get('quota_mb', self.quota_mb)}",
                "-e", f"LEV_TRIAL_USD={trial_usd(uid, self.trial_cents)}",
                "-v", f"{site_ideas()}:/data/site-ideas:ro", "-e", "LEV_SITE_IDEAS=/data/site-ideas"]
        if self.env_file:
            args += ["--env-file", self.env_file]
        shared = accounts.HOME / "plugins"  # market plugins everyone shares, installed by the server's owner
        if shared.is_dir():
            args += ["-v", f"{shared}:/data/lev/plugins:ro"]
        await self._docker(*args, self.image, "lev-web", "--host", "0.0.0.0", "--port", "8790")
        self.running.add(uid)
        return f"127.0.0.1:{port}"

    def alive(self, uid: str) -> bool:
        return uid in self.running

    async def stop(self, uid: str) -> None:
        self.running.discard(uid)
        await self._docker("stop", "-t", "10", self._name(uid), check=False)

    async def running_now(self) -> dict[str, str]:
        """{uid: addr} of the containers running now (after a gateway restart, or one that stopped by itself)."""
        out = await self._docker("ps", "--filter", f"label={self.LABEL}=1", "--format",
                                 '{{.Label "kaipai.uid"}} {{.Label "kaipai.addr"}}', check=False)
        found = dict(line.split(" ", 1) for line in out.splitlines() if line.count(" ") == 1)
        self.running = set(found)
        return found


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

    async def adopt(self) -> None:
        """Take over the users' 开拍 still running from before (containers outlive a gateway restart)."""
        if hasattr(self.runner, "running_now"):
            for uid, addr in (await self.runner.running_now()).items():
                self.live[uid] = Instance(uid, addr)

    async def reap_forever(self) -> None:
        while True:
            await asyncio.sleep(60)
            if hasattr(self.runner, "running_now"):
                with contextlib.suppress(Exception):
                    await self.runner.running_now()
            for inst in list(self.live.values()):
                gone = not self.runner.alive(inst.uid)
                if gone or (self._idle_for(inst) > self.idle and not working(accounts.home_of(inst.uid))):
                    await self.stop(inst.uid)

    async def close(self, stop: bool = True) -> None:
        if stop:
            for uid in list(self.live):
                await self.stop(uid)
        await self.client.aclose()
