"""开拍核心接口。

入口插件（命令行、以后的网页）只认这里的接口：
    agent.run(要求) -> 异步产出 Event
核心的具体实现可以替换：A = Claude Agent SDK（claude_sdk.py），B = LiteLLM + 自己的工具循环（litellm_loop.py）。
"""

import re
from dataclasses import dataclass, field
from typing import AsyncIterator, Awaitable, Callable, Protocol

# 入口插件提供的「问用户」函数：(工具名, 参数, 原因) -> 是否批准
# Asks the user: an approval (returns a bool) or, for ask_user, a question (returns the answer as text; False or ""
# when nobody answered).
AskFn = Callable[[str, dict, str], Awaitable["bool | str"]]

# 后台 / 并行任务：智能体结束这一轮后没人管，成片交不出来，几个一起跑还会把内存吃光（2026-12-07 实测）。
# 先去掉 heredoc 正文和引号里的字（Python 的 a & b、文字里的「&」不算），再找 & / nohup / setsid / disown
_HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2[ \t]*(?=\n|$)", re.S)
_QUOTED = re.compile(r"'[^']*'|\"(?:[^\"\\]|\\.)*\"")
_BACKGROUND = re.compile(r"\b(?:nohup|setsid|disown)\b|(?<![&>|<])&(?![&>])")


def background_job(command: str, tool_input: dict | None = None) -> bool:
    """Would this shell command leave work running in the background or run jobs in parallel?"""
    if tool_input and tool_input.get("run_in_background"):
        return True
    return bool(_BACKGROUND.search(_QUOTED.sub("''", _HEREDOC.sub("<<EOF", command))))


def confirm_reason(lang: str = "en") -> str:
    """Why 开拍 asks before a plugin tool marked confirm (it sends something outside this computer)."""
    if lang == "zh":
        return "这一步会把内容发到这台电脑以外（比如在 GitHub 上提 PR），先请你确认。"
    return "This sends something outside this computer (e.g. opens a pull request on GitHub), so it needs your OK."


def background_denied(lang: str = "en") -> str:
    """What the agent is told when background_job() stops a command."""
    if lang == "zh":
        return ("不能后台或并行运行（`&`、nohup、run_in_background）：这一轮结束后没人管它们，用户拿不到结果，"
                "几个一起跑还会把内存吃光。请在前台一次只跑一个、等它跑完（需要的话把超时设长，最多 10 分钟）；"
                "更久的任务先做轻一点（更短、更低分辨率、更少帧），或者先问用户。")
    return ("Background and parallel jobs (`&`, nohup, run_in_background) aren't allowed: once your turn ends nobody "
            "watches them, the user gets nothing, and several at once can use up the memory. Run one command at a "
            "time in the foreground and wait for it (set a longer timeout if needed, up to 10 minutes); make longer "
            "jobs lighter first (shorter, lower resolution, fewer frames) or ask the user.")


# ---------- 插件用到再加载（两套内核共用的规矩；怎么启动插件各自实现） ----------

LOADER = "plugin_load"  # the tool the agent calls (core A: mcp__kaipai__plugin_load, core B: plugin_load)


def loader_description(plan: dict) -> str:
    """What the agent reads about plugin_load: the rule, and one line per plugin it can load (lev/plugins plan())."""
    lines = [f"- {name}: {p['about']}" for name, p in plan["later"].items()]
    off = [f"{name} ({'needs a key' if why == 'needs_key' else 'switched off'})" for name, why in plan.get("unready") or []]
    return ("Load a plugin: its tools become yours right away, for the rest of this conversation. Only the basic "
            "plugins (cutting, transcription, memory) are loaded at the start; everything else 开拍 can do is in the "
            "plugins below. Load the one that fits before you do that kind of work, and always before you tell the "
            "user something can't be done. Loading is cheap, but don't load what you won't use. The first time a "
            "plugin is ever used the user is asked once; if they say no, do without it.\nPlugins you can load:\n"
            + "\n".join(lines)
            + ("\nInstalled but not usable now (the user can fix that on the plugins page): " + ", ".join(off) if off else ""))


def loader_reason(name: str, entry: dict, lang: str = "en") -> str:
    """What the user reads the one time 开拍 asks before it loads a plugin."""
    i18n = (entry.get("i18n") or {}).get(lang) or (entry.get("i18n") or {}).get("en") or {}
    label, about = i18n.get("name") or name, i18n.get("description") or ""
    if lang == "zh":
        return f"开拍想用「{label}」插件，这是第一次用它。{about} 同意后，以后用它不再问。"
    return f"开拍wants to use the \"{label}\" plugin for the first time. {about} Say yes and it won't ask again.".replace("开拍wants", "开拍 wants")


# ---- ask_user: a question with a few choices, shown to the user as a card (web) or a numbered list (CLI) ----
ASKER = "ask_user"  # core A: mcp__kaipai__ask_user, core B: ask_user
ASKER_DESCRIPTION = (
    "Ask the user one question with 2-4 short choices; they pick one (or type something else). Use it before the "
    "first version of a video when they haven't given the aspect ratio or the length, and when a request can be "
    "read in clearly different ways. Put the choice you'd recommend first. Don't ask about small things, and "
    "don't ask the same thing twice. Write the question and the choices in the user's language. Returns the user's answer; when nobody "
    "is there to answer (a background run), it says so: then choose the most sensible option yourself and say what "
    "you assumed.")
ASKER_SCHEMA = {
    "type": "object",
    "properties": {
        "question": {"type": "string", "description": "One short question"},
        "options": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 4,
                    "description": "2-4 short choices, the recommended one first"},
    },
    "required": ["question", "options"],
}
_NOBODY = ("Nobody answered (no one is watching, or they closed the question). Choose the most sensible option "
           "yourself, go on, and say in your reply what you assumed.")


async def user_question(args: dict, ask: AskFn | None) -> tuple[str, bool]:
    """ask_user for both cores: (what the agent reads, is it an error)."""
    question = str(args.get("question") or "").strip()
    options = args.get("options") or []
    if isinstance(options, str):
        options = [options]
    options = [str(o).strip() for o in options if str(o).strip()][:4]
    if not question:
        return "Give a question.", True
    if not ask:
        return _NOBODY, False
    answer = await ask(ASKER, {"question": question[:500], "options": options}, "")
    if isinstance(answer, str) and answer.strip():
        return f"The user answered: {answer.strip()[:2000]}", False
    return _NOBODY, False


async def plugin_request(name: str, plan: dict, loaded, ask: AskFn | None, lang: str = "en") -> tuple[str | None, str]:
    """The agent asked for a plugin. Returns (the plugin to start, "") or (None, what to tell the agent).
    A plugin's first load ever needs the user's yes (asked here, then remembered: lev/plugins approve());
    with nobody to ask (a workflow run, a background task) a plugin the user never OK'd isn't loaded."""
    from ..plugins import approve

    name = str(name or "").strip()
    later = plan["later"]
    if name not in later:
        hit = [n for n, p in later.items() if name and (name in p["servers"] or name.lower() == n.lower())]
        if len(hit) != 1:
            return None, (f"No plugin named {name!r} to load. You can load: " + (", ".join(later) or "none")
                          + ". (The basic plugins are loaded already.)")
        name = hit[0]
    entry = later[name]
    if name in loaded:
        return None, f"{name} is already loaded. Its tools: {', '.join(entry['tools'])}."
    if not entry["approved"]:
        ok = False
        if ask:
            ok = await ask(LOADER, {"name": name}, loader_reason(name, entry, lang))
        if not ok:
            return None, (f"The user hasn't said yes to the {name} plugin (it is asked once, the first time a plugin is "
                          f"used), so it wasn't loaded. Do the job without it; if it can't be done without it, tell "
                          f"the user that it needs the {name} plugin and that they can allow it by asking for it in a "
                          f"conversation.")
        try:
            approve(name)
        except Exception:  # noqa: BLE001 — couldn't write it down: asked again next time, still loads now
            pass
        entry["approved"] = True
    return name, ""


@dataclass
class Event:
    # text: 智能体说的一整段话（没有流式时）；
    # text_start / text_delta / text_end: 流式输出一段话的开始、片段、结束；
    # tool_call: 调用工具（data: input, id）；tool_result: 工具结果（data: id, name, is_error）；
    # steer: 用户在这一轮进行中插的话（agent.say()）已经交给模型了（text: 那句话）；
    # note: 开拍自己插的话（agent.say(note=True)，比如派出去的后台任务结束了）已经交给模型了（text: 那段话）；
    # done: 本轮完成（data.stopped 为 True：用户用 agent.interrupt() 停下的，对话还在）；error: 出错
    # （两者的 data.cost_usd 都是这一轮的花费，不是累计；核心 B 不知道模型价格时是 None）
    kind: str
    text: str = ""
    data: dict = field(default_factory=dict)


class Agent(Protocol):
    async def start(self) -> None: ...
    def run(self, request: str) -> AsyncIterator[Event]: ...
    async def stop(self) -> None: ...
    async def reset(self) -> None: ...  # 清空对话，开始新任务
    async def set_model(self, model: str) -> None: ...  # 同一服务商里换模型，对话接着
    async def status(self) -> dict: ...  # 给状态栏用：core / model / mode / context_pct
    # 这一轮进行中：插话，下一个工具调用结束时交给模型（之后没有工具调用了，就在这轮末尾接着说），给出 steer 事件。
    # run() 开始前说的也算（等它开始做时交给它）；这一轮出错或被停下时，还没交出去的丢掉。
    # note=True：不是用户说的，是开拍自己的消息（已经写好开头），原样交给模型，给出 note 事件
    def say(self, text: str, note: bool = False) -> None: ...
    async def interrupt(self) -> None: ...  # 停下这一轮（run() 以 done、data.stopped 结束），对话还在；没插上的话丢掉


def steer_note(text: str, lang: str = "en") -> str:
    """How a message the user sent mid-turn reaches the model (both cores)."""
    if lang == "zh":
        return f"（用户在你工作时发来这条消息，从现在起照它调整：）\n{text}"
    return f"(The user sent this while you were working; adjust to it from now on:)\n{text}"


def handover(notes: list[tuple[str, bool]], lang: str = "en") -> tuple[str, list[Event]]:
    """What was said mid-turn (agent.say: (text, note)), as one message for the model (both cores), and the
    events that say it was passed on: steer for the user's words, note for 开拍's own (handed over as they are)."""
    users = "\n\n".join(t for t, note in notes if not note)
    mine = "\n\n".join(t for t, note in notes if note)
    text = "\n\n".join(x for x in (steer_note(users, lang) if users else "", mine) if x)
    return text, [*([Event("steer", users)] if users else []), *([Event("note", mine)] if mine else [])]


def create_agent(workdir: str, ask: AskFn | None = None, lang: str = "en",
                 provider: str | None = None, model: str | None = None, budget_usd: float | None = None) -> Agent:
    """lang: "en" or "zh"，决定用哪一份系统提示词。
    provider / model：用哪个服务商、哪个模型（providers.py）；不给就用当前选中的。
    claude 类型走核心 A（Claude Agent SDK），openai 类型走核心 B（LiteLLM + 自己的循环）。
    同一服务商里换模型用 agent.set_model()，对话接着；换服务商要新建智能体（对话重新开始）。
    设了试用额度（LEV_TRIAL_USD，allowance.py）时，返回的智能体每一轮的花费记进额度；额度用完后，用共用 Key 的
    那一轮直接以 error 结束（data.subtype 是 allowance_used_up）。两套核心一样。
    budget_usd：这个会话最多花多少钱（工作流运行用）。核心 A 花到了就停，这一轮以 error 结束（data.subtype 是
    error_max_budget_usd）；核心 B 一样，按模型价格算（不知道价格时按一个保守的替代价估）。"""
    import sys

    from .providers import ProviderError, list_providers, resolve

    try:
        choice = resolve(provider, model)
    except ProviderError as e:
        if provider:  # asked for explicitly: let the caller say what's wrong
            raise
        # the saved choice broke (or, on hosted 开拍, Claude has no key yet): still start, with the first provider
        # that works, else Claude, whose first reply then says it needs signing in or a key
        choice = None
        for p in list_providers():
            if p["ready"]:
                try:
                    choice = resolve(p["id"], None)
                    break
                except ProviderError:
                    continue
        choice = choice or {"provider": "claude", "type": "claude", "model": ""}
        print(f"lev: {e} Using {choice['provider']} instead.", file=sys.stderr)
    if choice["type"] == "claude":
        from .claude_sdk import ClaudeSdkAgent

        agent = ClaudeSdkAgent(workdir, ask, lang, choice["model"], budget_usd)
    else:
        from .litellm_loop import LiteLLMAgent

        agent = LiteLLMAgent(workdir, ask, lang, choice, budget_usd)
    from . import allowance

    if allowance.limit():  # a hosted 开拍 with a trial allowance: runs on the server's shared key count against it
        return allowance.Metered(agent, choice["provider"], lang)
    return agent


def _side_model(vision: bool = False) -> dict | None:
    """Which model does the small side tasks: the user's selected one when it isn't Claude (core B), so
    开拍 works without a Claude login; None = Claude Haiku (core A). Describing media needs a model that
    can see images: a selected model without vision falls back to Haiku."""
    from .providers import ProviderError, resolve

    try:
        choice = resolve()
    except ProviderError:
        return None
    if choice["type"] == "claude" or (vision and not choice["vision"]):
        return None
    return choice


async def name_project(request: str, files: list[str], lang: str = "en") -> dict:
    """One cheap model call: a short project name + a category for the user's first request.
    Returns {"name", "category", "cost_usd"}; name is "" when the request says nothing about the video."""
    cfg = _side_model()
    if cfg:
        from .litellm_loop import name_project as impl_b

        return _charged(cfg["provider"], await impl_b(cfg, request, files, lang))
    from .claude_sdk import name_project as impl

    return _charged("claude", await impl(request, files, lang))


def _charged(provider: str, result: dict) -> dict:
    """A side call's cost counts against the trial allowance too (allowance.py), when it ran on a shared key."""
    from . import allowance

    allowance.charge(provider, (result or {}).get("cost_usd"))
    return result



async def describe_media(header: str, frames: list[tuple[float, str]], lang: str = "en") -> dict:
    """One cheap vision call: what a media file shows, from its sampled frames [(seconds, jpeg path)].
    header: a text line about the file (name, kind, duration, shot changes).
    Returns {"summary", "frames" (one line per frame), "tags", "notes", "cost_usd"}."""
    cfg = _side_model(vision=True)
    if cfg:
        from .litellm_loop import describe_media as impl_b

        return _charged(cfg["provider"], await impl_b(cfg, header, frames, lang))
    from .claude_sdk import describe_media as impl

    return _charged("claude", await impl(header, frames, lang))
