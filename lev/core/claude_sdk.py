"""核心实现 A：基于 Claude Agent SDK。"""

import asyncio
import base64
import json
import re
import sys
import time
import warnings
from pathlib import Path
from typing import AsyncIterator

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    CanUseToolShadowedWarning,
    ClaudeSDKClient,
    HookMatcher,
    PermissionResultAllow,
    PermissionResultDeny,
    ResultMessage,
    StreamEvent,
    TextBlock,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
    query,
)

from . import ASKER, ASKER_DESCRIPTION, ASKER_SCHEMA, LOADER, AskFn, Event, background_denied, background_job, confirm_reason, handover, loader_description, plugin_request, user_question
from .. import machine
from .providers import claude_env
from ..plugins import confirm_tools, plan as plugin_plan

# 只读工具和插件工具本来就是故意免审批的，不需要这条提醒
warnings.filterwarnings("ignore", category=CanUseToolShadowedWarning)

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"
PLUGIN_WAIT = 30  # seconds a turn waits at most for plugins still connecting
HOST = "kaipai"  # the in-process MCP server with 开拍's own tools (ask_user, plugin_load)


def system_prompt(lang: str = "en") -> str:
    """System prompt for the language mode: system.md (en) or system.zh.md (zh)."""
    name = "system.zh.md" if lang == "zh" else "system.md"
    note = machine.prompt_note(lang)  # how to use ffmpeg on this machine
    from .. import memory  # what the user asked 开拍 to remember (both cores build their prompt here)

    remembered = memory.prompt(lang)
    return ((PROMPTS_DIR / name).read_text(encoding="utf-8").rstrip("\n") + ("\n" + note + "\n" if note else "\n")
            + ("\n" + remembered if remembered else ""))


class ClaudeSdkAgent:
    def __init__(self, workdir: str, ask: AskFn | None = None, lang: str = "en", model: str = "",
                 budget_usd: float | None = None):
        # Plugins load when they are needed (lev/plugins plan()): the session starts with the basic ones, the rest
        # the agent loads with plugin_load, a tool of the in-process server "kaipai" (_load_plugin below).
        self.plan = plugin_plan(sys.executable, workdir)
        servers, plugin_tools = dict(self.plan["always"]), list(self.plan["tools"])
        self.always = set(servers)
        self.plugins = set(servers)  # ours only (the account's claude.ai connectors are not waited for)
        self.loaded: dict[str, dict] = {}  # plugins loaded in this session: name -> its servers
        from claude_agent_sdk import create_sdk_mcp_server, tool

        own = [tool(ASKER, ASKER_DESCRIPTION, ASKER_SCHEMA)(self._ask_user)]
        plugin_tools.append(f"mcp__{HOST}__{ASKER}")
        if self.plan["later"]:
            own.append(tool(LOADER, loader_description(self.plan), {"name": str})(self._load_plugin))
            plugin_tools.append(f"mcp__{HOST}__{LOADER}")
        servers[HOST] = create_sdk_mcp_server(HOST, tools=own)
        self.retried: set[str] = set()  # plugins already reconnected once in this session
        self.waited = False  # only the session's first turn waits for plugins still connecting
        self.ask = ask
        self.lang = lang
        self.options = ClaudeAgentOptions(
            system_prompt=system_prompt(lang),
            model=model or None,  # opus / sonnet / haiku / a full id; None = the SDK's default
            cwd=workdir,
            env={**machine.agent_env(), **claude_env()},  # ffmpeg wrappers first on PATH; the user's Claude key
            mcp_servers=servers,
            tools=["Read", "Glob", "Bash"],
            # 只读工具和插件工具直接放行；Bash 交给 auto 模式判断
            allowed_tools=["Read", "Glob", *plugin_tools],
            # auto：分类器自动批准大多数操作，拦下危险操作；需要人拍板时走 can_use_tool
            permission_mode="auto",
            can_use_tool=self._can_use_tool,
            # 后台 / 并行任务在执行前直接拦下（auto 模式有时会放行）
            # 清单里 confirm 的插件工具（往外发东西）：auto 模式可能自己放行，所以每次都在这里问用户
            hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[self._no_background]),
                                  *([HookMatcher(matcher="|".join(sorted(confirm)), hooks=[self._confirm])]
                                    if (confirm := confirm_tools()) else [])],
                   # 用户在这一轮中插的话：每个工具调用一结束就带给模型
                   "PostToolUse": [HookMatcher(hooks=[self._deliver])],
                   "PostToolUseFailure": [HookMatcher(hooks=[self._deliver])]},
            setting_sources=[],  # 不读用户的 Claude Code 配置，开拍自成一体
            include_partial_messages=True,  # 流式输出：边生成边显示
            # 单条消息上限：默认 1MB，Read 一张 1MB 以上的图（转成 base64 后更大）就会让整个程序崩溃
            max_buffer_size=50 * 1024 * 1024,
            max_budget_usd=budget_usd,  # 花到了就停（工作流运行）；None = 不限
        )
        self.client = ClaudeSDKClient(options=self.options)
        # 这个会话到目前一共花了多少：ResultMessage.total_cost_usd 是从会话开始累计的（一个连接里有很多轮），
        # 每轮的花费 = 这次的累计 - 上次的累计。Event 里给的是每轮的，命令行、网页、对话记录都按每轮加起来
        self.spent = 0.0
        self.notes: list[tuple[str, bool]] = []  # 插的话 (text, note)，还没交给模型（say）
        self.delivered: list[Event] = []  # 钩子刚交给模型的，run() 给出这些 steer / note 事件
        self.stopping = False  # interrupt() 叫停了这一轮
        self.asked = False  # 这一轮的请求已经发出去了（之后才能 interrupt）

    def say(self, text: str, note: bool = False) -> None:
        if text.strip():
            self.notes.append((text.strip(), note))

    async def interrupt(self) -> None:
        self.notes.clear()
        self.stopping = True
        if self.asked:
            try:
                await self.client.interrupt()
            except Exception:  # noqa: BLE001 — the turn just ended
                pass

    async def _deliver(self, input_data, tool_use_id, context):
        if not self.notes or self.stopping:
            return {}
        text, events = handover(self.notes, self.lang)
        self.notes.clear()
        self.delivered += events
        return {"hookSpecificOutput": {"hookEventName": input_data.get("hook_event_name", "PostToolUse"),
                                       "additionalContext": text}}

    async def _can_use_tool(self, tool_name, tool_input, context):
        reason = getattr(context, "decision_reason", None) or ""
        if self.ask and await self.ask(tool_name, tool_input, str(reason)):
            return PermissionResultAllow()
        return PermissionResultDeny(message="The user denied this action.")

    async def _confirm(self, input_data, tool_use_id, context):
        ok = bool(self.ask) and await self.ask(input_data.get("tool_name", ""), input_data.get("tool_input") or {},
                                               confirm_reason(self.lang))
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow" if ok else "deny",
                                       "permissionDecisionReason": "" if ok else "The user said no."}}

    async def _ask_user(self, args: dict) -> dict:
        """ask_user: a question with a few choices for the user (lev/core user_question)."""
        text, bad = await user_question(args, self.ask)
        return {"content": [{"type": "text", "text": text}], "is_error": bad}

    async def _load_plugin(self, args: dict) -> dict:
        """plugin_load: start a plugin in the middle of the conversation. The CLI takes the whole set of servers
        (mcp_set_servers: what isn't in it is dropped, what is unchanged stays connected), so the ones the session
        started with and the ones loaded before go along. Tried 2026-12-12 with SDK 0.2.190: the new tools can be
        called in the same turn."""
        def say(text: str, bad: bool = False) -> dict:
            return {"content": [{"type": "text", "text": text}], "is_error": bad}

        name, why = await plugin_request(args.get("name", ""), self.plan, self.loaded, self.ask, self.lang)
        if not name:
            return say(why, True)
        entry = self.plan["later"][name]
        want = {n: cfg for n, cfg in self.options.mcp_servers.items() if n != HOST}
        want[HOST] = {"type": "sdk", "name": HOST}
        for servers in (*self.loaded.values(), entry["servers"]):
            want.update(servers)
        try:
            r = await asyncio.wait_for(self.client._query._send_control_request(  # noqa: SLF001 — no public call yet
                {"subtype": "mcp_set_servers", "servers": want}), 60)
        except Exception as e:  # noqa: BLE001
            return say(f"Couldn't load {name}: {type(e).__name__}: {str(e)[:200]}", True)
        errors = {k: v for k, v in ((r or {}).get("errors") or {}).items() if k in entry["servers"]}
        if errors:
            return say(f"Couldn't load {name}: {json.dumps(errors, ensure_ascii=False)[:300]}", True)
        self.loaded[name] = entry["servers"]
        self.plugins |= set(entry["servers"])
        deadline = time.monotonic() + PLUGIN_WAIT
        while time.monotonic() < deadline:  # usually up within a second or two
            try:
                status = {x.get("name"): x.get("status") for x in (await self.client.get_mcp_status()).get("mcpServers") or []}
            except Exception:  # noqa: BLE001
                break
            mine = [status.get(n) for n in entry["servers"]]
            if "failed" in mine:
                return say(f"The {name} plugin failed to start. Do without it and tell the user.", True)
            if all(x == "connected" for x in mine):
                break
            await asyncio.sleep(0.3)
        return say(f"Loaded {name}. Its tools are yours now: {', '.join(entry['tools'])}.")

    async def _no_background(self, input_data, tool_use_id, context):
        tool_input = input_data.get("tool_input") or {}
        if background_job(str(tool_input.get("command", "")), tool_input):
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                           "permissionDecisionReason": background_denied(self.lang)}}
        return {}

    async def start(self) -> None:
        await self.client.connect()

    async def set_model(self, model: str) -> None:
        """Another Claude model; the conversation goes on."""
        self.options.model = model or None
        await self.client.set_model(model or None)

    async def stop(self) -> None:
        await self.client.disconnect()

    async def status(self) -> dict:
        info = {"core": "claude-agent-sdk", "provider": "claude", "mode": self.options.permission_mode}
        try:
            usage = await self.client.get_context_usage()
            info["model"] = usage.get("model")
            info["context_pct"] = usage.get("percentage")
        except Exception:
            pass
        return info

    async def reset(self) -> None:
        """丢弃当前对话，开一个新会话。"""
        try:
            await self.client.disconnect()
        except Exception:
            pass  # 连接已经坏了（比如出错后），直接换新的
        self.client = ClaudeSDKClient(options=self.options)
        self.retried, self.waited, self.spent = set(), False, 0.0  # 新会话，累计从 0 开始
        self.loaded, self.plugins = {}, set(self.always)  # 用到再加载的插件，新会话里重新加载
        await self.client.connect()

    async def run(self, request: str) -> AsyncIterator[Event]:
        try:
            async for ev in self._run(request):
                yield ev
        except Exception as e:
            # 底层出错（比如某条消息超大）后连接就不能用了：报错、换一个新会话，程序不退出
            await self.reset()
            if self.lang == "zh":
                text = f"这一步出错了，对话已重新开始，请把要求再说一遍。（{type(e).__name__}: {str(e)[:200]}）"
            else:
                text = f"Something went wrong, so the conversation was restarted. Please say your request again. ({type(e).__name__}: {str(e)[:200]})"
            yield Event("error", text)
        finally:
            self.notes.clear()  # not passed on (an error, a stop): not for the next turn

    async def _plugins_ready(self) -> None:
        """Before a turn: wait for plugins still connecting (the CLI connects them in the background and the
        model can't use one that isn't up yet), reconnect a failed one once per session. Usually a single
        quick status check: plugins come up while the user is typing. Only the session's first turn waits, so
        a plugin that never comes up costs PLUGIN_WAIT seconds once, not on every turn."""
        if not self.plugins:
            return
        first = not self.waited
        deadline = time.monotonic() + (0 if self.waited else PLUGIN_WAIT)
        self.waited = True
        while True:
            try:
                servers = (await self.client.get_mcp_status()).get("mcpServers") or []
            except Exception:  # noqa: BLE001 — an older CLI without the status call: just go on
                return
            mine = [x for x in servers if x.get("name") in self.plugins]
            if first:
                # Switching a slow plugin off (below) is meant for one session, but the CLI remembers it for the
                # project folder (disabledMcpServers in ~/.claude.json): switch ours back on when a session starts.
                # Plugins the user turned off in 开拍 aren't in self.plugins at all.
                first = False
                for x in mine:
                    if x.get("status") == "disabled":
                        try:
                            await asyncio.wait_for(self.client.toggle_mcp_server(x["name"], True), 10)
                            x["status"] = "pending"
                        except Exception:  # noqa: BLE001
                            pass
            for x in mine:
                if x.get("status") == "failed" and x["name"] not in self.retried:
                    self.retried.add(x["name"])
                    try:
                        await asyncio.wait_for(self.client.reconnect_mcp_server(x["name"]), 10)
                    except Exception:  # noqa: BLE001
                        pass
            stuck = [x["name"] for x in mine if x.get("status") == "pending"]
            if not stuck:
                return
            if time.monotonic() > deadline:
                # still not up: switch it off for this session, or the CLI waits for it again on every turn
                for name in stuck:
                    print(f"lev: plugin {name} took longer than {PLUGIN_WAIT}s to start; off for this session",
                          file=sys.stderr)
                    try:
                        await asyncio.wait_for(self.client.toggle_mcp_server(name, False), 10)
                    except Exception:  # noqa: BLE001
                        pass
                return
            await asyncio.sleep(0.3)

    async def _run(self, request: str) -> AsyncIterator[Event]:
        self.stopping, self.asked, cost = False, False, None
        self.delivered.clear()
        try:
            await self._plugins_ready()
            await self.client.query(request)
            self.asked = True
            if self.stopping:  # stopped while the plugins were coming up
                await self.client.interrupt()
            while True:
                end = None
                async for ev in self._receive():
                    if ev.kind in ("done", "error"):
                        end = ev
                        if ev.data.get("cost_usd") is not None:
                            cost = (cost or 0.0) + ev.data["cost_usd"]
                    else:
                        yield ev
                for ev in self.delivered:
                    yield ev
                self.delivered.clear()
                if end is None:
                    return
                if self.stopping:
                    yield Event("done", end.text, {**end.data, "cost_usd": cost, "stopped": True})
                    return
                if end.kind == "done" and self.notes:  # said after its last tool call: the turn goes on with it
                    text, events = handover(self.notes, self.lang)
                    self.notes.clear()
                    for ev in events:
                        yield ev
                    await self.client.query(text)
                    continue
                yield Event(end.kind, end.text, {**end.data, "cost_usd": cost})
                return
        finally:
            self.asked = False

    async def _receive(self) -> AsyncIterator[Event]:
        block_types: dict[int, str] = {}  # 正在流式生成的内容块：序号 -> 类型
        streamed_ids: set[str] = set()  # 文字已流式显示过的消息，完整消息到达时不再重复显示
        message_id = ""
        tool_names: dict[str, str] = {}  # 工具调用 id -> 工具名，给结果配对用
        async for msg in self.client.receive_response():
            for ev in self.delivered:  # handed over by the hook after the last tool call
                yield ev
            self.delivered.clear()
            if type(msg).__name__ == "ConversationResetMessage":  # 对话被换掉（如 /clear）：累计归零
                self.spent = 0.0
            elif isinstance(msg, StreamEvent):
                if msg.parent_tool_use_id:  # 子智能体的流式内容不显示
                    continue
                ev = msg.event
                t = ev.get("type")
                if t == "message_start":
                    message_id = ev.get("message", {}).get("id", "")
                elif t == "content_block_start":
                    kind = ev.get("content_block", {}).get("type", "")
                    block_types[ev.get("index", 0)] = kind
                    if kind == "text":
                        streamed_ids.add(message_id)
                        yield Event("text_start")
                elif t == "content_block_delta":
                    delta = ev.get("delta", {})
                    if delta.get("type") == "text_delta":
                        yield Event("text_delta", delta.get("text", ""))
                elif t == "content_block_stop":
                    if block_types.pop(ev.get("index", 0), "") == "text":
                        yield Event("text_end")
            elif isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock) and block.text.strip():
                        if msg.message_id not in streamed_ids:
                            yield Event("text", block.text)
                    elif isinstance(block, ToolUseBlock):
                        tool_names[block.id] = block.name
                        yield Event("tool_call", block.name, {"input": block.input, "id": block.id})
            elif isinstance(msg, UserMessage) and isinstance(msg.content, list):
                for block in msg.content:
                    if isinstance(block, ToolResultBlock):
                        yield Event(
                            "tool_result",
                            _result_text(block.content),
                            {
                                "is_error": bool(block.is_error),
                                "id": block.tool_use_id,
                                "name": tool_names.get(block.tool_use_id, ""),
                            },
                        )
            elif isinstance(msg, ResultMessage):
                total, cost = msg.total_cost_usd, None
                if total is not None:  # 这一轮的花费；累计比上次还少，说明会话中途重置过，整个算这一轮的
                    cost = total - self.spent if total >= self.spent else total
                    self.spent = total
                yield Event(
                    "error" if msg.is_error else "done",
                    msg.result or "",
                    {"cost_usd": cost, "session_id": msg.session_id, "subtype": msg.subtype},
                )


def _result_text(content) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    return "\n".join(c.get("text", "") for c in content if isinstance(c, dict))


async def name_project(request: str, files: list[str], lang: str = "en") -> dict:
    """Name + category in one tool-less Haiku call (prompts/name.md or name.zh.md)."""
    options = ClaudeAgentOptions(
        system_prompt=(PROMPTS_DIR / ("name.zh.md" if lang == "zh" else "name.md")).read_text(encoding="utf-8"),
        model="haiku",
        tools=[],
        max_turns=1,
        setting_sources=[],
        env=claude_env(),
    )
    prompt = (f"<request>\n{request[:2000]}\n</request>\n\nMedia files:\n" + ("\n".join(files[:40]) or "(none)")
              + '\n\nReply with the JSON only.')
    text, cost = "", None
    async for msg in query(prompt=prompt, options=options):
        if isinstance(msg, AssistantMessage):
            text += "".join(b.text for b in msg.content if isinstance(b, TextBlock))
        elif isinstance(msg, ResultMessage):
            cost = msg.total_cost_usd
    m = re.search(r"\{.*\}", text, re.S)
    data = json.loads(m.group(0)) if m else {}
    return {"name": str(data.get("name") or ""), "category": str(data.get("category") or ""), "cost_usd": cost}



DESCRIBE_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "frames": {"type": "array", "items": {"type": "string"}},
        "tags": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
    },
    "required": ["summary", "frames", "tags", "notes"],
}


async def describe_media(header: str, frames: list[tuple[float, str]], lang: str = "en") -> dict:
    """Describe a media file from its sampled frames in one tool-less Haiku call
    (prompts/describe.md or describe.zh.md). frames: [(seconds, jpeg path)]."""
    content: list[dict] = [{"type": "text", "text": header}]
    for i, (t, path) in enumerate(frames, 1):
        content.append({"type": "text", "text": f"Frame {i} at {t:.1f}s:"})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                     "data": base64.b64encode(Path(path).read_bytes()).decode()}})

    async def messages():
        yield {"type": "user", "message": {"role": "user", "content": content},
               "parent_tool_use_id": None, "session_id": "describe"}

    options = ClaudeAgentOptions(
        system_prompt=(PROMPTS_DIR / ("describe.zh.md" if lang == "zh" else "describe.md")).read_text(encoding="utf-8"),
        model="haiku",
        tools=[],
        max_turns=3,
        setting_sources=[],
        env=claude_env(),
        output_format={"type": "json_schema", "schema": DESCRIBE_SCHEMA},  # always valid JSON
    )
    data, cost = {}, None
    async for msg in query(prompt=messages(), options=options):
        if isinstance(msg, ResultMessage):
            cost = msg.total_cost_usd
            if msg.is_error:
                raise RuntimeError(msg.result or "describe failed")
            data = msg.structured_output or {}
    return {"summary": str(data.get("summary") or ""),
            "frames": [str(x) for x in data.get("frames") or []],
            "tags": [str(x) for x in data.get("tags") or []],
            "notes": str(data.get("notes") or ""),
            "cost_usd": cost}
