"""开拍 command line (the first entry plugin).

Usage:
    lev                                   start in a new project
    lev -c                                continue the last project
    lev --resume NAME                     open project NAME (or /resume inside lev)
    lev "trim the first 10s of media/a.mp4"   run once and exit
    lev run WORKFLOW video=a.mp4          run a saved workflow with nobody watching (lev/workflows.py)

Projects live in ~/lev/projects/<name>/ (media/, output/, .lev/); see lev/projects.py.
Like Claude Code sessions: each launch starts a new project; empty ones are removed on exit.

Layout (similar to Claude Code):
    ...conversation scrolls above...
    ✻ Working… 12s                         <- spinner while the agent works
    ──────────────────────────────────────
    > your input                           <- input box
    ──────────────────────────────────────
      ▣ project · model · auto · ctx 3% · $0.08          <- status line
"""

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from prompt_toolkit.application import Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.filters import Condition
from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import ConditionalContainer, HSplit, Layout, VSplit, Window
from prompt_toolkit.layout.controls import BufferControl, FormattedTextControl
from prompt_toolkit.layout.dimension import Dimension
from prompt_toolkit.styles import Style

from . import machine, media_index, plugins, projects, system, sessions
from .naming import AutoNamer, first_words, name_from_output
from .core import ASKER, create_agent
from .display import format_call, format_result, short_tool

DIM, CYAN, RED, YELLOW, BOLD, ORANGE, RESET = (
    "\033[2m", "\033[36m", "\033[31m", "\033[33m", "\033[1m", "\033[38;5;209m", "\033[0m",
)
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".flv"}

COMMANDS = {
    "/help": "Show this help",
    "/resume": "List past projects · /resume N or NAME to open one",
    "/media": "List source videos in media/",
    "/output": "List finished videos in output/",
    "/bible": "The project's bible: people, products, places and look that stay the same in every shot",
    "/shots": "The shot list: every shot, who is making it, its takes, the one chosen · /shots all",
    "/memory": "What 开拍 remembers for every project (say \"remember …\" to add one; files in ~/lev/memory)",
    "/sessions": "Conversations saved in this project · /sessions ID shows one",
    "/plugins": "List plugins · market · install|remove|on|off NAME · key NAME VAR",
    "/setup": "What this computer has (hardware, tools, logins, keys) · /setup apply [ID…] uses what it found",
    "/model": "Choose the model from a list · /model PROVIDER [MODEL] · /model MODEL · key|add|models|test|remove",
    "/new": "Clear the conversation and start a new task",
    "/cost": "Show total cost of this session",
    "/exit": "Quit",
}
HELP = (
    f"{BOLD}Commands{RESET}\n"
    + "\n".join(f"  {name:<10} {desc}" for name, desc in COMMANDS.items())
    + "\nAnything else is sent to 开拍 as a request."
    + "\nNew line: Ctrl+J, Option+Enter, or end the line with \\ and press Enter."
)

STYLE = Style.from_dict({
    "rule": "#666666",
    "prompt": "bold",
    "status": "#888888",
    "status.mode": "#d7875f",
    "menu": "#888888",
    "menu.current": "#d7875f bold",
    "menu.title": "bold",
    "menu.head": "bold",
})


def command_matches(text: str) -> list[tuple[str, str]]:
    """Commands matching what's typed so far ("/h" -> /help). Only after "/"."""
    if not text.startswith("/") or " " in text or "\n" in text:
        return []
    return [(n, d) for n, d in COMMANDS.items() if n.startswith(text.lower())]


def show_sessions(workdir: Path, sid: str) -> None:
    """/sessions: the conversations saved in .lev/sessions/; /sessions ID: what happened in each turn."""
    if not sid:
        rows = sessions.list_sessions(workdir)
        if not rows:
            print("No saved conversations in this project yet.")
        for r in rows:
            first = r["first"].splitlines()[0] if r["first"] else ""
            print(f"  {r['id']}  {r['turns']:>3} turn(s)  {DIM}{first[:70]}{RESET}")
        return
    s = sessions.load(workdir, sid)
    if not s:
        print(f"{RED}No conversation {sid}. Try /sessions.{RESET}")
        return
    for t in s["turns"]:
        print(f"{BOLD}#{t.get('n')} > {t.get('request', '')}{RESET}")
        tools = [i for i in t.get("items", []) if i.get("kind") == "tool"]
        texts = [i["text"] for i in t.get("items", []) if i.get("kind") == "text"]
        if tools:
            print(f"{DIM}  {len(tools)} tool call(s): {', '.join(short_tool(i['name']) for i in tools[:6])}"
                  f"{'…' if len(tools) > 6 else ''}{RESET}")
        if texts:
            print(f"  {texts[-1].strip()[:300]}")
        made = t.get("made") or {}
        got = [*made.get("cuts", []), *made.get("outputs", []), *made.get("media", [])]
        if got:
            print(f"{CYAN}  made: {', '.join(got)}{RESET}")
        if t.get("status") != "done":
            print(f"{RED}  {t.get('status')}{': ' + t['error'][:200] if t.get('error') else ''}{RESET}")


class Spinner:
    """A one-line "✻ Working… 12s" indicator shown while the agent works."""

    FRAMES = "·✢✳✶✻✽✻✶✳✢"

    def __init__(self, enabled: bool):
        self.enabled = enabled
        self.task = None
        self.label = "Working"
        self.started = 0.0
        self.typed = None  # () -> str: what the user is typing mid-turn (TurnKeys), shown after the timer

    def start(self, label: str = "Working") -> None:
        self.label, self.started = label, time.monotonic()
        self.resume()

    def resume(self) -> None:
        """Show the spinner again, keeping the elapsed time."""
        if self.enabled and not self.task:
            self.task = asyncio.create_task(self._spin())

    async def _spin(self) -> None:
        i = 0
        while True:
            secs = int(time.monotonic() - self.started)
            frame = self.FRAMES[i % len(self.FRAMES)]
            typed = self.typed() if self.typed else None
            tail = "" if typed is None else f"  › {typed}" if typed else f"{DIM}  · type to add something · Esc to stop{RESET}"
            sys.stdout.write(f"\r\033[K{ORANGE}{frame} {self.label}…{RESET} {DIM}{secs}s{RESET}{tail}")
            sys.stdout.flush()
            i += 1
            await asyncio.sleep(0.12)

    def clear(self) -> None:
        if self.enabled:
            sys.stdout.write("\r\033[K")
            sys.stdout.flush()

    def stop(self) -> None:
        if self.task:
            self.task.cancel()
            self.task = None
        self.clear()

    def say(self, text: str) -> None:
        """Print a line above the spinner without garbling it."""
        self.clear()
        print(text)


class TurnKeys:
    """While the agent works (a real terminal, not Windows): what the user types is shown on the spinner line;
    Enter hands it to the agent mid-turn (agent.say), Esc or Ctrl+C stops the turn (agent.interrupt) and the
    conversation stays. A second Ctrl+C while it's stopping quits 开拍 as before."""

    def __init__(self, session: "Session"):
        self.session = session
        self.buf = ""
        self.on = False
        self.stopping = False
        self.saved = None
        self.decoder = None

    def start(self) -> None:
        try:
            import codecs
            import signal
            import termios
            import tty
        except ImportError:  # Windows: Ctrl+C quits as before
            return
        if not (sys.stdin.isatty() and sys.stdout.isatty()):
            return
        loop = asyncio.get_running_loop()
        fd = sys.stdin.fileno()
        self.saved = termios.tcgetattr(fd)
        tty.setcbreak(fd, termios.TCSANOW)  # keys one by one, not echoed; Ctrl+C still sends SIGINT; keeps what
        # was typed just before (the default TCSAFLUSH would drop it)
        self.decoder = codecs.getincrementaldecoder("utf-8")("ignore")
        loop.add_reader(fd, self._read)
        loop.add_signal_handler(signal.SIGINT, self._ctrl_c)
        self.on = True
        self.session.spinner.typed = lambda: self.buf

    def stop(self) -> None:
        if not self.on:
            return
        import signal
        import termios

        loop = asyncio.get_running_loop()
        fd = sys.stdin.fileno()
        loop.remove_reader(fd)
        loop.remove_signal_handler(signal.SIGINT)
        termios.tcsetattr(fd, termios.TCSADRAIN, self.saved)
        self.on = False
        self.session.spinner.typed = None

    def _read(self) -> None:
        data = self.decoder.decode(os.read(sys.stdin.fileno(), 1024))
        if data.startswith("\x1b"):
            if data == "\x1b":  # Esc alone (arrow keys etc. come as longer sequences: ignored)
                self._stop()
            return
        for ch in data:
            if ch in "\r\n":
                text, self.buf = self.buf.strip(), ""
                if text.startswith("/"):
                    self.session.spinner.say(f"{DIM}Commands work once this turn ends (Esc stops it).{RESET}")
                elif text and not self.stopping:
                    self.session.agent.say(text)
                    self.session.spinner.say(f"{DIM}> {text}  (passed on after the current step){RESET}")
            elif ch in "\x7f\x08":
                self.buf = self.buf[:-1]
            elif ch == "\x15":  # Ctrl+U
                self.buf = ""
            elif ch.isprintable():
                self.buf += ch

    def _ctrl_c(self) -> None:
        if self.stopping:  # stopping takes too long: quit as before
            self.stop()
            raise KeyboardInterrupt
        self._stop()

    def _stop(self) -> None:
        if self.stopping:
            return
        self.stopping = True
        self.buf = ""
        self.session.spinner.say(f"{YELLOW}Stopping… (Ctrl+C again to quit 开拍){RESET}")
        asyncio.ensure_future(self.session.agent.interrupt())


TASKS_ENDED = "\x00tasks-ended"  # what the input box returns when the task watcher closed it (Session.tell_tasks)


class Session:
    def __init__(self, project: dict, interactive: bool):
        self.agent = None
        self.cost = 0.0
        self.failed = False  # the last turn ended with an error (a one-shot `lev REQUEST` then exits with 1)
        self.info: dict = {}
        self.spinner = Spinner(enabled=interactive and sys.stdout.isatty())
        self.project = project
        self.workdir = Path(project["path"])
        self.namer = AutoNamer()  # names + categorizes a new project from the first request
        self.keys = TurnKeys(self) if self.spinner.enabled else None  # mid-turn: type to steer, Esc to stop
        self.box = None  # the input box (a real terminal): the task watcher closes it to start a turn
        self.busy = False  # a turn is with the agent
        self.noted: list[dict] = []  # ended tasks said to the agent mid-turn, not passed on yet (tasks.take)
        self.told: tuple[str, list[dict]] | None = None  # ended tasks taken for a turn of their own

    async def auto_name(self, request: str) -> None:
        self.project = first_words(self.project, request) or self.project  # at once; the model's short name follows
        info, cost = await self.namer.run(self.project, request, "en")
        self.cost += cost
        if info and info["id"] == self.project["id"]:
            self.project = info  # the status line shows the new name

    async def start_agent(self) -> None:
        # The agent works inside the project folder (media/, output/ are relative to it)
        self.agent = create_agent(str(self.workdir), self.ask)
        self.record = sessions.Recorder(self.workdir, "en")  # a new agent = a new conversation
        await self.agent.start()

    async def stop_agent(self) -> None:
        if self.agent:
            await self.agent.stop()
            self.agent = None

    async def switch_project(self, project: dict) -> None:
        await self.stop_agent()
        projects.remove_if_empty(self.project)
        self.project, self.workdir = project, Path(project["path"])
        self.namer.reset()
        await self.start_agent()
        await self.refresh_status()

    async def refresh_status(self) -> None:
        self.info = await self.agent.status()

    def status_line(self) -> FormattedText:
        parts = [f"▣ {self.project['name']}"]
        model = self.info.get("model") or self.info.get("core", "")
        if self.info.get("provider") not in (None, "claude"):
            model = f"{self.info['provider']}/{model}"
        parts.append(f"开拍 · {model}")
        ctx = self.info.get("context_pct")
        if ctx is not None:
            parts.append(f"ctx {ctx:.0f}%")
        parts.append(f"${self.cost:.4f}")
        return FormattedText([
            ("class:status", "  " + " · ".join(parts) + "   "),
            ("class:status.mode", f"⏵⏵ {self.info.get('mode', '')} mode"),
        ])

    async def handle(self, request: str, note: bool = False) -> None:
        # Tool calls are shown together with their result (so parallel calls stay paired);
        # while a tool runs, the spinner says which one.
        # note: 开拍 starts this turn itself; request is its message (background tasks ended), not the user's.
        pending: dict[str, tuple[str, dict]] = {}
        naming = (asyncio.create_task(self.auto_name(request)) if self.namer.wanted(self.project) and not note
                  else None)

        def progress(done: int, total: int, file: str) -> None:  # new media get looked at before the turn
            print(f"{DIM}  " + (f"looking at {total} new media file(s)…" if not done else f"indexed {file} ({done}/{total})")
                  + RESET, flush=True)

        await asyncio.to_thread(media_index.sync, self.workdir, "en", progress)  # keep .lev/index/ up to date
        self.spinner.start()
        if self.keys:
            self.keys.stopping = False
            self.keys.start()
        turn = self.record.turn(request, note)  # .lev/sessions/ (lev/sessions.py)
        stopped = True  # Ctrl+C / an exception: the turn is still written
        self.failed = False
        self.busy = True
        try:
            async for ev in self.agent.run(request):
                turn.event(ev)
                say = self.spinner.say
                if ev.kind == "text_start":
                    self.spinner.stop()  # streamed text and the spinner share the line
                    sys.stdout.write(f"{BOLD}⏺{RESET} ")
                    sys.stdout.flush()
                elif ev.kind == "text_delta":
                    sys.stdout.write(ev.text)
                    sys.stdout.flush()
                elif ev.kind == "text_end":
                    print()
                    self.spinner.resume()
                elif ev.kind == "text":
                    say(f"{BOLD}⏺{RESET} {ev.text}")
                elif ev.kind == "tool_call":
                    pending[ev.data.get("id", "")] = (ev.text, ev.data.get("input", {}))
                    self.spinner.label = f"Running {short_tool(ev.text)}"
                elif ev.kind == "tool_result":
                    name, args = pending.pop(ev.data.get("id", ""), (ev.data.get("name", ""), {}))
                    self.show_tool(name, args, ev.text, ev.data.get("is_error"))
                    self.spinner.label = "Working"
                elif ev.kind == "steer":
                    say(f"{DIM}  ↳ passed on: {ev.text[:80]}{RESET}")
                elif ev.kind == "note":
                    self.noted = []
                    say(f"{DIM}  ↳ passed on: background tasks ended{RESET}")
                elif ev.kind == "error":
                    self.failed = True
                    say(f"{RED}Error: {ev.text}{RESET}")
                elif ev.kind == "done":
                    cost = ev.data.get("cost_usd")
                    if cost is not None:
                        self.cost += cost
                    if ev.data.get("stopped"):
                        say(f"{YELLOW}Stopped. The conversation is still here: say what to do next.{RESET}")
            stopped = False
        finally:
            self.busy = False
            if self.noted:  # the turn ended before they were passed on: told in a turn of their own instead
                from . import tasks
                tasks.untake(self.noted)
                self.noted = []
            if self.keys:
                self.keys.stop()
            turn.finish(stopped=stopped)
            self.spinner.stop()
            for name, args in pending.values():  # calls that never got a result
                self.show_tool(name, args, "", False)
        old = self.project["name"]
        if naming:
            await naming
        # the agent names its finished video (output/<title>.mp4); the project takes that name
        info = name_from_output(self.project)
        if info:
            self.project = info
        if self.project["name"] != old:
            cat = f" ({self.project['category']})" if self.project.get("category") else ""
            print(f"{DIM}  project named: {self.project['name']}{cat}{RESET}")
        await self.refresh_status()

    async def watch_tasks(self) -> None:
        """Every few seconds: have background tasks started from this project ended? Then tell the agent."""
        from . import tasks
        while True:
            await asyncio.sleep(tasks.TELL_EVERY)
            try:
                await self.tell_tasks()
            except Exception:  # noqa: BLE001 — a failed check must never break the session
                pass

    def _idle(self) -> bool:
        """Waiting at an empty input box (nothing typed yet)."""
        app = self.box.app if self.box else None
        return bool(app and app.is_running and app.future and not app.future.done() and not self.box.buffer.text)

    async def tell_tasks(self) -> None:
        """Ended tasks this project started (tasks.take): mid-turn they're said to the agent (after its current
        step); at an empty input box, the box closes and a turn starts for them."""
        from . import tasks
        if not self.agent or self.noted or self.told or not (self.busy or self._idle()):
            return
        recs, left = await asyncio.to_thread(tasks.take, self.project["id"])
        if not recs:
            return
        text = tasks.notice(recs, left, "en")
        if self.busy:
            self.noted = recs
            self.agent.say(text, note=True)
            self.spinner.say(f"{DIM}  Background tasks: " + ("a question" if any(r.get("asking") for r in recs) else "ended")
                             + f", passed on after the current step{RESET}")
            return
        if self._idle():
            self.told = (text, recs)
            try:
                self.box.app.exit(result=TASKS_ENDED)
                return
            except Exception:  # noqa: BLE001 — the box was closing anyway
                self.told = None
        tasks.untake(recs)

    async def tell_turn(self) -> None:
        """The turn for ended tasks that the watcher closed the input box for."""
        from . import tasks
        if not self.told:
            return
        (text, recs), self.told = self.told, None
        print(f"{DIM}From background tasks you started:{RESET}")
        for r in recs:
            print(f"{DIM}  {tasks.line(r)[:160]}{RESET}")
            for a in r.get("asking") or []:
                print(f"{DIM}    asks: {a['q'][:200]}{RESET}")
        await self.handle(text, note=True)

    def show_tool(self, name: str, args: dict, result: str, is_error) -> None:
        color = RED if is_error else DIM
        self.spinner.say(f"{CYAN}⏺{RESET} {BOLD}{format_call(name, args)}{RESET}")
        lines = [l for l in result.strip().splitlines() if l.strip()][:3] if is_error \
            else (format_result(name, result) if result else [])
        for i, line in enumerate(lines):
            prefix = "  ⎿  " if i == 0 else "     "
            self.spinner.say(f"{color}{prefix}{line}{RESET}")

    async def command(self, line: str) -> bool:
        """Handle a slash command. Returns False when the session should end."""
        cmd = line.split()[0].lower()
        if cmd in ("/exit", "/quit"):
            return False
        if cmd == "/help":
            print(HELP)
        elif cmd == "/resume":
            await self.resume_command(line.split(maxsplit=1)[1:])
        elif cmd == "/media":
            list_videos(self.workdir / "media")
        elif cmd == "/output":
            list_videos(self.workdir / "output")
        elif cmd == "/bible":
            show_bible(self.workdir)
        elif cmd == "/shots":
            show_shots(self.workdir, line.split()[1:2] == ["all"])
        elif cmd == "/memory":
            show_memory()
        elif cmd == "/sessions":
            show_sessions(self.workdir, line.split()[1] if len(line.split()) > 1 else "")
        elif cmd == "/new":
            await self.agent.reset()
            self.record = sessions.Recorder(self.workdir, "en")
            await self.refresh_status()
            print("Started a new conversation.")
        elif cmd == "/cost":
            print(f"Session cost so far: ${self.cost:.4f}")
        elif cmd == "/plugins":
            await self.plugins_command(line.split()[1:])
        elif cmd == "/model":
            await self.model_command(line.split()[1:])
        elif cmd == "/setup":
            await self.setup_command(line.split()[1:])
        else:
            print(f"Unknown command: {cmd}. Type /help to see commands.")
        return True

    async def plugins_command(self, args: list[str]) -> None:
        """/plugins lists plugins; on|off NAME switches one; key NAME VAR sets a key (typed hidden)."""
        try:
            if not args:
                items = plugins.list_plugins()
                for p in items:
                    mark = {"ready": f"{CYAN}●{RESET}", "needs_key": f"{YELLOW}●{RESET}"}.get(p["status"], f"{DIM}○{RESET}")
                    label = {"ready": "on", "needs_key": "needs key", "disabled": "off"}[p["status"]]
                    name = (p["i18n"].get("en") or {}).get("name") or p["name"]
                    print(f"  {mark} {p['name']:<14} {label:<10} {DIM}{p['source']} · {name}: "
                          f"{(p['i18n'].get('en') or {}).get('description') or p.get('description') or ''}{RESET}")
                    for e in p["env"]:
                        state = f"set {e['masked']}" if e["set"] else f"{YELLOW}missing{RESET}"
                        url = f" {DIM}get one: {e['url']}{RESET}" if e.get("url") and not e["set"] else ""
                        print(f"      {e['name']}: {state}{url}")
                if not items:
                    print(f"{DIM}No plugins.{RESET}")
                print(f"{DIM}User plugins go in {plugins.USER_DIR}/<name>/.claude-plugin/plugin.json{RESET}")
                return
            if args[0] == "market" and len(args) == 1:
                for p in plugins.market():
                    info = p["i18n"].get("en") or {}
                    mark = f"{CYAN}installed{RESET}" if p["installed"] else f"{DIM}/plugins install {p['name']}{RESET}"
                    keys = f" {DIM}· needs {', '.join(e['name'] for e in p['env'])}{RESET}" if p["env"] else ""
                    if not p["installed"] and not p["fit"]["ok"]:
                        mark = f"{YELLOW}can't run here: " + "; ".join(
                            system.problem_text(x) for x in p["fit"]["problems"]) + RESET
                    print(f"  {BOLD}{p['name']:<12}{RESET} {info.get('name') or p['name']}: "
                          f"{info.get('description') or p.get('description') or ''}{keys}\n      {mark}")
                return
            if args[0] == "install" and len(args) == 2:
                print(f"Installing {args[1]} (this can take a few minutes)…")
                p = await asyncio.to_thread(plugins.install, args[1], lambda t: print(f"  {DIM}{t}{RESET}"))
                for e in p["env"]:
                    if not e["set"]:
                        url = f" (get one: {e['url']})" if e.get("url") else ""
                        print(f"{YELLOW}Needs {e['name']}{url}: /plugins key {p['name']} {e['name']}{RESET}")
            elif args[0] == "remove" and len(args) == 2:
                plugins.uninstall(args[1])
                print(f"Plugin {args[1]} removed.")
            elif args[0] in ("on", "off") and len(args) == 2:
                plugins.set_enabled(args[1], args[0] == "on")
                print(f"Plugin {args[1]} turned {args[0]}.")
            elif args[0] == "key" and len(args) == 3:
                import getpass
                value = (await asyncio.to_thread(getpass.getpass, f"  {args[2]} (empty to clear): ")).strip()
                plugins.set_env(args[1], args[2], value)
                print(f"{args[2]} {'saved' if value else 'cleared'} for {args[1]}.")
            else:
                print("Usage: /plugins · /plugins market · /plugins install|remove|on|off NAME · /plugins key NAME VAR")
                return
        except plugins.PluginError as e:
            print(f"{RED}{e}{RESET}")
            return
        # 插件在智能体启动时加载：重启智能体让改动生效
        await self.stop_agent()
        await self.start_agent()
        await self.refresh_status()
        print(f"{DIM}Plugins reloaded; the conversation was restarted.{RESET}")

    async def setup_command(self, args: list[str]) -> None:
        """/setup shows what this computer has and what 开拍 can set up from it; /setup apply [ID…] does it."""
        if args[:1] == ["apply"]:
            results = await asyncio.to_thread(system.apply, args[1:] or None, lambda t: print(f"  {DIM}{t}{RESET}"))
            if not results:
                print("Nothing to set up.")
                return
            ok = sum(r["ok"] for r in results)
            print(f"{CYAN}Set up {ok} of {len(results)}.{RESET}")
            if ok:
                await self.stop_agent()
                await self.start_agent()
                await self.refresh_status()
                print(f"{DIM}Plugins and models reloaded; the conversation was restarted.{RESET}")
            return
        if args:
            print("Usage: /setup · /setup apply [ID…]")
            return
        info = await asyncio.to_thread(system.detect)
        hw = info["hardware"]
        gb = lambda mb: f"{mb / 1024:.1f} GB" if mb else "?"  # noqa: E731
        gpus = ", ".join(f"{g['name']} ({gb(g['vram_mb'])})" for g in hw["gpus"]) or "none"
        print(f"{BOLD}Computer{RESET}  {hw['os']} {hw['arch']} · {hw['cpu']} · {hw['cores']} cores\n"
              f"          memory {gb(hw['ram_mb'])} ({gb(hw['ram_free_mb'])} free) · disk {gb(hw['disk_free_mb'])} free"
              f" · graphics card: {gpus}")
        print(f"{BOLD}Tools{RESET}")
        for tid, t in info["tools"].items():
            if t["found"]:
                where = "" if t["on_path"] else f" {YELLOW}(not on PATH: {t['path']}; 开拍 finds it anyway){RESET}"
                print(f"  {CYAN}●{RESET} {tid:<9} {DIM}{t['version']}{RESET}{where}")
                for why in t.get("missing") or []:
                    print(f"      {YELLOW}this ffmpeg can't do: {why}. Install a full ffmpeg "
                          f"(macOS: brew install ffmpeg-full){RESET}")
            else:
                print(f"  {DIM}○ {tid:<9} not installed · {t['for']}{RESET}")
        a = info["accounts"]
        claude = (f"{CYAN}logged in{RESET} ({a['claude']['how']}) — 开拍's Claude core uses this" if a["claude"]["logged_in"]
                  else f"{YELLOW}not logged in{RESET} — run `claude` once and log in to use the Claude core")
        codex = ("not installed" if not a["codex"]["installed"] else
                 f"logged in ({a['codex']['how']})" + (", has an OpenAI API key" if a["codex"]["api_key"] else "")
                 if a["codex"]["logged_in"] else "installed, not logged in")
        print(f"{BOLD}Logins{RESET}  Claude Code: {claude}\n        Codex: {codex}")
        print(f"{BOLD}API keys found{RESET}" + ("" if info["keys"] else f" {DIM}none{RESET}"))
        for k in info["keys"]:
            print(f"  {k['var']:<22} {k['masked']}  {DIM}{k['service']} · in {', '.join(k['from'])}{RESET}")
        todo = await asyncio.to_thread(system.suggestions, info)
        if not todo:
            print(f"{DIM}Nothing to set up: everything found is already in use.{RESET}")
            return
        print(f"{BOLD}开拍 can set up{RESET}")
        for t in todo:
            what = {"plugin_key": f"give plugin {t.get('plugin')} the key {t['var']}",
                    "provider_key": f"give model provider {t.get('provider')} the key {t['var']}",
                    "install": f"install plugin {t.get('plugin')} with the key {t['var']}"}[t["kind"]]
            print(f"  {t['id']:<34} {what} ({t['masked']}, from {t['from']})")
        print(f"{DIM}Do all: /setup apply · or some: /setup apply ID …{RESET}")

    async def model_command(self, args: list[str]) -> None:
        """/model: in a terminal a list of every provider's models to pick from (↑/↓, Enter), piped the list printed;
        /model PROVIDER [MODEL] or /model MODEL switches;
        /model key ID (typed hidden) · add ID URL [MODEL...] · models ID · test ID [MODEL] · remove ID."""
        from .core import providers as P

        usage = ("Usage: /model · /model PROVIDER [MODEL] · /model MODEL · /model key ID · "
                 "/model add ID URL [MODEL...] · /model models ID · /model test ID [MODEL] · /model remove ID")
        try:
            items = {x["id"]: x for x in P.list_providers()}
            if not args and sys.stdin.isatty():
                await self.pick_model(P, list(items.values()))
                return
            if not args:
                cur = {"provider": self.info.get("provider") or P.current()["provider"],
                       "model": self.info.get("model") or ""}
                for x in items.values():
                    on = x["id"] == cur["provider"]
                    mark = f"{CYAN}●{RESET}" if on else (f"{DIM}○{RESET}" if x["ready"] else f"{YELLOW}○{RESET}")
                    state = ("Claude login" if x["type"] == "claude" else f"key {x['key']}") if x["ready"] else \
                        f"{YELLOW}needs key{RESET}"
                    print(f"  {mark} {x['id']:<12} {x['name']['en']:<24} {state}  {DIM}{x['base_url']}{RESET}")
                    models = [f"{BOLD}{m['id']}{RESET}" if on and m["id"] == cur["model"] else m["id"]
                              for m in x["models"]]
                    if models:
                        print(f"      {DIM}models:{RESET} " + ", ".join(models))
                print(f"{DIM}{usage}{RESET}")
                return
            sub = args[0]
            if sub == "key" and len(args) == 2:
                import getpass
                value = (await asyncio.to_thread(getpass.getpass, f"  API key for {args[1]} (empty to clear): ")).strip()
                x = P.save_provider(args[1], api_key=value)
                print(f"Key {'saved' if value else 'cleared'} for {args[1]} {x['key']}.")
                return
            if sub == "add" and len(args) >= 3:
                P.save_provider(args[1], name=args[1], base_url=args[2], models=args[3:] or None)
                print(f"Added {args[1]}. Set its key with /model key {args[1]}, then /model {args[1]} MODEL.")
                return
            if sub == "models" and len(args) == 2:
                ids = await asyncio.to_thread(P.remote_models, args[1])
                print("  " + "\n  ".join(ids) if ids else f"{DIM}No models listed.{RESET}")
                print(f"{DIM}Use one: /model {args[1]} MODEL  (try it first: /model test {args[1]} MODEL){RESET}")
                return
            if sub == "test" and len(args) in (2, 3):
                r = await asyncio.to_thread(P.test, args[1], args[2] if len(args) == 3 else "")
                print(f"{CYAN}Works.{RESET}" if r["ok"] else f"{RED}{r['error']}{RESET}")
                return
            if sub == "remove" and len(args) == 2:
                P.remove_provider(args[1])
                print(f"{'Reset' if args[1] in P.PRESETS else 'Removed'} {args[1]}.")
                return
            if len(args) > 2:
                print(usage)
                return
            # switch: /model PROVIDER [MODEL] or /model MODEL (a model of the current provider)
            if sub in items:
                await self.switch_model(P, sub, args[1] if len(args) == 2 else "")
            else:
                await self.switch_model(P, self.info.get("provider") or P.current()["provider"], sub)
        except P.ProviderError as e:
            print(f"{RED}{e}{RESET}")

    async def switch_model(self, P, provider: str, model: str) -> None:
        """Use this provider + model from now on: the same provider keeps the conversation, another starts anew."""
        running = self.info.get("provider") or P.current()["provider"]
        r = P.select(provider, model)
        label = f"{provider}/{r['model'] or 'default'}"
        if provider == running and self.agent:
            await self.agent.set_model(r["model"])
            print(f"Now using {label}; the conversation goes on.")
        else:
            await self.stop_agent()
            await self.start_agent()
            print(f"Now using {label}; a new conversation started.")
        await self.refresh_status()

    async def pick_model(self, P, items: list[dict]) -> None:
        """/model in a terminal: every provider's models in one list, ↑/↓ and Enter to switch. A provider without
        a key asks for it first (typed hidden); "other model…" asks for a name and keeps it in the list."""
        import getpass

        cur = P.current()
        using = cur["model"] if cur["provider"] == "claude" else self.info.get("model") or cur["model"]
        rows: list[tuple] = []
        start = 0
        for x in items:
            state = ("Claude login" if x["type"] == "claude" else f"key {x['key']}") if x["ready"] else "needs a key"
            rows.append((None, f"{x['name']['en']} · {state}"))
            ids = ([""] if x["type"] == "claude" else []) + [m["id"] for m in x["models"]]
            if x["id"] == cur["provider"] and using and using not in ids:
                ids.append(using)
            for m in ids:
                on = x["id"] == cur["provider"] and m == using
                start = len(rows) if on else start
                rows.append(((x["id"], m), ("● " if on else "  ") + (m or "default")))
            if x["type"] != "claude":
                rows.append(((x["id"], None), "  other model…"))
        picked = await choose("Choose a model", rows, start)
        if picked is None:
            print(f"{DIM}No change.{RESET}")
            return
        pid, model = picked
        x = items[[p["id"] for p in items].index(pid)]
        name = x["name"]["en"]
        if not x["ready"]:
            if not x["base_url"]:
                print(f"{YELLOW}{name} has no address yet: /model add {pid} URL{RESET}")
                return
            key = (await asyncio.to_thread(getpass.getpass, f"  API key for {name} (empty to cancel): ")).strip()
            if not key:
                print(f"{DIM}No change.{RESET}")
                return
            P.save_provider(pid, api_key=key)
        if model is None:
            model = (await asyncio.to_thread(input, f"  Model name for {name}: ")).strip()
            if not model:
                print(f"{DIM}No change.{RESET}")
                return
            if model not in [m["id"] for m in x["models"]]:
                P.save_provider(pid, models=[*x["models"], {"id": model}])
        if pid == cur["provider"] and model == using:
            print(f"Already using {pid}/{model or 'default'}.")
            return
        await self.switch_model(P, pid, model)

    async def resume_command(self, args: list[str]) -> None:
        """/resume lists past projects; /resume N or /resume NAME opens one."""
        if not args:
            items = projects.list_projects()
            for i, p in enumerate(items, 1):
                mark = f"{ORANGE}▣{RESET}" if p["id"] == self.project["id"] else " "
                when = (p["opened"] or p["created"])[:16].replace("T", " ")
                print(f"  {mark} {i:>2}. {p['name']:<24} {DIM}{when}  "
                      f"media {p['media']} · output {p['output']}{RESET}")
            print(f"{DIM}/resume N or /resume NAME to open one.{RESET}")
            return
        try:
            project = projects.find_project(args[0].strip())
        except projects.ProjectError as e:
            print(f"{RED}{e}{RESET} {DIM}(type /resume to see the list){RESET}")
            return
        if project["id"] == self.project["id"]:
            print(f"Already in project {project['name']}.")
            return
        await self.switch_project(projects.open_project(project["id"]))
        print(f"Resumed project {BOLD}{project['name']}{RESET} {DIM}({project['path']}){RESET}"
              f"\n{DIM}New conversation started (past conversations are not restored yet).{RESET}")

    async def ask(self, tool_name: str, tool_input: dict, reason: str) -> bool | str:
        """Approval prompt for risky actions (and 开拍's own questions, ask_user); pauses the spinner (and mid-turn typing) while waiting."""
        self.spinner.stop()
        paused = bool(self.keys and self.keys.on)
        if paused:
            self.keys.stop()
        if tool_name == ASKER:  # a question from 开拍 with a few choices: a number picks one, anything else is the answer
            options = [str(o) for o in tool_input.get("options") or []]
            print(f"{BOLD}? {tool_input.get('question', '')}{RESET}")
            for i, o in enumerate(options, 1):
                print(f"  {i}. {o}")
            try:
                said = (await asyncio.to_thread(input, "  Your answer (a number, or type your own): ")).strip()
            except EOFError:
                said = ""
            if paused:
                self.keys.start()
            self.spinner.resume()
            return options[int(said) - 1] if said.isdigit() and 0 < int(said) <= len(options) else said
        detail = tool_input.get("command") or json.dumps(tool_input, ensure_ascii=False)
        print(f"{YELLOW}⚠ Approval needed: {tool_name}{RESET}")
        print(f"  {detail[:500]}")
        if reason:
            print(f"{DIM}  Reason: {reason}{RESET}")
        try:
            answer = await asyncio.to_thread(input, "  Allow? [y/N] ")
        except EOFError:
            answer = ""
        if paused:
            self.keys.start()
        self.spinner.resume()
        return answer.strip().lower() in ("y", "yes")


def show_bible(work: Path) -> None:
    """A project's bible (lev/bible.py), entry by entry."""
    from . import bible

    es = bible.entries(work)
    if not es:
        print(f"{DIM}The bible is empty. 开拍 fills it when people or things appear in several generated shots; "
              f"you can also ask it (\"add Lin to the bible: …\") or use lev bible PROJECT set NAME …{RESET}")
        return
    for e in es:
        head, *rest = bible.describe(e).split("\n")
        print(f"{BOLD}{head}{RESET}")
        for line in rest:
            print(line)
    if bible.newer(work):
        print(f"{YELLOW}Written by a newer 开拍: update to change it.{RESET}")


def show_shots(work: Path, everything: bool = False) -> None:
    """A project's shot list (lev/shots.py): shot by shot, then the totals."""
    from . import shots

    b = shots.board(work)
    if not b["shots"]:
        print(f"{DIM}No shot list yet. 开拍 writes one before generating the shots of a video, and records every "
              f"picture, clip and voice-over it makes on its shot.{RESET}")
        return
    marks = {"todo": f"{DIM}○{RESET}", "doing": f"{YELLOW}●{RESET}", "done": f"{CYAN}✓{RESET}",
             "redo": f"{RED}↻{RESET}", "dropped": f"{DIM}×{RESET}"}
    live = [s for s in b["shots"] if s.get("status") != "dropped"]
    pos = {s["id"]: i for i, s in enumerate(live, 1)}  # place in the video
    for s in b["shots"] if everything else live:
        head, *rest = shots.describe(s, 1000 if everything else 3, pos.get(s["id"])).split("\n")
        print(f"{marks.get(s.get('status'), '?')} {BOLD}{head}{RESET}")
        for line in rest:
            print(f"  {line}")
    print(f"{DIM}{shots.summary(b)}" + ("" if everything else " · every take and the dropped shots: --all / /shots all")
          + RESET)
    if b.get("newer"):
        print(f"{YELLOW}Written by a newer 开拍: update to change it.{RESET}")


def list_videos(folder: Path) -> None:
    if not folder.is_dir():
        print(f"{DIM}{folder}/ does not exist yet.{RESET}")
        return
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in VIDEO_EXTS)
    if not files:
        print(f"{DIM}No videos in {folder}/.{RESET}")
        return
    for p in files:
        print(f"  {p.name:<40} {video_summary(p)}")


def video_summary(path: Path) -> str:
    r = subprocess.run(
        machine.cmd(["ffprobe", "-v", "error", "-print_format", "json",
                     "-show_format", "-show_streams", str(path)]),
        capture_output=True, text=True, stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return f"{RED}unreadable{RESET}"
    info = json.loads(r.stdout)
    secs = float(info["format"].get("duration", 0))
    size_mb = int(info["format"].get("size", 0)) / 1e6
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    res = f'{video.get("width")}x{video.get("height")}' if video else "no video"
    return f"{DIM}{int(secs // 60)}:{secs % 60:04.1f}  {res}  {size_mb:.1f} MB{RESET}"


def welcome(session: Session) -> None:
    cols = min(shutil.get_terminal_size().columns, 60)
    inner = cols - 2
    lines = [
        f"{ORANGE}✻{RESET} {BOLD}Welcome to 开拍{RESET}",
        "",
        f"{DIM}  AI video editing agent · / for commands{RESET}",
        f"{DIM}  project: {RESET}{session.project['name']}",
        f"{DIM}  {session.workdir}{RESET}",
    ]
    print(f"{ORANGE}╭{'─' * inner}╮{RESET}")
    for line in lines:
        visible = len(strip_ansi(line))
        print(f"{ORANGE}│{RESET} {line}{' ' * max(0, inner - visible - 1)}{ORANGE}│{RESET}")
    print(f"{ORANGE}╰{'─' * inner}╯{RESET}")
    ob = projects.onboarding()
    # first time: say once where to start (only when there is a tutorial to install)
    if not ob.get("tutorial") and not ob.get("cli_hint") and has_tutorial():
        print(f"{DIM}New to 开拍? Run `lev tutorial` for a ready-made project you can replay and try.{RESET}")
        projects.set_onboarding(cli_hint=True)


def has_tutorial() -> bool:
    """Is there a tutorial to install? (the list is empty until the real one is ready)"""
    from . import tutorial

    try:
        return bool(tutorial.available())
    except (tutorial.TutorialError, OSError, ValueError):
        return False


def strip_ansi(s: str) -> str:
    import re
    return re.sub(r"\033\[[0-9;]*m", "", s)


async def choose(title: str, rows: list[tuple], start: int = 0):
    """A list to pick from below the prompt: ↑/↓ move, Enter picks, Esc or Ctrl+C cancels (returns None).
    rows: (value, label); a row whose value is None is a heading and can't be picked."""
    picks = [i for i, (v, _) in enumerate(rows) if v is not None]
    if not picks:
        return None
    at = [start if start in picks else picks[0]]

    def text():
        out = [("class:menu.title", f"{title}\n")]
        for i, (v, label) in enumerate(rows):
            if v is None:
                out.append(("class:menu.head", f"  {label}\n"))
            elif i == at[0]:  # the window scrolls to keep this row in view
                out += [("[SetCursorPosition]", ""), ("class:menu.current", f"  ❯ {label}\n")]
            else:
                out.append(("class:menu", f"    {label}\n"))
        out.append(("class:status", "  ↑↓ move · Enter choose · Esc cancel"))
        return out

    kb = KeyBindings()

    @kb.add("up")
    def _(e):
        at[0] = picks[(picks.index(at[0]) - 1) % len(picks)]

    @kb.add("down")
    def _(e):
        at[0] = picks[(picks.index(at[0]) + 1) % len(picks)]

    @kb.add("enter")
    def _(e):
        e.app.exit(result=rows[at[0]][0])

    @kb.add("escape", eager=True)
    @kb.add("c-c")
    def _(e):
        e.app.exit(result=None)

    def height():
        return Dimension(max=max(6, shutil.get_terminal_size().lines - 2))

    app = Application(
        layout=Layout(Window(FormattedTextControl(text, show_cursor=False), height=height)),
        key_bindings=kb,
        style=STYLE,
        full_screen=False,
        erase_when_done=True,
    )
    return await app.run_async()


class InputBox:
    """Claude Code style input: rule / "> input" / rule / status line.

    Typing "/" swaps the status line for a command list that narrows as you type.
    ↑/↓ pick a command (or walk history), Tab completes, Enter runs.
    """

    def __init__(self, session: Session):
        self.session = session
        self.selected = 0
        # multiline=True so pasted text keeps its line breaks; Enter is bound to submit below
        self.buffer = Buffer(history=FileHistory(str(projects.history_file())), multiline=True)
        self.buffer.on_text_changed += lambda _: setattr(self, "selected", 0)
        menu_open = Condition(lambda: bool(self.matches()))

        def rule():
            return [("class:rule", "─" * shutil.get_terminal_size().columns)]

        body = HSplit([
            Window(FormattedTextControl(rule), height=1),
            VSplit([
                Window(FormattedTextControl([("class:prompt", "> ")]), width=2),
                Window(BufferControl(self.buffer), wrap_lines=True, dont_extend_height=True),
            ]),
            Window(FormattedTextControl(rule), height=1),
            ConditionalContainer(
                Window(FormattedTextControl(self.menu_text), dont_extend_height=True),
                filter=menu_open,
            ),
            ConditionalContainer(
                Window(FormattedTextControl(session.status_line), height=1),
                filter=~menu_open,
            ),
        ])
        self.app = Application(
            layout=Layout(body, focused_element=self.buffer),
            key_bindings=self.bindings(menu_open),
            style=STYLE,
            full_screen=False,
            erase_when_done=True,
        )

    def matches(self):
        return command_matches(self.buffer.text)

    def menu_text(self):
        out = []
        for i, (name, desc) in enumerate(self.matches()):
            cls = "class:menu.current" if i == self.selected else "class:menu"
            out.append((cls, f"  {name:<10} {desc}\n"))
        return out

    def bindings(self, menu_open):
        kb = KeyBindings()

        @kb.add("up", filter=menu_open)
        def _(e):
            self.selected = (self.selected - 1) % len(self.matches())

        @kb.add("down", filter=menu_open)
        def _(e):
            self.selected = (self.selected + 1) % len(self.matches())

        # Outside the menu: move between lines; on the first/last line, walk history
        @kb.add("up", filter=~menu_open)
        def _(e):
            self.buffer.auto_up()

        @kb.add("down", filter=~menu_open)
        def _(e):
            self.buffer.auto_down()

        # New line: Ctrl+J, Option/Alt+Enter (arrives as Esc+Enter)
        @kb.add("c-j")
        @kb.add("escape", "enter")
        def _(e):
            self.buffer.insert_text("\n")

        @kb.add("tab", filter=menu_open)
        def _(e):
            name = self.matches()[self.selected][0]
            self.buffer.text = name
            self.buffer.cursor_position = len(name)

        @kb.add("enter")
        def _(e):
            # "\" right before the cursor + Enter -> new line (works in every terminal)
            if self.buffer.document.text_before_cursor.endswith("\\"):
                self.buffer.delete_before_cursor(1)
                self.buffer.insert_text("\n")
                return
            matches = self.matches()
            if matches:
                self.buffer.text = matches[self.selected][0]
            text = self.buffer.text
            if text.strip():
                self.buffer.append_to_history()
            e.app.exit(result=text)

        @kb.add("c-c")
        def _(e):
            if self.buffer.text:
                self.buffer.reset()
            else:
                e.app.exit(exception=KeyboardInterrupt())

        @kb.add("c-d")
        def _(e):
            if not self.buffer.text:
                e.app.exit(exception=EOFError())

        return kb

    async def read(self) -> str:
        self.buffer.reset()
        self.selected = 0
        return await self.app.run_async()


def make_prompt(session: Session):
    """Rich input box in a real terminal; plain input() when piped (scripts, tests)."""
    if not sys.stdin.isatty():
        return lambda: asyncio.to_thread(input, "\n> ")
    box = InputBox(session)
    session.box = box

    async def read_line():
        print()
        line = await box.read()
        if line == TASKS_ENDED:
            return line
        if line.strip():
            first, *rest = line.split("\n")
            print(f"{DIM}>{RESET} {first}")
            for extra in rest:
                print(f"  {extra}")
        return line

    return read_line


async def amain(args: list[str]) -> int | None:
    try:
        if args[:1] in (["-c"], ["--continue"]):
            project = projects.last_project()
            if not project:
                raise projects.ProjectError("No previous project to continue")
            args = args[1:]
        elif args[:1] in (["-r"], ["--resume"]):
            if len(args) < 2:
                raise projects.ProjectError("Usage: lev --resume NAME")
            project = projects.open_project(projects.find_project(args[1])["id"])
            args = args[2:]
        else:
            project = projects.new_project()
    except projects.ProjectError as e:
        names = ", ".join(p["name"] for p in projects.list_projects()[:10]) or "none"
        print(f"{RED}{e}{RESET}\n{DIM}Recent projects: {names}{RESET}")
        return
    session = Session(project, interactive=not args)
    watcher = None
    from . import telemetry
    if note := telemetry.notice("en"):  # the command line is English only
        print(f"{DIM}{note}{RESET}")
    telemetry.upload_soon()
    # look at the computer while the agent starts (about a second); the market and /setup use the result
    detecting = asyncio.create_task(asyncio.to_thread(system.detect))
    await session.start_agent()
    try:
        if args:
            line = " ".join(args)
            if line.startswith("/"):
                await session.command(line)
            else:
                await session.handle(line)
                print(f"{DIM}(${session.cost:.4f}){RESET}")
                if session.failed:  # scripts can tell a failed request from a done one
                    return 1
            return
        await session.refresh_status()
        welcome(session)
        try:
            todo = await asyncio.to_thread(system.suggestions, await detecting)
            if todo:
                print(f"{YELLOW}开拍 found {len(todo)} thing{'s' if len(todo) > 1 else ''} on this computer it can set up "
                      f"for you (API keys already here): /setup{RESET}")
        except Exception:  # noqa: BLE001 — a failed check must never stop 开拍
            pass
        read_line = make_prompt(session)
        if session.box:  # background tasks started from here that end get told to the agent
            watcher = asyncio.create_task(session.watch_tasks())
        while True:
            try:
                line = (await read_line()).strip()
            except EOFError:
                break
            except KeyboardInterrupt:
                print(f"{DIM}(press Ctrl+D or type /exit to quit){RESET}")
                continue
            if line == TASKS_ENDED:
                await session.tell_turn()
                continue
            if not line:
                continue
            if line.startswith("/"):
                if not await session.command(line):
                    break
                continue
            await session.handle(line)
    finally:
        if watcher:
            watcher.cancel()
        await session.stop_agent()
        projects.remove_if_empty(session.project)


USAGE = """Usage:
  lev                              start a new project and talk to 开拍
  lev REQUEST …                    start a new project, do REQUEST once and exit (exit code 1 if it failed)
  lev -c, --continue [REQUEST]     continue the last project
  lev -r, --resume NAME [REQUEST]  open a project by name or id
  lev run                          list the workflows and the last runs
  lev run WORKFLOW [INPUT=VALUE …]  run a workflow with nobody watching; prints the result as JSON
                                   (--review: afterwards it watches what it made and improves the workflow)
  lev review RUN                   review a run that delivered: watch it, write output/review.md, improve the workflow
  lev schedule [add|remove|tick]   run a workflow by itself every day at set times (no argument: list them)
  lev workflow export NAME [FILE]  pack a workflow into one file to share: its steps and files (.kaipai-workflow.zip)
  lev workflow import FILE|URL     add a workflow someone shared (--name NEW: under another name; --replace)
  lev task "WHAT TO DO" [FILE …]   hand a job to a background agent in a new project (--budget DOLLARS, default 2;
                                   --accept "WHAT IT MUST MEET", once per criterion: it checks each before delivering)
  lev task [ID] [--stop]           list the background tasks, show one, or stop one
  lev task ID --ok | --redo "WHY"  accept what a task delivered, or send it back to work with what to fix
  lev tutorial [ID]                install a tutorial: a ready-made project to replay and try (list: lev tutorial list)
  lev tutorial export PROJECT OUT  pack a project as a tutorial (.zip or folder; --link FILE=URL, --no-output)
  lev works [PROJECT]              the finished videos of every project (or one), apart from the cut drafts
  lev bible [PROJECT]              a project's bible: people, products, places and look that stay the same in every
                                   shot (default: the last project; change it: lev bible PROJECT set|rm …)
  lev shots [PROJECT] [--all]      a project's shot list: every shot, who is making it, its takes, the one chosen
  lev ideas                        the kinds of video 开拍 can make (start one: lev ideas start ID …)
  lev telemetry [show|on|off|send] usage data: show what is sent once a day, turn it on or off, send now
  lev memory [add TEXT [--name NAME] | rm NAME]    what 开拍 remembers for every project (saved only when you ask)
  lev knowledge [search|show|sources|fetch|index]  the video craft knowledge base: notes and downloaded sources
  lev hosted serve | user …        run 开拍 as a website people sign in to (each has their own 开拍)
  lev -h, --help                   show this help
In a session, /help lists the commands. Projects are in {projects}"""
OPTIONS = ("-c", "--continue", "-r", "--resume")


def show_workflows() -> None:
    from . import workflows

    all_ = workflows.list_all()
    print(f"{BOLD}Workflows{RESET} {DIM}({workflows.WORKFLOWS_DIR}){RESET}")
    for wf in all_:
        print(workflows.describe(wf))
    if not all_:
        print(f"{DIM}None yet. Make a video with 开拍, then ask it to save the way you made it as a workflow.{RESET}")
    recs = workflows.runs(10)
    if recs:
        print(f"\n{BOLD}Last runs{RESET}")
    for r in recs:
        done = "; ".join(f"{k}: {v}" for k, v in (r.get("outputs") or {}).items())
        rv = r.get("reviewed") or {}
        print(f"  {r['id']} · {r.get('workflow')} · {r.get('status')} · ${r.get('cost_usd') or 0:.2f}"
              + (f" · {done}" if done else f" · {r['error'][:120]}" if r.get("error") else "")
              + (f" · review {rv['status']}" + (f", improved {rv['improved']}×" if rv.get("improved") else "")
                 if rv else " · review after" if r.get("review") else ""))
    print(f"{DIM}Run one: lev run WORKFLOW [--review] INPUT=VALUE … (repeat an input for several files) · "
          f"review one that delivered: lev review RUN{RESET}")


def run_main(args: list[str]) -> None:
    """lev run …: workflows from scripts. What the agent does goes to stderr, the result (JSON) to stdout;
    exit 0 = done, 1 = the run failed, 2 = it couldn't start."""
    from . import workflows

    try:
        if args and args[0] != "--id" and os.environ.get("LEV_TASK_ID"):  # it would wait for its own slot forever
            raise workflows.WorkflowError("This is a background task: it can't run workflows. Do the job yourself.")
        if not args:
            show_workflows()
            return
        if args[0] == "--id" and len(args) == 2:  # a background run started by workflow_run (lev/workflows.py)
            rec = asyncio.run(workflows.execute(args[1]))
        else:
            review = "--review" in args
            args = [a for a in args if a != "--review"]
            if not args:
                raise workflows.WorkflowError("Which workflow? lev run WORKFLOW [--review] [INPUT=VALUE …]")
            inputs: dict[str, list[str]] = {}
            for a in args[1:]:
                k, sep, v = a.partition("=")
                if not sep or not k:
                    raise workflows.WorkflowError(f"Inputs are INPUT=VALUE, not {a!r}.")
                inputs.setdefault(k, []).append(v)
            rec = workflows.queue(args[0], {k: v if len(v) > 1 else v[0] for k, v in inputs.items()}, Path.cwd(),
                                  review=review)
            rec = asyncio.run(workflows.execute(rec["id"]))
    except workflows.WorkflowError as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(rec, ensure_ascii=False, indent=1))
    sys.exit(0 if rec.get("status") == "done" else 1)


def review_main(args: list[str]) -> None:
    """lev review RUN: review a run that delivered (lev/workflows.py review()). Like lev run: what the agent does goes
    to stderr, the run's record (JSON, the review in "reviewed") to stdout; exit 0 = reviewed, 1 = the review failed,
    2 = it couldn't start."""
    from . import workflows

    try:
        if len(args) != 1 or args[0].startswith("-"):
            raise workflows.WorkflowError("lev review RUN (a run id from lev run)")
        if os.environ.get("LEV_TASK_ID"):
            raise workflows.WorkflowError("This is a background task: it can't start reviews.")
        rec = asyncio.run(workflows.review(args[0]))
    except workflows.WorkflowError as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(rec, ensure_ascii=False, indent=1))
    sys.exit(0 if (rec.get("reviewed") or {}).get("status") == "done" else 1)


def schedule_main(args: list[str]) -> None:
    """lev schedule …: workflows that run by themselves every day (lev/schedules.py)."""
    from . import schedules, workflows

    try:
        if not args:
            ss = schedules.schedules()
            print(f"{BOLD}Schedules{RESET} {DIM}({schedules.FILE}){RESET}")
            for x in ss:
                print("  " + schedules.describe(x))
            if not ss:
                print(f"{DIM}None yet.{RESET}")
            print(f"{DIM}Add: lev schedule add WORKFLOW --at 08:00,12:00,16:00 [--tz Asia/Shanghai] [--review] "
                  f"[INPUT=VALUE …] · stop: lev schedule remove ID · runs start while 开拍's web service is running; "
                  f"without it, run `lev schedule tick` every few minutes from a system timer{RESET}")
            return
        if args[0] == "add" and len(args) >= 2:
            name, at, tz, review, inputs = args[1], "", None, False, {}
            rest = args[2:]
            while rest:
                a = rest.pop(0)
                if a in ("--at", "--tz") and rest:
                    v = rest.pop(0)
                    at, tz = (v, tz) if a == "--at" else (at, v)
                elif a == "--review":
                    review = True
                elif "=" in a and not a.startswith("-"):
                    k, _, v = a.partition("=")
                    inputs.setdefault(k, []).append(v)
                else:
                    raise schedules.ScheduleError(f"Don't know {a!r}.")
            x = schedules.add(name, at, {k: v if len(v) > 1 else v[0] for k, v in inputs.items()}, tz, review)
            print(schedules.describe(x))
        elif args[0] == "remove" and len(args) == 2:
            x = schedules.remove(args[1])
            print(f"Stopped: {x['workflow']} at {', '.join(x.get('times') or [])}.")
        elif args == ["tick"]:
            for rec in schedules.tick():
                print(rec["id"])
        else:
            raise schedules.ScheduleError("lev schedule [add WORKFLOW --at HH:MM,… [--tz ZONE] [--review] [INPUT=VALUE …] "
                                          "| remove ID | tick]")
    except (schedules.ScheduleError, workflows.WorkflowError) as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(2)


def workflow_main(args: list[str]) -> None:
    """lev workflow …: share workflows (lev/workflows.py export() / import_()). exit 2 = it couldn't be done."""
    from . import workflows

    try:
        if not args:
            show_workflows()
            print(f"{DIM}Share one: lev workflow export NAME [FILE] · add one someone shared: "
                  f"lev workflow import FILE|URL [--name NEW] [--replace]{RESET}")
            return
        if args[0] == "export" and len(args) in (2, 3):
            r = workflows.export(args[1], args[2] if len(args) == 3 else None)
            print(r["file"])
            print(f"{DIM}{r['bytes'] / 1e6:.1f} MB: the steps and {r['assets']} file(s); left out: the feedback "
                  f"history, earlier versions, which project it came from.{RESET}", file=sys.stderr)
            for w in r["warnings"]:
                print(f"{RED}Check before sharing it: {w}{RESET}", file=sys.stderr)
            return
        if args[0] == "import" and len(args) >= 2:
            if os.environ.get("LEV_TASK_ID"):
                raise workflows.WorkflowError("This is a background task: it can't import workflows.")
            source, name, replace, rest = args[1], None, False, args[2:]
            while rest:
                a = rest.pop(0)
                if a == "--name" and rest:
                    name = rest.pop(0)
                elif a == "--replace":
                    replace = True
                else:
                    raise workflows.WorkflowError(f"Don't know {a!r}.")
            r = workflows.import_(source, name, replace, Path.cwd(), lambda t: print(f"{DIM}{t}{RESET}", file=sys.stderr))
            wf = r["workflow"]
            print(("Replaced" if r["replaced"] else "Imported") + f" {wf['name']!r}.\n{workflows.describe(wf)}")
            if r["installed"]:
                print("Installed from the plugin market: " + ", ".join(r["installed"]))
            if r["not_ready"]:
                print(f"{RED}Not ready yet (runs won't start until they are): {', '.join(r['not_ready'])}. "
                      f"Add the keys or turn them on in /plugins.{RESET}")
            if r["optional_not_ready"]:
                print(f"Used if ready, not ready here (runs go without them): {', '.join(r['optional_not_ready'])}. "
                      f"Install them or add their keys in /plugins.")
            print(f"\nSomeone else wrote these steps; read them before running it:\n\n{wf['steps']}\n")
            req = " ".join(f"{x['name']}=…" for x in wf["inputs"] if x["required"])
            print(f"{DIM}Run it: lev run \"{wf['name']}\" {req}{RESET}".rstrip())
            return
        raise workflows.WorkflowError("lev workflow [export NAME [FILE] | import FILE|URL [--name NEW] [--replace]]")
    except workflows.WorkflowError as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(2)


def task_main(args: list[str]) -> None:
    """lev task …: background tasks (lev/tasks.py). Starting one returns right away; exit 2 = it couldn't start."""
    from . import tasks

    try:
        if args[:1] == ["--run"] and len(args) == 2:  # the background process itself (tasks.start)
            rec = asyncio.run(tasks.execute(args[1]))
            sys.exit(0 if rec.get("status") == "done" else 1)
        if not args:
            recs = tasks.all_tasks(20)
            print(f"{BOLD}Background tasks{RESET} {DIM}({tasks.TASKS_DIR}; this computer runs {machine.max_agents()} "
                  f"at a time, LEV_MAX_AGENTS to change){RESET}")
            for r in recs:
                print("  " + tasks.line(r))
            if not recs:
                print(f"{DIM}None yet.{RESET}")
            print(f'{DIM}Start one: lev task "what to do" [FILE …] [--budget DOLLARS] [--accept "what it must meet" …] '
                  f'· see one: lev task ID · stop one: lev task ID --stop · its result: lev task ID --ok, or '
                  f'lev task ID --redo "what to fix"{RESET}')
            return
        rest, budget = list(args), None
        if "--budget" in rest:
            i = rest.index("--budget")
            try:
                budget = float(rest[i + 1])
            except (IndexError, ValueError):
                raise tasks.TaskError("--budget DOLLARS, e.g. --budget 3") from None
            del rest[i:i + 2]
        if tasks.is_task(rest[0] if rest else ""):
            tid, act = rest[0], rest[1:]
            if not act:
                print(tasks.detail(tasks.get(tid)))
                return
            if act == ["--stop"]:
                rec = tasks.stop(tid)
                print(f"Task {rec['id']}: {rec['status']}.")
                return
            if act[0] == "--ok" and len(act) <= 2:
                rec = tasks.accept_result(tid, act[1] if len(act) == 2 else "", by="human")
                print("Accepted: " + tasks.line(rec))
                return
            if act[0] == "--redo" and len(act) == 2:
                rec = tasks.start(tasks.send_back(tid, act[1], budget, by="human"))
                print(f"Sent back: task {rec['id']} starts round {len(rec['returns']) + 1} (at most "
                      f"${rec['max_cost_usd']:g} more). See it: lev task {rec['id']}")
                return
            raise tasks.TaskError(f'Usage: lev task {tid} [--stop | --ok [NOTE] | --redo "WHAT TO FIX" '
                                  "[--budget DOLLARS]]")
        accept = []
        while "--accept" in rest:
            i = rest.index("--accept")
            if i + 1 >= len(rest):
                raise tasks.TaskError('--accept "what the result must meet" (one per --accept)')
            accept.append(rest[i + 1])
            del rest[i:i + 2]
        if not rest:
            raise tasks.TaskError('Say what to do: lev task "what to do" [FILE …]')
        recs = tasks.queue([{"brief": rest[0], "files": rest[1:], "max_cost_usd": budget, "where": "new",
                             "accept": accept}], {"kind": "human"}, Path.cwd())
        rec = tasks.start(recs[0])
    except tasks.TaskError as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(2)
    print(f"Task {rec['id']} started in the background (at most ${rec['max_cost_usd']:g}"
          + (f", {len(rec['accept'])} acceptance criteria" if rec.get("accept") else "")
          + f"), in a new project: {rec['project']['name']}")
    print(f"{DIM}This computer runs {machine.max_agents()} tasks and workflow runs at a time; past that it waits. "
          f"See it: lev task {rec['id']} · "
          f"all tasks: lev task{RESET}")


def tutorial_main(args: list[str]) -> None:
    """lev tutorial [ID | PACK] · lev tutorial list · lev tutorial export PROJECT OUT [--link FILE=URL …] [--no-output]"""
    from . import tutorial

    try:
        if args[:1] == ["list"]:
            items = tutorial.available()
            if not items:
                print("No tutorials yet: a new one is on the way.")
            for e in items:
                size = f", downloads {e['size'] / 1e6:.0f} MB" if e.get("size") else ""
                print(f"  {e['id']}  {e['title'].get('en', '')}{DIM}{size}{RESET}")
            return
        if args[:1] == ["export"]:
            rest = args[1:]
            links, output = {}, True
            while "--link" in rest:
                i = rest.index("--link")
                k, sep, v = (rest[i + 1] if i + 1 < len(rest) else "").partition("=")
                if not sep:
                    raise tutorial.TutorialError("--link FILE=URL")
                links[k] = v
                del rest[i:i + 2]
            if "--no-output" in rest:
                output = False
                rest.remove("--no-output")
            if len(rest) != 2:
                raise tutorial.TutorialError("Usage: lev tutorial export PROJECT OUT(.zip or folder) "
                                             "[--link FILE=URL …] [--no-output]")
            out = tutorial.export(rest[0], rest[1], links, output)
            print(f"Tutorial pack: {out}\n{DIM}Edit tutorial.json inside it (titles, try, steps) before publishing.{RESET}")
            return
        if len(args) > 1:
            raise tutorial.TutorialError("Usage: lev tutorial [ID | PACK.zip | PACK-FOLDER] · lev tutorial list · "
                                         "lev tutorial export …")
        entry = None if args and Path(args[0]).exists() else tutorial.find(args[0] if args else None)
        if entry and entry.get("size"):
            print(f"Downloading the tutorial footage ({entry['size'] / 1e6:.0f} MB) to {tutorial.SAMPLES_DIR} "
                  "— only the first time.")

        def progress(name: str, done: int, total: int) -> None:
            print(f"\r  {name}: {done * 100 // total}% of {total / 1e6:.0f} MB", end="" if done < total else "\n",
                  file=sys.stderr, flush=True)

        project = tutorial.install(args[0] if args else None, "en", progress)
    except (tutorial.TutorialError, projects.ProjectError) as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(1)
    t = project["tutorial"]
    print(f"{BOLD}Tutorial project ready: {project['name']}{RESET} {DIM}({project['path']}){RESET}")
    if t.get("try", {}).get("en"):
        print("Things to try:")
        for line in t["try"]["en"]:
            print(f"  • {line}")
    print(f"{DIM}/resume shows how it was made (the conversation is in .lev/sessions); "
          f"open it in the web app to replay it.{RESET}\n")
    try:
        asyncio.run(amain(["-c"]))
    except KeyboardInterrupt:
        print()


def _secs(s) -> str:
    return f"{int(s) // 60}:{int(s) % 60:02d}" if isinstance(s, (int, float)) else "?"


def works_main(args: list[str]) -> None:
    """lev works [PROJECT] [--all]: the finished videos of every project, or of one."""
    from . import works

    all_ = "--all" in args
    args = [a for a in args if a != "--all"]
    if len(args) > 1:
        print("Usage: lev works [PROJECT] [--all]", file=sys.stderr)
        sys.exit(2)
    try:
        if args:
            p = projects.find_project(args[0])
            items = [{**w, "project": p["id"], "project_name": p["name"]} for w in works.list_works(p["path"], all_)]
        else:
            items = works.all_works()
    except (projects.ProjectError, works.WorksError) as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(1)
    if not items:
        print(f"{DIM}No finished videos yet.{RESET}")
        return
    last = None
    for w in items:
        if w["project"] != last:
            last = w["project"]
            print(f"{BOLD}{w['project_name']}{RESET} {DIM}({w['project']}){RESET}")
        extra = " · ".join(x for x in (w.get("aspect"), _secs(w.get("duration")),
                                        f"group: {w['group']}" if w.get("group") else "",
                                        f"idea: {w['idea']}" if w.get("idea") else "",
                                        "copy" if w.get("copy") else "",
                                        "not final" if w.get("final") is False else "") if x)
        print(f"  {w['id']}  {w['title']}  {DIM}{w['file']} · {extra}{RESET}")
    print(f"{DIM}{len(items)} finished video{'s' if len(items) != 1 else ''}.{RESET}")


IDEAS_USAGE = """Usage:
  lev ideas                          the kinds of video 开拍 can make, and what each still needs here
  lev ideas start ID [FILE …] [TEXT] try one in a new project (files go into media/, TEXT is added to the request)
  lev ideas keep ID [--name NAME] [--replace]   make it a workflow of your own, to change and run as you like
  lev ideas share WORKFLOW [OUT] [--sample VIDEO]  pack a workflow of yours as an idea to share (….kaipai-idea.zip)
  lev ideas add FILE|URL [--replace] add an idea someone shared (try it, then keep it if you like it)
  lev ideas rm ID                    remove an idea that was added from a shared file
  lev ideas sample ID PROJECT FILE   show a finished video as the idea's example (--clear: none)
  lev ideas workflow NAME [--off]    list a saved workflow as an idea (or stop listing it)"""


BIBLE_USAGE = """Usage:
  lev bible [PROJECT]                   show a project's bible (default: the last project)
  lev bible PROJECT set NAME [--kind KIND] [--desc TEXT] [--keep TEXT …] [--ref PICTURE …] [--alias NAME …]
                                        [--notes TEXT] [--rename NEW]
                                        add an entry or change one (--keep, --ref, --alias: once per item; the
                                        ones given replace the old list)
  lev bible PROJECT rm NAME             take an entry out (its pictures stay in media/)
KIND: character, product, place, prop, style, voice or other. The image and video tools follow the bible by
themselves when a prompt names an entry."""


def _project_or_last(key: str | None) -> dict:
    """A project by name / id / number, or the last one opened (without opening it: only looking)."""
    if key:
        return projects.find_project(key)
    last = projects._load_state().get("last_project")  # noqa: SLF001
    if last and projects.exists(last):
        return projects._info(projects.project_dir(last))  # noqa: SLF001
    raise projects.ProjectError("No project yet.")


def shots_main(args: list[str]) -> None:
    """lev shots [PROJECT] [--all]: a project's shot list (lev/shots.py)."""
    everything = "--all" in args
    args = [a for a in args if a != "--all"]
    if len(args) > 1 or (args and args[0] in ("-h", "--help")):
        print("Usage: lev shots [PROJECT] [--all]   (default: the last project; --all: every take, dropped shots)",
              file=sys.stderr)
        sys.exit(2)
    try:
        p = _project_or_last(args[0] if args else None)
    except projects.ProjectError as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(1)
    print(f"{BOLD}{p['name']}{RESET} {DIM}({p['path']}){RESET}")
    show_shots(Path(p["path"]), everything)


def bible_main(args: list[str]) -> None:
    """lev bible …: a project's bible (lev/bible.py)."""
    import argparse

    from . import bible

    try:
        if len(args) <= 1 and not (args and args[0] in ("-h", "--help")):
            p = _project_or_last(args[0] if args else None)
            print(f"{BOLD}{p['name']}{RESET} {DIM}({p['path']}){RESET}")
            show_bible(Path(p["path"]))
            return
        if len(args) >= 3 and args[1] == "set":
            ap = argparse.ArgumentParser(prog="lev bible PROJECT set", add_help=False)
            ap.add_argument("name")
            ap.add_argument("--kind", choices=bible.KINDS)
            ap.add_argument("--desc")
            ap.add_argument("--keep", action="append")
            ap.add_argument("--ref", action="append")
            ap.add_argument("--alias", action="append")
            ap.add_argument("--notes")
            ap.add_argument("--rename")
            o = ap.parse_args(args[2:])
            p = projects.find_project(args[0])
            refs = None if o.ref is None else [str(Path(r).resolve()) if Path(r).is_file() else r for r in o.ref]
            e, new = bible.set_entry(Path(p["path"]), o.name, kind=o.kind, desc=o.desc, keep=o.keep, refs=refs,
                                     aliases=o.alias, notes=o.notes, rename=o.rename, by="user")
            e = next((x for x in bible.entries(Path(p["path"])) if x["id"] == e["id"]), e)
            print(f"{'Added' if new else 'Changed'}: {bible.describe(e)}")
            return
        if len(args) == 3 and args[1] in ("rm", "remove"):
            p = projects.find_project(args[0])
            e = bible.remove(Path(p["path"]), args[2])
            print(f"Removed {e['id']} {e['name']} (its pictures stay in media/).")
            return
    except (bible.BibleError, projects.ProjectError) as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(1)
    print(BIBLE_USAGE, file=sys.stderr)
    sys.exit(2)


def ideas_main(args: list[str]) -> None:
    from . import ideas

    try:
        if not args:
            for i in ideas.list_ideas():
                state = f"{CYAN}ready{RESET}" if not i["missing"] else f"{YELLOW}needs {', '.join(i['missing'])}{RESET}"
                src = i["source"] + (f" {i['plugin']}" if i.get("plugin") else "")
                print(f"{BOLD}{i['id']}{RESET}  {ideas.text(i, 'en', 'name')}  {DIM}({src}){RESET}  {state}")
                if about := ideas.text(i, "en", "about"):
                    print(f"    {about}")
                if needs := ideas.text(i, "en", "needs"):
                    print(f"    {DIM}You bring: {needs}{RESET}")
                if s := i.get("sample"):
                    print(f"    {DIM}Example: {s['project']}/{s['file']}{RESET}")
                elif i.get("sample_file"):
                    print(f"    {DIM}Example: {i['sample_file']}{RESET}")
                if i.get("kept"):
                    print(f"    {DIM}Kept as your workflow: {', '.join(i['kept'])}{RESET}")
            print(f"{DIM}{IDEAS_USAGE}{RESET}")
            return
        cmd, rest = args[0], args[1:]
        if cmd == "start" and rest:
            files = [a for a in rest[1:] if Path(a).is_file()]
            words = [a for a in rest[1:] if not Path(a).is_file()]
            project, idea = ideas.start(rest[0], files)
            request = ideas.text(idea, "en", "request") + ("\n\n" + " ".join(words) if words else "")
            print(f"{BOLD}{ideas.text(idea, 'en', 'name')}{RESET} {DIM}→ {project['path']}"
                  f"{f' ({len(files)} file(s) in media/)' if files else ''}{RESET}")
            try:
                code = asyncio.run(amain(["-c", request]))
            except KeyboardInterrupt:
                print()
                return
            print(f"{DIM}Carry on with: lev -c{RESET}")
            if code:
                sys.exit(code)
            return
        if cmd == "keep" and rest:
            name = rest[rest.index("--name") + 1] if "--name" in rest[:-1] else None
            r = ideas.keep(rest[0], name, "--replace" in rest, log=lambda line: print(f"{DIM}{line}{RESET}", flush=True))
            wf = r["workflow"]
            print(f"{'Replaced' if r['replaced'] else 'Kept as'} your workflow {BOLD}{wf['name']}{RESET}. "
                  f"Run it: lev run \"{wf['name']}\" INPUT=VALUE …; change it by telling 开拍 what to do differently.")
            for label, key in (("Installed", "installed"), ("Not ready yet", "not_ready"),
                               ("Used if ready, not ready here", "optional_not_ready")):
                if r.get(key):
                    print(f"{DIM}{label}: {', '.join(r[key])}{RESET}")
            return
        if cmd == "share" and rest:
            sample = rest[rest.index("--sample") + 1] if "--sample" in rest[:-1] else None
            plain = [a for i, a in enumerate(rest) if a != "--sample" and (i == 0 or rest[i - 1] != "--sample")]
            r = ideas.share(plain[0], plain[1] if len(plain) > 1 else None, sample=sample)
            print(f"{r['file']}  {DIM}({r['bytes'] / 1e6:.1f} MB, {r['assets']} file(s)"
                  f"{', with an example video' if r['sample'] else ', no example video (--sample VIDEO adds one)'}){RESET}")
            if r["warnings"]:
                print(f"{YELLOW}Check before sharing: {'; '.join(r['warnings'])}{RESET}")
            print(f"{DIM}Others add it with: lev ideas add FILE{RESET}")
            return
        if cmd == "add" and rest:
            src = next(a for a in rest if a != "--replace")
            i = ideas.add(src, replace="--replace" in rest, log=lambda line: print(f"{DIM}{line}{RESET}", flush=True))
            print(f"Added {BOLD}{i['id']}{RESET}: {ideas.text(i, 'en', 'about')}")
            if i["missing"]:
                print(f"{YELLOW}Needs plugins: {', '.join(i['missing'])}{RESET}")
            print(f"{DIM}Try it: lev ideas start \"{i['id']}\" [FILE …]   Keep it as your workflow: lev ideas keep \"{i['id']}\"{RESET}")
            return
        if cmd in ("rm", "remove") and len(rest) == 1:
            i = ideas.remove(rest[0])
            print(f"Removed {i['id']}.")
            return
        if cmd == "sample" and len(rest) == 2 and rest[1] == "--clear":
            ideas.set_sample(rest[0], None)
            print("Cleared.")
            return
        if cmd == "sample" and len(rest) == 3:
            i = ideas.set_sample(*rest)
            print(f"{ideas.text(i, 'en', 'name')}: example is {i['sample']['project']}/{i['sample']['file']}")
            return
        if cmd == "workflow" and 1 <= len(rest) <= 2 and rest[1:] in ([], ["--off"]):
            names = ideas.mark_workflow(rest[0], rest[1:] != ["--off"])
            print(f"Workflows listed as ideas: {', '.join(names) or 'none'}")
            return
    except (ideas.IdeaError, projects.ProjectError, ValueError) as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(1)
    print(IDEAS_USAGE, file=sys.stderr)
    sys.exit(2)


def telemetry_main(args: list[str]) -> None:
    from . import telemetry
    cmd = args[0] if args else "show"
    if cmd == "show" and len(args) <= 1:
        print(json.dumps(telemetry.report(), ensure_ascii=False, indent=2))
        sent = telemetry.settings().get("sent")
        state = ("on, sent once a day" if telemetry.uploads() else
                 "on, but not sent from a source checkout (LEV_TELEMETRY=1 to send)" if telemetry.enabled() else "off")
        last = time.strftime("%Y-%m-%d %H:%M", time.localtime(sent)) if sent else "never"
        print(f"{DIM}Usage data: {state}; last sent: {last}. This is all that is sent "
              f"(no conversations, file names, media or keys). lev telemetry on|off|send{RESET}", file=sys.stderr)
    elif cmd in ("on", "off") and len(args) == 1:
        telemetry.set_enabled(cmd == "on")
        print(f"Usage data {cmd}.")
    elif cmd == "send" and len(args) == 1:
        if not telemetry.uploads():
            print("Not sent: usage data is off, or this is a source checkout (set LEV_TELEMETRY=1).", file=sys.stderr)
            sys.exit(1)
        ok = telemetry.upload(force=True)
        print("Sent." if ok else "Could not send (network?). It will be tried again next start.")
        sys.exit(0 if ok else 1)
    else:
        print("Usage: lev telemetry [show|on|off|send]", file=sys.stderr)
        sys.exit(2)


def show_memory() -> None:
    """What 开拍 remembers (lev/memory.py), one memory after another."""
    from . import memory

    es = memory.entries()
    if not es:
        print(f"{DIM}Nothing remembered yet. Tell 开拍 \"remember …\" in a conversation, use lev memory add TEXT, "
              f"or put a .md file in {memory.DIR}{RESET}")
        return
    for e in es:
        head, *rest = e["text"].split("\n")
        print(f"{BOLD}{e['name']}{RESET} {DIM}({e['updated'][:10]}){RESET}  {head}")
        for line in rest:
            print(f"  {line}")
    print(f"{DIM}{len(es)} in {memory.DIR}: one .md file each, edit them with any editor{RESET}")


def memory_main(args: list[str]) -> None:
    """lev memory …: long-term memory (lev/memory.py)."""
    from . import memory

    try:
        if not args:
            show_memory()
            return
        if args[0] == "add" and len(args) >= 2:
            name = ""
            rest = args[1:]
            if "--name" in rest[:-1]:
                i = rest.index("--name")
                name = rest[i + 1]
                rest = rest[:i] + rest[i + 2:]
            e, new = memory.save(" ".join(rest), name)
            print(f"{'Remembered' if new else 'Changed'}: {BOLD}{e['name']}{RESET}  {e['text']}\n{DIM}{e['path']}{RESET}")
            return
        if args[0] in ("rm", "remove") and len(args) == 2:
            e = memory.remove(args[1])
            print(f"Forgotten: {e['name']}")
            return
    except memory.MemoryError_ as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(1)
    print("Usage: lev memory                          list what 开拍 remembers\n"
          "       lev memory add TEXT [--name NAME]   remember something (the same name replaces the old one)\n"
          "       lev memory rm NAME                  forget one", file=sys.stderr)
    sys.exit(2)


def knowledge_main(args: list[str]) -> None:
    """lev knowledge …: the video craft knowledge base (lev/knowledge.py)."""
    from . import knowledge as K

    lang = "zh" if "--zh" in args else "en"
    args = [a for a in args if a != "--zh"]
    try:
        if not args:
            o = K.overview(lang)
            print(f"{BOLD}Knowledge base{RESET} {DIM}({o['home']}){RESET}")
            print(f"  {o['notes']} notes ({o['user_notes']} of your own), {o['sources_fetched']}/{o['sources_listed']} "
                  f"sources downloaded ({o['sources_bytes'] / 1e6:.0f} MB of text"
                  + (f", {o['sources_index']['chunks']} pieces searchable)" if o["sources_index"] else ", not searchable yet: lev knowledge index)"))
            for t in o["topics"]:
                if t["notes"]:
                    print(f"  {BOLD}{t['name']}{RESET} {DIM}({t['id']}, {len(t['notes'])}){RESET}: "
                          + ", ".join(t["notes"][:8]) + (" …" if len(t["notes"]) > 8 else ""))
            print(f"{DIM}lev knowledge search WORDS | show ID | sources | fetch [owner/repo …] | index   (--zh: Chinese){RESET}")
            return
        cmd, rest = args[0], args[1:]
        if cmd == "search" and rest:
            where = "notes" if "--notes" in rest else "sources" if "--sources" in rest else "all"
            words = " ".join(a for a in rest if a not in ("--notes", "--sources"))
            rows = K.search(words, lang, where, "", 12)
            for r in rows:
                print(f"{BOLD}{r['ref']}{RESET} {DIM}[{r['kind']}{' · ' + r['topic'] if r['topic'] and r['kind'] == 'note' else ''}]{RESET} {r['title']}")
                print(f"  {DIM}{r['snippet']}{RESET}")
            if not rows:
                print("Nothing found.")
        elif cmd == "show" and len(rest) == 1:
            d = K.read(rest[0], lang, 100_000)
            print(f"{BOLD}{d['title']}{RESET}" + (f" {DIM}[{d['id']} · {d['topic_name']}]{RESET}" if d["kind"] == "note" else ""))
            print(d["text"])
            if d.get("links"):
                print(f"{DIM}links: {', '.join(x['id'] for x in d['links'])}{RESET}")
            if d.get("sources"):
                print(f"{DIM}sources: {', '.join(d['sources'])}{RESET}")
        elif cmd == "sources" and not rest:
            lock = K._lock()  # noqa: SLF001
            for src in K.sources_list():
                got = lock.get(src["repo"])
                mark = f"{CYAN}✓{RESET}" if got else f"{DIM}·{RESET}"
                lic = (got or {}).get("license") or src.get("license") or "?"
                print(f"{mark} {src['repo']} {DIM}[{', '.join(src.get('topics') or [])}] {lic}{RESET}")
        elif cmd == "fetch":
            r = K.fetch(rest or None, log=lambda line: print(f"{DIM}{line}{RESET}", flush=True))
            print(f"Downloaded {len(r['done'])}" + (f", {len(r['failed'])} failed: "
                                                 + ", ".join(f['repo'] for f in r['failed']) if r["failed"] else ""))
            if r.get("chunks") is not None:
                print(f"{DIM}searchable: {r['chunks']} pieces of text{RESET}")
        elif cmd == "index" and not rest:
            c = K.reindex(force=True, log=lambda line: print(f"{DIM}{line}{RESET}", flush=True))
            print(f"{c['notes']} notes" + (f", {c['sources']} pieces of the sources" if c["sources"] is not None else ""))
        else:
            raise K.KnowledgeError("Usage: lev knowledge [search WORDS [--notes|--sources] | show ID | sources | "
                                   "fetch [owner/repo …] | index] [--zh]")
    except K.KnowledgeError as e:
        print(f"{RED}{e}{RESET}", file=sys.stderr)
        sys.exit(2)


def main() -> None:
    args = sys.argv[1:]
    usage = USAGE.format(projects=projects.PROJECTS_DIR)
    if args[:1] == ["hosted"]:  # 开拍 as a website people sign in to; a request that starts with "hosted" needs quotes
        from .hosted.cli import main as hosted_main
        hosted_main(args[1:])
        return
    if args[:1] == ["run"]:  # workflows; a request that starts with "run" needs quotes: lev "run …"
        run_main(args[1:])
        return
    if args[:1] == ["review"]:  # reviewing a workflow run; a request that starts with "review" needs quotes
        review_main(args[1:])
        return
    if args[:1] == ["schedule"]:  # workflows every day; a request that starts with "schedule" needs quotes
        schedule_main(args[1:])
        return
    if args[:1] == ["workflow"]:  # sharing workflows; a request that starts with "workflow" needs quotes
        workflow_main(args[1:])
        return
    if args[:1] == ["task"]:  # background tasks; a request that starts with "task" needs quotes: lev "task …"
        task_main(args[1:])
        return
    if args[:1] == ["telemetry"]:  # a request that starts with "telemetry" needs quotes
        telemetry_main(args[1:])
        return
    if args[:1] == ["tutorial"]:  # a request that starts with "tutorial" needs quotes: lev "tutorial …"
        tutorial_main(args[1:])
        return
    if args[:1] == ["works"]:  # a request that starts with "works" needs quotes
        works_main(args[1:])
        return
    if args[:1] == ["ideas"]:  # a request that starts with "ideas" needs quotes
        ideas_main(args[1:])
        return
    if args[:1] == ["bible"]:  # a request that starts with "bible" needs quotes
        bible_main(args[1:])
        return
    if args[:1] == ["shots"]:  # a request that starts with "shots" needs quotes
        shots_main(args[1:])
        return
    if args[:1] == ["memory"]:  # a request that starts with "memory" needs quotes
        memory_main(args[1:])
        return
    if args[:1] in (["knowledge"], ["kb"]):  # a request that starts with "knowledge" needs quotes
        knowledge_main(args[1:])
        return
    # options are handled before anything starts: `lev --help` must not create a project or run a (paid) turn
    if args[:1] in (["-h"], ["--help"]):
        print(usage)
        return
    if args and re.fullmatch(r"--?[A-Za-z][\w-]*", args[0]) and args[0] not in OPTIONS:  # "-快一点" is a request
        print(f"{RED}Unknown option: {args[0]}{RESET}\n{usage}", file=sys.stderr)
        sys.exit(2)
    try:
        code = asyncio.run(amain(args))
    except KeyboardInterrupt:
        print()
        return
    if code:
        sys.exit(code)


if __name__ == "__main__":
    main()
