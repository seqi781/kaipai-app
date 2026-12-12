"""Core B: any model through LiteLLM (OpenAI-compatible APIs, Bailian, DeepSeek, OpenAI, Gemini, ...),
with our own tool loop: ask the model → it calls tools → run them → feed the results back → repeat.

Same interface and events as core A (claude_sdk.py), so the CLI and the web page don't care which runs.
Tools: Bash, Read (text, and images for vision models), Glob, plus every MCP plugin tool (mcp__<server>__<tool>).
Permissions: Read / Glob / plugin tools run freely; Bash runs freely unless the command looks dangerous
(rm -r, sudo, git push, ...), then the user is asked.

Which provider / model / key: lev/core/providers.py (the current selection, or one passed in).
"""

import asyncio
import base64
import json
import mimetypes
import os
import re
import sys
import time
from contextlib import AsyncExitStack
from pathlib import Path
from typing import AsyncIterator

from . import ASKER, ASKER_DESCRIPTION, ASKER_SCHEMA, LOADER, AskFn, Event, background_denied, background_job, confirm_reason, handover, loader_description, plugin_request, user_question
from .. import machine
from ..plugins import confirm_tools, plan as plugin_plan
from .providers import resolve

MAX_STEPS = 500  # tool rounds per request: only a guard against a model stuck in a loop (core A has no limit;
                 # what stops a long run is the spending limit or the user)
MAX_OUT = 30000  # characters of one tool result the model sees
STOPPED_NOTE = "Stopped by the user before this finished."
BASH_TIMEOUT = 900  # seconds; long ffmpeg exports are fine

# Bash commands that need the user's OK. rm is fine for the agent's own files (scratch files, an
# output it is redoing); it asks when rm reaches outside the project (/ ~ ..), touches the footage in
# media/, or wipes everything (*, ., the whole output/ folder).
_END = r"(?:\s|$|[;&|)])"
DANGER = re.compile(
    r"\brm\b[^;&|\n]*\s(?:/|~|\.\.|\.?/?media\b|\.?/?output/?" + _END + r"|\*" + _END + r"|\./?" + _END + r")"
    r"|\bsudo\b|\bmkfs|\bdd\s+if=|\bshutdown\b|\breboot\b|\bsystemctl\b|\bkill(all)?\b"
    r"|\bchmod\s+-R|\bchown\b|\bgit\s+(push|reset|clean)|\b(curl|wget)\b[^|]*\|\s*(ba|z)?sh|>\s*/dev/sd|\bpip3?\s+install"
)

# Commands that may reach outside the edit, besides DANGER: sending files out, deleting by search, writing
# outside the project, installing, scheduling, eval. These go to the model's judgment (_judge) first.
RISKY = re.compile(
    r"\bfind\b[^|;&\n]*\s-delete\b|\b(scp|rsync|ssh|sftp|ftp|nc|ncat|telnet)\b"
    r"|\b(curl|wget)\b[^|;&\n]*(\s-d\b|\s--data|\s-F\b|\s--form|\s-T\b|--upload-file|-X\s*(POST|PUT|DELETE))"
    r"|(?<![0-9&])>>?\s*(~|/(?!dev/null\b))|\b(mv|cp)\b[^;&|\n]*\s(/|~|\.\./)\S*\s*$"
    r"|\b(npm|pnpm|yarn|apt|apt-get|brew|uv|conda|winget|choco)\s+(install|add|remove|uninstall)\b"
    r"|\bcrontab\b|\beval\b|\bchmod\b|\bgit\s+(checkout|rebase|commit|stash)\b"
)
JUDGE_PROMPT = {
    "en": "You check one shell command that 开拍, an AI agent that edits videos, wants to run in a user's project "
          "folder. Allow it unless it could do harm the user didn't ask for: delete or overwrite things outside the "
          "project folder (or the footage in its media/ folder), send files or data to the internet, install or "
          "remove software, change the system or other programs (services, cron, shell config, permissions outside "
          "the project), stop processes it didn't start, or run code fetched from the internet. Reading, ffmpeg / "
          "ffprobe work, and making, changing or deleting the agent's own files inside the project are fine; so is "
          "anything the user's request clearly asks for. Reply with JSON only: {\"decision\": \"allow\" | \"ask\", "
          "\"reason\": \"for ask: one short sentence for the user on what could go wrong\"}.",
    "zh": "你在检查开拍（一个剪视频的 AI 智能体）想在用户项目文件夹里运行的一条命令。除非它可能造成用户没要求的损害，否则放行。"
          "损害指：删除或覆盖项目文件夹以外的东西（或项目 media/ 里的原始素材）、把文件或数据发到网上、安装或卸载软件、"
          "改动系统或别的程序（服务、定时任务、shell 配置、项目以外的权限）、结束不是它自己启动的进程、运行从网上下载的代码。"
          "读取、ffmpeg / ffprobe 处理、在项目里新建修改删除智能体自己的文件都没问题；用户的要求里明确要做的事也没问题。"
          "只回 JSON：{\"decision\": \"allow\" 或 \"ask\", \"reason\": \"ask 时写一句给用户看的话，说明可能出什么问题\"}。",
}

TOOLS = [
    {"type": "function", "function": {
        "name": "Bash",
        "description": "Run a shell command in the project folder (bash). Use it for ffmpeg / ffprobe and file "
                       "operations. Returns stdout and stderr together. Long-running commands are fine (up to 15 min).",
        "parameters": {"type": "object", "properties": {
            "command": {"type": "string", "description": "The command to run"},
            "timeout": {"type": "integer", "description": "Seconds before it is stopped (default 900)"}},
            "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "Read",
        "description": "Read a file. Text files come back with line numbers; image files (jpg, png, webp) are shown "
                       "to you as pictures; PDFs come back as their text, page by page (pages: e.g. \"1-5\", at "
                       "most 20 pages per call for long PDFs). Paths are relative to the project folder or absolute.",
        "parameters": {"type": "object", "properties": {
            "file_path": {"type": "string"},
            "offset": {"type": "integer", "description": "First line (1-based), for long files"},
            "limit": {"type": "integer", "description": "How many lines (default 2000)"},
            "pages": {"type": "string", "description": "PDF pages to read, e.g. \"3\" or \"1-5\" (default: all, up to 20)"}},
            "required": ["file_path"]}}},
    {"type": "function", "function": {
        "name": "Glob",
        "description": "Find files by pattern, e.g. 'media/**/*.mp4'. Newest first.",
        "parameters": {"type": "object", "properties": {
            "pattern": {"type": "string"},
            "path": {"type": "string", "description": "Folder to search in (default: the project folder)"}},
            "required": ["pattern"]}}},
]
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def system_prompt(lang: str) -> str:
    from .claude_sdk import system_prompt as base

    return base(lang)


STAND_IN_PRICE = (3e-6, 15e-6)  # $/token in, out: for the spending limit when the model's price is unknown
LITELLM_PREFIX = {"bailian": "dashscope", "deepseek": "deepseek", "openrouter": "openrouter", "openai": ""}


_PRICES: dict | None = None


def _price_list() -> dict:
    """LiteLLM's price list. Where LiteLLM isn't loaded (a plugin making a side call), read the copy it ships
    instead of loading it: loading it keeps ~300 MB for the life of the process and fetches the latest list."""
    if "litellm" in sys.modules:
        return getattr(sys.modules["litellm"], "model_cost", None) or {}
    global _PRICES
    if _PRICES is None:
        _PRICES = {}
        try:
            import importlib.util

            spec = importlib.util.find_spec("litellm")  # finds the package without running it
            for folder in (spec.submodule_search_locations or []) if spec else []:
                f = Path(folder) / "model_prices_and_context_window_backup.json"
                if f.is_file():
                    _PRICES = json.loads(f.read_text(encoding="utf-8"))
                    break
        except (ImportError, OSError, ValueError):
            pass
    return _PRICES


def price(cfg: dict) -> tuple[float, float] | None:
    """The model's price in $ per token (in, out): the model's "price" in llm.json ([in, out] $ per million
    tokens), else LiteLLM's price list; None when unknown (e.g. flat-rate plans)."""
    given = cfg.get("price")
    if isinstance(given, (list, tuple)) and len(given) == 2:
        return float(given[0]) / 1e6, float(given[1]) / 1e6
    try:
        prices = _price_list()
        prefix = LITELLM_PREFIX.get(cfg.get("provider", ""), "")
        for key in ([f"{prefix}/{cfg['model']}"] if prefix else []) + [cfg["model"]]:
            info = prices.get(key) or {}
            if info.get("input_cost_per_token") is not None and info.get("output_cost_per_token") is not None:
                return info["input_cost_per_token"], info["output_cost_per_token"]
    except Exception:  # noqa: BLE001
        pass
    return None


def cost_of(cfg: dict, usage) -> float | None:
    """What one call cost, from its usage; None when the price is unknown."""
    p = price(cfg)
    if not p or usage is None:
        return None
    return (getattr(usage, "prompt_tokens", 0) or 0) * p[0] + (getattr(usage, "completion_tokens", 0) or 0) * p[1]


COMPACT_AT = 0.85  # share of the context window at which the older conversation is summarized
KEEP_RECENT = 0.25  # share of the context window kept word for word (the latest rounds)
COMPACT_PROMPT = {
    "en": "You compact a conversation between a user and 开拍, an AI agent that edits videos, so 开拍 can go on "
          "without the full history. Write a summary for 开拍 itself: what the user asked for, every preference and "
          "correction they gave (aspect, length, style, music, captions …), decisions made, files made (cut versions "
          "like v3, outputs, files in media/), tool results that still matter (durations, timestamps, errors), and "
          "what is in progress or still to do. Facts only, no filler; keep paths and numbers exact. Same language as "
          "the user.",
    "zh": "你在压缩用户和开拍（一个剪视频的 AI 智能体）之间的对话，让开拍不带完整记录也能接着做。给开拍自己写一份摘要："
          "用户要什么；用户给过的每个要求和更正（画幅、时长、风格、音乐、字幕……）；做过的决定；做出来的文件（剪辑单版本如 "
          "v3、成片、media/ 里的文件）；还有用的工具结果（时长、时间点、报错）；正在做的和还没做的。只写事实，不写套话；"
          "路径和数字照原样写。用用户的语言写。",
}

PLUGIN_START_TIMEOUT = 30  # seconds a plugin gets to come up; npx / first runs can be slow

class _Stopped(Exception):
    """interrupt(): the user stopped the turn."""


_END = object()


async def _next(it):
    try:
        return await it.__anext__()
    except StopAsyncIteration:
        return _END


async def _kill(p) -> None:
    """Stop a Bash command and everything it started."""
    try:
        if os.name == "posix":
            os.killpg(p.pid, 9)
        else:
            p.kill()
    except (ProcessLookupError, PermissionError):
        pass
    try:
        await asyncio.wait_for(p.wait(), 5)
    except (asyncio.TimeoutError, asyncio.CancelledError):
        pass


class LiteLLMAgent:
    def __init__(self, workdir: str, ask: AskFn | None = None, lang: str = "en", choice: dict | None = None,
                 budget_usd: float | None = None):
        self.workdir = Path(workdir)
        self.ask = ask
        self.lang = lang
        self.cfg = choice or resolve()  # {provider, model, base_url, api_key, vision, context}
        self.messages: list[dict] = []
        self.tools = list(TOOLS)
        self.mcp: dict[str, object] = {}  # tool name → (session, plugin tool name)
        self._server_of: dict[str, str] = {}  # tool name → plugin (MCP server) name
        self._reads: set[str] = {"Read", "Glob"}  # tools that change nothing (a plugin's readOnlyHint): _side_by_side
        self._restarting = asyncio.Lock()
        self._failed: set[str] = set()
        self._retried: set[str] = set()
        self.confirm: set[str] = set()
        self.prompt_tokens = 0
        self.compactions = 0  # how many times this conversation was summarized (status, tests)
        self.budget_usd = budget_usd  # stop the session here (workflow runs); None = no limit
        self.spent = 0.0  # what this session cost so far; with an unknown price, at STAND_IN_PRICE (for the limit)
        self.turn_cost: float | None = None
        self.notes: list[tuple[str, bool]] = []  # said mid-turn (text, note), not yet given to the model (say)
        self._stop = asyncio.Event()  # interrupt()
        self.reset_messages()

    def say(self, text: str, note: bool = False) -> None:
        if text.strip():
            self.notes.append((text.strip(), note))

    async def interrupt(self) -> None:
        self.notes.clear()
        self._stop.set()

    async def _or_stop(self, aw):
        """Await aw unless the user stops the turn first (then aw is cancelled and _Stopped raised)."""
        if self._stop.is_set():
            if asyncio.iscoroutine(aw):
                aw.close()
            raise _Stopped
        task = asyncio.ensure_future(aw)
        stop = asyncio.ensure_future(self._stop.wait())
        try:
            await asyncio.wait({task, stop}, return_when=asyncio.FIRST_COMPLETED)
        except asyncio.CancelledError:
            task.cancel()
            raise
        finally:
            stop.cancel()
        if task.done():
            return task.result()
        task.cancel()
        try:
            await task
        except BaseException:  # noqa: BLE001
            pass
        raise _Stopped

    def _steer(self) -> list[Event]:
        """Hand what was said mid-turn to the model as a user message; returns its steer / note events ([] if
        nothing was said)."""
        if not self.notes:
            return []
        text, events = handover(self.notes, self.lang)
        self.notes.clear()
        self.messages.append({"role": "user", "content": text})
        return events

    def _system(self) -> str:
        """The system prompt plus the plugins' MCP server instructions (as core A gets them from the SDK)."""
        notes = [(n, getattr(self, "_instructions", {}).get(n)) for n in getattr(self, "_order", [])]
        notes = [f"## {n}\n{text.strip()}" for n, text in notes if text and text.strip()]
        base = system_prompt(self.lang)
        return base + ("\n# MCP Server Instructions\n\n" + "\n\n".join(notes) + "\n" if notes else "")

    def reset_messages(self) -> None:
        self.messages = [{"role": "system", "content": self._system()}]
        self.prompt_tokens = 0

    async def start(self) -> None:
        """Start the MCP plugins in the background and return right away; the first turn waits for them
        (_plugins_ready), so they come up while the user is typing. All plugins start at once (a slow one
        doesn't hold up the others) and each gets PLUGIN_START_TIMEOUT seconds; one that doesn't come up is
        left out. Each connection lives in its own task, so start() and stop() may be called from different
        tasks (the web server does)."""
        self._closing = asyncio.Event()
        # Plugins load when they are needed (lev/plugins plan()): the basic ones now, the rest when the model
        # calls plugin_load (_load_plugin)
        self.plan = plugin_plan(sys.executable, self.workdir)
        self._loaded: set[str] = set()
        servers = dict(self.plan["always"])
        self.confirm = confirm_tools()  # plugin tools the user OKs every time (manifest: confirm)
        self._order = list(servers)
        self._found: dict[str, list] = {}
        self._instructions: dict[str, str] = {}
        self._servers = servers
        self._failed: set[str] = set()  # plugins that didn't come up or whose connection broke
        self._retried: set[str] = set()  # restarted once already in this session (like core A's reconnect)
        self._readies = [asyncio.Event() for _ in servers]
        self._task_of = {n: asyncio.create_task(self._serve_plugin(n, cfg, e, self._found))
                         for (n, cfg), e in zip(servers.items(), self._readies)}
        self._tasks = list(self._task_of.values())

    async def _restart(self, sname: str) -> bool:
        """Start one plugin again (once per session): a plugin that failed to start, or one whose process
        died. Waits for it; True if it's up."""
        self._retried.add(sname)
        self._failed.discard(sname)
        old = self._task_of.get(sname)
        if old and not old.done():
            old.cancel()
        self._found.pop(sname, None)
        ready = asyncio.Event()
        task = asyncio.create_task(self._serve_plugin(sname, self._servers[sname], ready, self._found))
        self._task_of[sname] = task
        self._tasks.append(task)
        try:
            await asyncio.wait_for(ready.wait(), PLUGIN_START_TIMEOUT + 5)
        except asyncio.TimeoutError:
            pass
        self._rebuild()
        return sname in self._found

    async def _plugins_ready(self) -> None:
        """Before a turn: wait (at most PLUGIN_START_TIMEOUT + a little) for plugins still starting, then
        rebuild the tool list in config order, so the list (and the prompt cache) stays stable."""
        pending = [e for e in getattr(self, "_readies", []) if not e.is_set()]
        if pending:
            await asyncio.wait([asyncio.create_task(e.wait()) for e in pending], timeout=PLUGIN_START_TIMEOUT + 5)
        for sname in [n for n in getattr(self, "_order", []) if n in self._failed and n not in self._retried]:
            await self._restart(sname)
        self._rebuild()

    def _rebuild(self) -> None:
        """The tool list in config order, so the list (and the prompt cache) stays stable."""
        tools, mcp, server_of = list(TOOLS), {}, {}
        tools.append({"type": "function", "function": {"name": ASKER, "description": ASKER_DESCRIPTION,
                                                       "parameters": ASKER_SCHEMA}})
        if getattr(self, "plan", None) and self.plan["later"]:
            tools.append({"type": "function", "function": {
                "name": LOADER, "description": loader_description(self.plan),
                "parameters": {"type": "object", "properties": {"name": {"type": "string", "description": "The plugin's name"}},
                               "required": ["name"]}}})
        for sname in getattr(self, "_order", []):
            for tool, entry in self._found.get(sname, []):
                tools.append(tool)
                mcp[tool["function"]["name"]] = entry
                server_of[tool["function"]["name"]] = sname
        self.tools, self.mcp, self._server_of = tools, mcp, server_of
        if self.messages and self.messages[0]["role"] == "system":  # plugin instructions arrive with the plugins
            self.messages[0]["content"] = self._system()

    async def _load_plugin(self, args: dict) -> tuple[str, bool]:
        """plugin_load: start a plugin in the middle of the conversation; its tools join the list (after the ones
        already there, so the prompt cache holds) and its instructions join the system prompt."""
        name, why = await plugin_request(args.get("name", ""), self.plan, self._loaded, self.ask, self.lang)
        if not name:
            return why, True
        entry = self.plan["later"][name]
        waits = []
        for sname, cfg in entry["servers"].items():
            if sname in self._servers:
                continue
            self._servers[sname] = cfg
            self._order.append(sname)
            ready = asyncio.Event()
            task = asyncio.create_task(self._serve_plugin(sname, cfg, ready, self._found))
            self._task_of[sname] = task
            self._tasks.append(task)
            waits.append(ready)
        for ready in waits:
            try:
                await asyncio.wait_for(ready.wait(), PLUGIN_START_TIMEOUT + 5)
            except asyncio.TimeoutError:
                pass
        self._rebuild()
        down = [n for n in entry["servers"] if n not in self._found]
        if down:
            return f"The {name} plugin failed to start. Do without it and tell the user.", True
        self._loaded.add(name)
        notes = "\n\n".join(t.strip() for n in entry["servers"] if (t := self._instructions.get(n) or "").strip())
        return (f"Loaded {name}. Its tools are yours now: {', '.join(entry['tools'])}."
                + (f"\nHow to use it:\n{notes}" if notes else "")), False

    def _plugin_log(self):
        """Where a plugin's own messages (its stderr) go: .lev/plugins.log in the project, out of the terminal and
        the task log (core A keeps them out of sight too); nowhere outside a project. Past 2 MB it starts over."""
        try:
            f = Path(self.workdir) / ".lev" / "plugins.log"
            if not f.parent.is_dir():
                return open(os.devnull, "w")
            return open(f, "w" if f.is_file() and f.stat().st_size > 2_000_000 else "a", encoding="utf-8")
        except OSError:
            return open(os.devnull, "w")

    async def _serve_plugin(self, sname: str, cfg: dict, ready: asyncio.Event, found: dict) -> None:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        try:
            async with AsyncExitStack() as stack:
                async def connect():
                    params = StdioServerParameters(command=cfg["command"], args=cfg.get("args", []),
                                                   env={**os.environ, **(cfg.get("env") or {})},
                                                   cwd=str(self.workdir))
                    errlog = stack.enter_context(self._plugin_log())
                    read, write = await stack.enter_async_context(stdio_client(params, errlog=errlog))
                    session = await stack.enter_async_context(ClientSession(read, write))
                    init = await session.initialize()
                    self._instructions[sname] = getattr(init, "instructions", None) or ""
                    return session, (await session.list_tools()).tools

                t0 = time.monotonic()
                session, tools = await asyncio.wait_for(connect(), PLUGIN_START_TIMEOUT)
                entries = []
                for t in tools:
                    schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None)
                    name = f"mcp__{sname}__{t.name}"[:64]
                    entries.append(({"type": "function", "function": {
                        "name": name, "description": t.description or "",
                        "parameters": schema or {"type": "object", "properties": {}}}}, (session, t.name)))
                    hints = getattr(t, "annotations", None)
                    if getattr(hints, "read_only_hint", None) or getattr(hints, "readOnlyHint", None):
                        self._reads.add(name)
                found[sname] = entries
                ready.set()
                await self._closing.wait()
        except (Exception, asyncio.CancelledError) as e:  # noqa: BLE001 — one broken plugin must not stop 开拍
            if not isinstance(e, asyncio.CancelledError) and not self._closing.is_set():
                self._failed.add(sname)
                slow = "t0" in locals() and time.monotonic() - t0 >= PLUGIN_START_TIMEOUT - 0.5
                why = f"took longer than {PLUGIN_START_TIMEOUT}s to start" if slow else f"failed to start: {e}"
                print(f"lev: plugin {sname} {why} (its own messages: .lev/plugins.log)", file=sys.stderr)
        finally:
            ready.set()

    async def stop(self) -> None:
        tasks = getattr(self, "_tasks", None)
        if not tasks:
            return
        self._closing.set()
        done, pending = await asyncio.wait(tasks, timeout=10)
        for t in pending:
            t.cancel()
        self._tasks = []
        self.tools = list(TOOLS)
        self.mcp = {}

    async def reset(self) -> None:
        self.reset_messages()

    async def set_model(self, model: str) -> None:
        """Another model of the same provider; the conversation goes on."""
        self.cfg = resolve(self.cfg["provider"], model)

    async def status(self) -> dict:
        return {"core": "litellm", "provider": self.cfg["provider"], "model": self.cfg["model"], "mode": "auto",
                "context_pct": round(100 * self.prompt_tokens / self.cfg["context"], 1) if self.prompt_tokens else 0}

    def _charge(self, usage) -> None:
        """Add one call's cost to this turn and to the session (the spending limit)."""
        if usage is None:
            return
        cost = cost_of(self.cfg, usage)
        if cost is not None:
            self.turn_cost = (self.turn_cost or 0.0) + cost
        else:
            p = STAND_IN_PRICE
            cost = (getattr(usage, "prompt_tokens", 0) or 0) * p[0] + (getattr(usage, "completion_tokens", 0) or 0) * p[1]
        self.spent += cost

    async def _judge(self, cmd: str) -> tuple[bool, str]:
        """Like core A's auto mode: a command that looks risky is judged by the model with the context (the
        project folder, what the user asked). (True, "") = run it; (False, reason) = ask the user first.
        If the judging fails, ask."""
        zh = self.lang == "zh"
        fallback = "这条命令可能删除或改动剪辑以外的东西。" if zh else "This command can delete or change things outside the edit."
        asked = next((m["content"] for m in reversed(self.messages)
                      if m["role"] == "user" and isinstance(m["content"], str)), "")
        content = (f"Project folder: {self.workdir}\nThe user's latest request:\n<request>\n{asked[:3000]}\n</request>\n"
                   f"Command:\n<command>\n{cmd[:4000]}\n</command>")
        try:
            data, cost = await _json_call(self.cfg, JUDGE_PROMPT["zh" if zh else "en"], content)
        except Exception:  # noqa: BLE001
            return False, fallback
        if cost is not None:
            self.turn_cost = (self.turn_cost or 0.0) + cost
            self.spent += cost
        if str(data.get("decision", "")).lower() == "allow":
            return True, ""
        return False, str(data.get("reason") or "").strip()[:300] or fallback

    def _over_budget(self) -> bool:
        return self.budget_usd is not None and self.spent >= self.budget_usd

    async def run(self, request: str) -> AsyncIterator[Event]:
        self.turn_cost = None
        self._stop.clear()
        keep = len(self.messages)
        try:
            async for ev in self._run(request):
                yield ev
        except Exception as e:  # noqa: BLE001
            del self.messages[keep:]  # a half-finished round would confuse the next request
            name = type(e).__name__
            msg = str(e).replace(self.cfg["api_key"], "***") if self.cfg["api_key"] else str(e)
            if self.lang == "zh":
                text = f"这一步出错了，请把要求再说一遍。（{name}: {msg[:300]}）"
            else:
                text = f"Something went wrong; please say your request again. ({name}: {msg[:300]})"
            yield Event("error", text, {"cost_usd": self.turn_cost})
        finally:
            self.notes.clear()  # not passed on (an error, a stop): not for the next turn

    async def _run(self, request: str) -> AsyncIterator[Event]:
        import litellm

        await self._plugins_ready()

        litellm.suppress_debug_info = True
        self.messages.append({"role": "user", "content": request})
        for _ in range(MAX_STEPS):
            self._trim()
            if self.prompt_tokens >= self.cfg["context"] * COMPACT_AT:
                await self._compact()
            text, think, calls, in_text, last_usage = "", "", {}, False, None
            try:
                try:
                    stream = await self._or_stop(self._stream(litellm))
                except litellm.ContextWindowExceededError:  # still too long: summarize now and try once more
                    await self._compact(force=True)
                    stream = await self._or_stop(self._stream(litellm))
                async for chunk in self._chunks(stream):
                    usage = getattr(chunk, "usage", None)
                    if usage and getattr(usage, "prompt_tokens", None):
                        self.prompt_tokens = usage.prompt_tokens
                        last_usage = usage
                    if not chunk.choices:
                        continue
                    delta = chunk.choices[0].delta
                    think += getattr(delta, "reasoning_content", None) or ""  # thinking models: not shown
                    if getattr(delta, "content", None):
                        if not in_text:
                            in_text = True
                            yield Event("text_start")
                        text += delta.content
                        yield Event("text_delta", delta.content)
                    for tc in getattr(delta, "tool_calls", None) or []:
                        c = calls.setdefault(tc.index or 0, {"id": "", "name": "", "args": ""})
                        if tc.id:
                            c["id"] = tc.id
                        if tc.function and tc.function.name:
                            c["name"] += tc.function.name
                        if tc.function and tc.function.arguments:
                            c["args"] += tc.function.arguments
            except _Stopped:
                if in_text:
                    yield Event("text_end")
                self._charge(last_usage)
                if text:  # what it said before the stop stays in the conversation
                    self.messages.append({"role": "assistant", "content": text})
                yield self._stopped()
                return
            if in_text:
                yield Event("text_end")
            self._charge(last_usage)

            calls = [c for _, c in sorted(calls.items())]
            for k, c in enumerate(calls):
                c["id"] = c["id"] or f"call_{len(self.messages)}_{k}"
            msg: dict = {"role": "assistant", "content": text or None}
            if think and calls:  # some thinking models want their reasoning back while they're using tools
                msg["reasoning_content"] = think
            if calls:
                msg["tool_calls"] = [{"id": c["id"], "type": "function",
                                      "function": {"name": c["name"], "arguments": c["args"] or "{}"}} for c in calls]
            self.messages.append(msg)
            if not calls:
                if said := self._steer():  # said after its last tool call: the turn goes on with it
                    for ev in said:
                        yield ev
                    continue
                yield Event("done", text, {"cost_usd": self.turn_cost, "session_id": None})  # None: price unknown
                return
            if self._over_budget():  # like core A's max_budget_usd: the turn ends as an error
                why = (f"已到这次的花费上限（${self.budget_usd:g}），先停下了。" if self.lang == "zh"
                       else f"Stopped: reached this session's spending limit (${self.budget_usd:g}).")
                yield Event("error", why, {"cost_usd": self.turn_cost, "session_id": None,
                                           "subtype": "error_max_budget_usd"})
                return

            images: list[tuple[str, str]] = []
            stopped = False
            for group in self._side_by_side(calls):
                todo = []  # (call, arguments, what's wrong with them)
                for c in group:
                    bad = ""  # arguments that aren't a JSON object (often a long text cut off or not escaped)
                    try:
                        args = json.loads(c["args"] or "{}")
                    except ValueError as e:
                        args, bad = {}, str(e)
                    if not isinstance(args, dict):
                        args, bad = {}, "not a JSON object"
                    if stopped:  # every call needs a result, or the next request is refused
                        self.messages.append({"role": "tool", "tool_call_id": c["id"], "content": STOPPED_NOTE})
                        continue
                    yield Event("tool_call", c["name"], {"input": args, "id": c["id"]})
                    todo.append((c, args, bad))
                if not todo:
                    continue
                try:
                    results = await self._or_stop(asyncio.gather(*(self._checked(*x) for x in todo)))
                except _Stopped:
                    stopped, results = True, [(STOPPED_NOTE, True, None)] * len(todo)
                for (c, _, _), (out, err, image) in zip(todo, results):
                    if image:
                        images.append(image)
                    yield Event("tool_result", out, {"is_error": err, "id": c["id"], "name": c["name"]})
                    self.messages.append({"role": "tool", "tool_call_id": c["id"], "content": out[:MAX_OUT]})
            if images:  # tool results can't carry pictures in this format: show them in a user message,
                # labelled without words (no English "user" line in someone else's conversation: a model may
                # take it as the user switching language; seen twice in a long Chinese run)
                self.messages.append({"role": "user", "content": [
                    {"type": "text", "text": "[Read] " + ", ".join(p for p, _ in images)},
                    *({"type": "image_url", "image_url": {"url": url}} for _, url in images)]})
            if stopped or self._stop.is_set():
                yield self._stopped()
                return
            for ev in self._steer():
                yield ev
        yield Event("error", "Stopped after too many steps." if self.lang != "zh" else "步骤太多，先停下了。",
                    {"cost_usd": self.turn_cost})

    async def _chunks(self, stream):
        """The stream's chunks, until the user stops the turn."""
        while (chunk := await self._or_stop(_next(stream))) is not _END:
            yield chunk

    def _stopped(self) -> Event:
        return Event("done", "", {"cost_usd": self.turn_cost, "session_id": None, "stopped": True})

    async def _stream(self, litellm):
        return await litellm.acompletion(
            model="openai/" + self.cfg["model"], api_base=self.cfg["base_url"] or None, api_key=self.cfg["api_key"] or None,
            messages=self.messages, tools=self.tools, stream=True, stream_options={"include_usage": True},
        )

    async def _compact(self, force: bool = False) -> None:
        """Running out of context (as core A's auto-compact): the model summarizes the older part of the
        conversation, which is replaced by the summary; the last rounds stay as they are. A round starts at an
        assistant message, so no tool call is separated from its result."""
        keep_chars = int(self.cfg["context"] * 3 * KEEP_RECENT)  # ~3 characters per token
        starts = [i for i, m in enumerate(self.messages) if i > 1 and m["role"] == "assistant"]
        cut, size = None, 0
        for i in reversed(starts):
            size = sum(len(json.dumps(m, ensure_ascii=False)) for m in self.messages[i:])
            if size > keep_chars:
                break
            cut = i
        if cut is None:  # even the last round is too big: summarize all but the last round
            cut = starts[-1] if starts else None
        if not cut or cut <= 2:
            if force:  # nothing older to summarize: cut tool results hard
                for m in self.messages:
                    if m["role"] == "tool" and len(m["content"]) > 2000:
                        m["content"] = m["content"][:2000] + "\n[… trimmed to save context]"
            return
        old = self.messages[1:cut]
        lines = []
        for m in old:
            c = m.get("content")
            if isinstance(c, list):
                c = " ".join(x.get("text", "") for x in c if x.get("type") == "text")
            c = (c or "")[:3000 if m["role"] == "tool" else 20000]
            calls = "; ".join(f"{t['function']['name']}({t['function']['arguments'][:500]})"
                              for t in m.get("tool_calls") or [])
            lines.append(f"[{m['role']}] {c}" + (f" [calls: {calls}]" if calls else ""))
        text = "\n".join(lines)
        limit = int(self.cfg["context"] * 3 * 0.6)
        if len(text) > limit:  # keep the start (the first requests) and the end (the latest state)
            text = text[: limit // 3] + "\n[…]\n" + text[-(limit - limit // 3):]
        import litellm

        r = await litellm.acompletion(
            model="openai/" + self.cfg["model"], api_base=self.cfg["base_url"] or None, api_key=self.cfg["api_key"] or None,
            messages=[{"role": "system", "content": COMPACT_PROMPT["zh" if self.lang == "zh" else "en"]},
                      {"role": "user", "content": text}], timeout=300)
        self._charge(getattr(r, "usage", None))
        summary = (r.choices[0].message.content or "").strip()
        head = ("[前面的对话已压缩成摘要，以节省上下文]\n" if self.lang == "zh"
                else "[The earlier conversation, summarized to save context]\n")
        self.messages = [self.messages[0], {"role": "user", "content": head + summary}, *self.messages[cut:]]
        self.prompt_tokens = sum(len(json.dumps(m, ensure_ascii=False)) for m in self.messages) // 3
        self.compactions += 1

    def _trim(self) -> None:
        """Running out of context: shorten old tool results (keep the last few rounds intact)."""
        if self.prompt_tokens < self.cfg["context"] * 0.7:
            return
        tools = [m for m in self.messages if m["role"] == "tool"]
        for m in tools[:-6]:
            if len(m["content"]) > 300:
                m["content"] = m["content"][:300] + "\n[… trimmed to save context]"
        for m in self.messages[:-6]:
            if m["role"] == "user" and isinstance(m["content"], list):
                m["content"] = [p for p in m["content"] if p.get("type") == "text"]

    def _path(self, p: str) -> Path:
        q = Path(p).expanduser()
        return q if q.is_absolute() else self.workdir / q

    def _side_by_side(self, calls: list[dict]) -> list[list[dict]]:
        """The calls of one answer in groups that run at the same time, as core A does: neighbours that change
        nothing (Read, Glob, plugin tools with readOnlyHint) together, every other call by itself, in order."""
        groups: list[list[dict]] = []
        for c in calls:
            if groups and c["name"] in self._reads and groups[-1][-1]["name"] in self._reads:
                groups[-1].append(c)
            else:
                groups.append([c])
        return groups

    async def _checked(self, c: dict, args: dict, bad: str) -> tuple[str, bool, tuple[str, str] | None]:
        """_call, unless its arguments came through broken: without them the model would only hear "field required"."""
        if bad:
            return (f"Not run: the arguments weren't a valid JSON object ({bad}; {len(c['args'])} characters "
                    "came through). Send the call again with valid JSON: quotes, backslashes and line breaks "
                    "inside strings escaped; a very long text may be cut off, so split it or write it to a "
                    "file first."), True, None
        return await self._call(c["name"], args)

    async def _call(self, name: str, args: dict) -> tuple[str, bool, tuple[str, str] | None]:
        """Run one tool: (output text, is_error, (path, data url) if an image was read)."""
        try:
            if name == "Bash":
                return (*await self._bash(args), None)
            if name == "Read":
                return self._read(args)
            if name == "Glob":
                return self._glob(args), False, None
            if name == LOADER:
                return (*await self._load_plugin(args), None)
            if name == ASKER:
                return (*await user_question(args, self.ask), None)
            if name in self.mcp:
                if name in self.confirm and not (self.ask and await self.ask(name, args, confirm_reason(self.lang))):
                    return "The user said no.", True, None
                session, tool = self.mcp[name]
                try:
                    r = await session.call_tool(tool, args)
                except Exception:  # noqa: BLE001 — the plugin's process died or the connection broke
                    sname = self._server_of.get(name)
                    async with self._restarting:  # of several calls side by side, the first one restarts it
                        if self.mcp.get(name, (session,))[0] is session and (
                                not sname or sname in self._retried or not await self._restart(sname)):
                            raise
                    if name not in self.mcp:
                        raise
                    session, tool = self.mcp[name]
                    r = await session.call_tool(tool, args)
                text = "\n".join(getattr(c, "text", "") for c in r.content if getattr(c, "type", "") == "text")
                err = getattr(r, "is_error", None) if hasattr(r, "is_error") else getattr(r, "isError", False)
                # a picture in the result (as core A passes it on): shown to vision models like a Read image
                pic = next((c for c in r.content if getattr(c, "type", "") == "image" and getattr(c, "data", "")), None)
                image = None
                if pic is not None and self.cfg["vision"]:
                    mime = getattr(pic, "mime_type", None) or getattr(pic, "mimeType", None) or "image/png"
                    image = (f"{name} result", f"data:{mime};base64,{pic.data}")
                    text = text or "Picture shown below."
                return text or "(no output)", bool(err), image
            return f"Unknown tool: {name}", True, None
        except Exception as e:  # noqa: BLE001
            return f"{type(e).__name__}: {e}", True, None

    async def _bash(self, args: dict) -> tuple[str, bool]:
        cmd = str(args.get("command", ""))
        if background_job(cmd, args):
            return background_denied(self.lang), True
        if DANGER.search(cmd) or RISKY.search(cmd):
            ok, reason = await self._judge(cmd)
            if not ok and not (self.ask and await self.ask("Bash", args, reason)):
                return "The user denied this command.", True
        env = {**os.environ, **machine.agent_env()}
        sh = machine.bash()  # /bin/bash, or Git Bash on Windows; else the system shell
        io = dict(cwd=self.workdir, env=env, stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE,
                  stderr=asyncio.subprocess.STDOUT)
        if os.name == "posix":
            io["start_new_session"] = True  # its own process group, so stopping it stops what it started too
        p = await (asyncio.create_subprocess_exec(sh, "-c", cmd, **io) if sh
                   else asyncio.create_subprocess_shell(cmd, **io))
        try:
            out, _ = await asyncio.wait_for(p.communicate(), timeout=int(args.get("timeout") or BASH_TIMEOUT))
        except asyncio.TimeoutError:
            await _kill(p)
            return "Stopped: the command took too long.", True
        except asyncio.CancelledError:  # the user stopped the turn
            await _kill(p)
            raise
        text = out.decode(errors="replace")
        if len(text) > MAX_OUT:
            text = text[: MAX_OUT // 3] + f"\n[… {len(text) - MAX_OUT} characters cut …]\n" + text[-MAX_OUT // 2:]
        return (text or "(no output)") + (f"\n[exit code {p.returncode}]" if p.returncode else ""), p.returncode != 0

    def _read(self, args: dict) -> tuple[str, bool, tuple[str, str] | None]:
        f = self._path(str(args.get("file_path", "")))
        if not f.is_file():
            return f"No such file: {f}", True, None
        if f.suffix.lower() in IMAGE_EXTS:
            if not self.cfg["vision"]:
                return "This model can't look at images.", True, None
            if f.stat().st_size > 8 * 1024 * 1024:
                return "Image too large (over 8 MB); make a smaller copy with ffmpeg first.", True, None
            mime = mimetypes.guess_type(f.name)[0] or "image/jpeg"
            url = f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
            return f"Image {f.name} is shown below.", False, (str(args.get("file_path")), url)
        if f.suffix.lower() == ".pdf":
            return self._read_pdf(f, str(args.get("pages") or ""))
        raw = f.read_bytes()[:5_000_000]
        if b"\0" in raw[:8000]:
            return "This is a binary file; use ffprobe or a plugin tool instead.", True, None
        lines = raw.decode(errors="replace").splitlines()
        start = max(1, int(args.get("offset") or 1))
        n = int(args.get("limit") or 2000)
        body = "\n".join(f"{i:>6}\t{line[:2000]}" for i, line in enumerate(lines[start - 1:start - 1 + n], start))
        return (body or "(empty file)")[:MAX_OUT], False, None

    def _read_pdf(self, f: Path, pages: str) -> tuple[str, bool, None]:
        """A PDF's text, page by page (core A's Read reads PDFs too). Scanned pages have no text: say so."""
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(f))
            n = len(reader.pages)
            m = re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+))?\s*", pages) if pages else None
            if pages and not m:
                return 'pages: a page or a range, e.g. "3" or "1-5".', True, None
            first, last = (int(m.group(1)), int(m.group(2) or m.group(1))) if m else (1, n)
            first, last = max(1, first), min(n, last)
            if last - first >= 20:
                if pages:
                    return f"At most 20 pages per call; this PDF has {n}. Ask for a range like \"1-20\".", True, None
                last = first + 19
            parts = []
            for i in range(first, last + 1):
                text = (reader.pages[i - 1].extract_text() or "").strip()
                parts.append(f"--- page {i} ---\n{text or '(no text on this page: probably a scan or a picture)'}")
        except Exception as e:  # noqa: BLE001
            return f"Can't read this PDF: {type(e).__name__}: {e}", True, None
        more = f"\n[pages {first}-{last} of {n}; ask for more with pages]" if last < n or first > 1 else ""
        return ("\n\n".join(parts) or "(empty PDF)")[:MAX_OUT] + more, False, None

    def _glob(self, args: dict) -> str:
        base = self._path(str(args.get("path") or "."))
        hits = [p for p in base.glob(str(args.get("pattern", "*"))) if p.is_file()]
        hits.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        rel = [str(p.relative_to(self.workdir)) if p.is_relative_to(self.workdir) else str(p) for p in hits[:200]]
        return "\n".join(rel) or "No files found."


# ---------- one-shot side tasks (naming a project, describing media) on the user's own provider ----------

async def _json_call(cfg: dict, system: str, content, tries: int = 2) -> tuple[dict, float | None]:
    """One tool-less call that must answer with a JSON object; asks once more if it doesn't parse.
    A plain request to the provider's OpenAI-compatible endpoint (what "test connection" uses), not LiteLLM:
    these calls also run inside plugins (a breakdown describing its shots), where loading LiteLLM would keep
    ~300 MB for as long as the plugin runs."""
    from types import SimpleNamespace

    from .providers import ProviderError, _request

    p = {**cfg, "base_url": cfg.get("base_url") or "https://api.openai.com/v1"}
    messages = [{"role": "system", "content": system}, {"role": "user", "content": content}]
    last, cost = "", None
    for _ in range(tries):
        for wait in (3, 10, None):  # busy (429) or a server error (5xx): try twice more, a bit later
            try:
                r = await asyncio.to_thread(_request, p, "/chat/completions",
                                            {"model": cfg["model"], "messages": messages}, 180)
                break
            except ProviderError as e:
                if wait is None or not re.match(r"(429|5\d\d):", str(e)):
                    raise
                await asyncio.sleep(wait)
        usage = r.get("usage")
        c = cost_of(cfg, SimpleNamespace(**usage) if isinstance(usage, dict) else None)
        cost = None if c is None else (cost or 0.0) + c
        last = (((r.get("choices") or [{}])[0] or {}).get("message") or {}).get("content") or ""
        if isinstance(last, list):  # an answer in parts
            last = "".join(x.get("text", "") for x in last if isinstance(x, dict))
        m = re.search(r"\{.*\}", last, re.S)
        if m:
            try:
                return json.loads(m.group(0)), cost
            except ValueError:
                pass
        messages += [{"role": "assistant", "content": last},
                     {"role": "user", "content": "Reply with the JSON object only, nothing else."}]
    raise RuntimeError(f"no JSON in the answer: {last[:200]}")


async def name_project(cfg: dict, request: str, files: list[str], lang: str = "en") -> dict:
    """Core B's name_project (same prompt files as core A)."""
    from .claude_sdk import PROMPTS_DIR

    system = (PROMPTS_DIR / ("name.zh.md" if lang == "zh" else "name.md")).read_text(encoding="utf-8")
    prompt = (f"<request>\n{request[:2000]}\n</request>\n\nMedia files:\n" + ("\n".join(files[:40]) or "(none)")
              + '\n\nReply with the JSON only.')
    data, cost = await _json_call(cfg, system, prompt)
    return {"name": str(data.get("name") or ""), "category": str(data.get("category") or ""), "cost_usd": cost}


async def describe_media(cfg: dict, header: str, frames: list[tuple[float, str]], lang: str = "en") -> dict:
    """Core B's describe_media: the frames go in as images (the model must have vision)."""
    from .claude_sdk import PROMPTS_DIR

    system = (PROMPTS_DIR / ("describe.zh.md" if lang == "zh" else "describe.md")).read_text(encoding="utf-8")
    content: list[dict] = [{"type": "text", "text": header}]
    for i, (t, path) in enumerate(frames, 1):
        content.append({"type": "text", "text": f"Frame {i} at {t:.1f}s:"})
        url = "data:image/jpeg;base64," + base64.b64encode(Path(path).read_bytes()).decode()
        content.append({"type": "image_url", "image_url": {"url": url}})
    content.append({"type": "text", "text": "Reply with one JSON object with the fields summary, frames, tags, notes."})
    data, cost = await _json_call(cfg, system, content)
    return {"summary": str(data.get("summary") or ""),
            "frames": [str(x) for x in data.get("frames") or []],
            "tags": [str(x) for x in data.get("tags") or []],
            "notes": str(data.get("notes") or ""),
            "cost_usd": cost}
