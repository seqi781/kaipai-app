"""Memory plugin (MCP server): what the user asked 开拍 to remember (lev/memory.py), for every project and every
conversation. The memories themselves reach the agent in the system prompt; these tools save, change and forget them.

A built-in general plugin: every kind of video has a user with preferences. Saved only when the user asks.
"""

from lev.tool_errors import PluginServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from lev import memory as M

READ = ToolAnnotations(readOnlyHint=True)  # changes nothing: both cores run such calls side by side
mcp = PluginServer("memory", instructions=(
    "Long-term memory: what the user asked you to remember, kept for every project and every conversation (the "
    "memories are in your system prompt). Save one (memory_save) only when the user asks you to remember something "
    "(\"remember …\", \"from now on always …\", \"don't ever … again\", 「记住……」「以后都……」). Never save on your "
    "own: not what you learned in a project, not a preference you guessed, not what the user said about this one "
    "video. When the user says a memory is wrong or no longer holds, change it (memory_save with the same name) or "
    "forget it (memory_remove). After saving, changing or forgetting, tell the user in one line what you now "
    "remember. Never put passwords or keys in a memory."))


def _show(e: dict) -> str:
    return f"[{e['name']}] {e['text']}"


@mcp.tool(structured_output=False, annotations=READ)
async def memory_list() -> str:
    """Everything the user asked you to remember, in full (the system prompt may show long ones cut short)."""
    es = M.entries()
    return "\n\n".join(_show(e) for e in es) if es else "Nothing remembered yet."


@mcp.tool(structured_output=False)
async def memory_save(text: str, name: str = "") -> str:
    """Remember something for every future project and conversation. Only when the user asked you to remember it.
    text: what to remember, in the user's language, written so it makes sense on its own months later (say what,
    and when it applies: "Subtitles: always yellow, bottom third, for Douyin videos"), a sentence or a few lines.
    name: a short title for it in the user's language (a few words, e.g. "字幕样式", "Intro logo"); it is the file's
    name. To change a memory, save with the same name: the new text replaces the old (write the whole memory
    again, not only the change)."""
    try:
        e, new = M.save(text, name)
    except M.MemoryError_ as err:
        raise ToolError(str(err)) from None
    return f"{'Remembered' if new else 'Changed'}: {_show(e)}\n(file: {e['path']}; the user can edit it)"


@mcp.tool(structured_output=False)
async def memory_remove(name: str) -> str:
    """Forget a memory (by its name, as shown in [brackets]), when the user says it is wrong or no longer wanted."""
    try:
        e = M.remove(name)
    except M.MemoryError_ as err:
        raise ToolError(str(err)) from None
    return f"Forgotten: {_show(e)}"


if __name__ == "__main__":
    mcp.run()
