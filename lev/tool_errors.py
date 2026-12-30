"""What a plugin's tool says when it fails, so the agent knows why and can put it right instead of guessing.

- PluginServer: the MCP server every built-in plugin uses. The library hides unexpected errors (the model only reads
  "Error executing tool ai_video", the reason goes to a log nobody sees); this one passes the reason on.
- Refusals: a generation service (AI image, AI video …) said no. Its answer mixes very different things (the content,
  a request that contradicts itself, a busy service, a tool that isn't there); each needs something else done. advice()
  tells them apart from the service's own words, and counts: after a few refusals in a row it says to stop and ask.
"""

from __future__ import annotations

import os
import re
from contextvars import ContextVar

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError, UnexpectedToolError

MOST = 800  # characters of an unexpected error
STOP_AFTER = 3  # refusals in a row

_call: ContextVar[object | None] = ContextVar("lev_tool_call", default=None)  # the tool call being answered


def reason(e: BaseException) -> str:
    """An error in words: never empty, no keys in it, the end of a very long one (that's where programs say why)."""
    said = str(e).strip()
    text = said if said and isinstance(e, ToolError) else f"{type(e).__name__}: {said}" if said else type(e).__name__
    for k, v in os.environ.items():
        if v and len(v) >= 8 and re.search(r"KEY|TOKEN|SECRET|PASSWORD", k):
            text = text.replace(v, "***")
    return text if len(text) <= MOST or isinstance(e, ToolError) else f"{text[:200]} … {text[-(MOST - 200):]}"


class PluginServer(MCPServer):
    async def call_tool(self, name, arguments, context=None):
        token = _call.set(object())
        try:
            return await super().call_tool(name, arguments, context)
        except UnexpectedToolError as e:
            raise UnexpectedToolError(f"{e}: {reason(e.__cause__ or e)}") from e.__cause__
        finally:
            _call.reset(token)


# what a refusal is about, from the service's own words; the first that fits (none: the content)
_KINDS = [
    ("content", r"违反|违规|敏感|不适宜|内容政策|内容审核|安全审核|色情|裸露|性暗示|content polic|polic(y|ies)|guideline|"
                r"safety (system|check|filter)|inappropriate|sexual|nudity|violen(t|ce)"),
    ("busy", r"限流|繁忙|排队已满|rate.?limit|too many requests|overloaded|temporarily"),
    ("missing", r"usage limit|limit reached|quota|数量上限|周上限|日上限|额度|(image_gen|image generation|tool)\b.{0,40}(not available|unavailable|"
                r"isn't available|not enabled)|\blog ?in\b"),
    ("conflict", r"冲突|矛盾|对不上|两个说法|contradict|conflict"),
]


def kind(reply: str) -> str:
    return next((k for k, rx in _KINDS if re.search(rx, reply or "", re.IGNORECASE)), "content")


class Refusals:
    """Refusals in a row, by what is being made (its shot or file name), in this process."""

    def __init__(self):
        self._n: dict[str, tuple[int, object | None]] = {}

    def made(self, what: str | None) -> None:
        self._n.pop(what or "", None)

    def advice(self, reply: str, what: str | None = None, pictures: int = 0) -> str:
        """What to do about this refusal. reply: the service's words; what: the shot or file name it was for;
        pictures: how many images went with the prompt."""
        k = kind(reply)
        if k == "busy":
            return ("What to do: the service is busy, nothing is wrong with the request. Send the same one again in a "
                    "minute or two.")
        if k == "missing":
            return ("What to do: the service can't make it now (a limit reached, or not set up); changing the prompt won't "
                    "help. Use another tool for the job if you have one, otherwise tell the user.")
        n, last = self._n.get(what or "", (0, None))
        now = _call.get()
        if now is None or now is not last:  # several refused in one call count once
            n += 1
        self._n[what or ""] = (n, now)
        if n >= STOP_AFTER:
            return (f"What to do: this was refusal {n} in a row, so stop sending new versions of it. Tell the user what was "
                    "refused, the most likely reason and what could be changed, and let them choose (in a background "
                    "task: go on without it and say so in your notes).")
        if k == "conflict":
            return ("What to do: the request contradicts itself (the reply says where; also compare the prompt with "
                    "the other settings and with what the reference images show). Keep the half the user asked for, take "
                    "the other out everywhere, and send it again.")
        pics = (f"Look at the {pictures} image(s) you sent too: they count as much as the words. " if pictures else "")
        return ("What to do: it was most likely refused for its content. Sent again as it is, or shortened or reworded "
                "with the same content, it will be refused again. First work out what it objected to: the reply "
                "rarely says so, but what it offers to change (clothes, setting, subject) is usually it. "
                f"{pics}Then really change that, in the prompt and in the images (make a new one if needed), keep "
                "the rest, and tell the user in a line what was refused and what you changed. Never disguise the same "
                "content to get it past the check; if the refused part is the point of the request, ask the user "
                f"instead.{' This was refusal 2 in a row: change more than last time.' if n == 2 else ''}")
