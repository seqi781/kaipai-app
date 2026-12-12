"""Video craft knowledge plugin (MCP server): the agent looks up how to make the video good (lev/knowledge.py) before
it plans, writes prompts for AI images and videos, picks shots, cuts, adds captions, music or motion graphics, and
keeps the breakdowns of viral videos it makes as notes. What the user wants remembered is not a note: that is
long-term memory (lev/memory.py), saved only when the user asks.

A built-in general plugin: every kind of video uses shots, cuts and sound. Domain plugins can bring notes of their
own (metadata.lev.knowledge in their manifest); they all land in one knowledge base.
"""

from lev.tool_errors import PluginServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from lev import knowledge as K

READ = ToolAnnotations(readOnlyHint=True)  # changes nothing: both cores run such calls side by side
mcp = PluginServer("knowledge", instructions=(
    "The knowledge plugin holds video craft: hooks, scripts, shots, camera moves, prompts for AI images and video, "
    "editing rhythm, sound, captions, motion graphics, color, platforms, viral formats. Before you plan a video, "
    "write prompts for generated shots, or decide how to cut, caption or score it, look up the techniques that fit "
    "(kb_search, then kb_read the best notes) and use them, unless the user asked for something else. Don't quote "
    "them at the user; just make the video better. After a breakdown of a viral video, save it with kb_save. Don't "
    "save anything else here on your own: what the user asks you to remember goes to memory_save."))


def _lang(lang: str) -> str:
    return "zh" if str(lang or "").lower().startswith("zh") else "en"


@mcp.tool(structured_output=False, annotations=READ)
async def kb_search(query: str, lang: str = "en", topic: str = "", where: str = "all", limit: int = 8) -> str:
    """Search the video craft knowledge base: our notes (techniques written for making videos with 开拍) and the
    open-source prompt libraries and skills downloaded beside them. query: a few words in any language, e.g.
    "hook first 3 seconds", "推镜头 情绪", "product ad shot list", "seedance prompt camera". lang: "zh" or "en",
    the language you talk to the user in (notes come in that language). topic: only one of story, camera, prompt,
    edit, sound, text, motion, color, platform, format, workflow, viral. where: "notes", "sources" or "all".
    Returns the best matches with a snippet; kb_read the ones you need (notes first: they are the distilled
    version, sources are raw material and examples)."""
    try:
        rows = K.search(query, _lang(lang), where if where in ("notes", "sources") else "all", topic.strip(),
                        min(max(1, int(limit)), 20))
    except K.KnowledgeError as e:
        raise ToolError(str(e)) from None
    if not rows:
        return "Nothing found. Try other words (or fewer), another language, or kb_map to browse the notes."
    out = []
    for r in rows:
        kind = "note" if r["kind"] == "note" else "source"
        out.append(f"[{kind}] {r['ref']} — {r['title']}" + (f" ({r['topic']})" if r["topic"] and kind == "note" else "")
                   + f"\n    {r['snippet']}")
    return "\n".join(out)


@mcp.tool(structured_output=False, annotations=READ)
async def kb_read(ref: str, lang: str = "en") -> str:
    """Read a note by its id (e.g. "hook-first-3-seconds"), or a downloaded source file by the path kb_search
    gave (owner/repo/path/file.md). lang: "zh" or "en". A note lists the notes it links to: read those too when
    they matter for what you're doing."""
    try:
        d = K.read(ref, _lang(lang))
    except K.KnowledgeError as e:
        raise ToolError(str(e)) from None
    if d["kind"] == "source":
        return f"# {d['title']}\n(source: {d['repo']}, license {d.get('license') or 'unknown'}; learn from it, " \
               f"don't copy it into anything published)\n\n{d['text']}"
    lines = [f"# {d['title']}  [{d['id']} · {d['topic_name']}]", "", d["text"]]
    if d["links"]:
        lines += ["", "Linked notes: " + ", ".join(f"{x['id']} ({x['title']})" for x in d["links"])]
    if d["sources"]:
        lines += ["Sources: " + ", ".join(d["sources"])]
    return "\n".join(lines)


@mcp.tool(structured_output=False, annotations=READ)
async def kb_map(topic: str = "", lang: str = "en") -> str:
    """All the notes by topic (id and title), to browse when you don't know what to search for. topic: only that
    one (story, camera, prompt, edit, sound, text, motion, color, platform, format, workflow, viral)."""
    return K.note_map(_lang(lang), topic.strip())


@mcp.tool(structured_output=False)
async def kb_save(title: str, text: str, topic: str = "viral", title_en: str = "", text_en: str = "",
                  tags: list[str] | None = None, sources: list[str] | None = None, id: str = "") -> str:
    """Save a note into the knowledge base (the user's own notes in ~/lev/knowledge/notes): a breakdown of a viral
    video (what happens second by second, why it works, how to remake it), or a note the user asked you to write
    here. Not for the user's preferences or things to remember (that is memory_save), and not for lessons you
    picked up yourself. Write it as a technique someone can apply, in Markdown; link other notes as [[id]].
    title / text in the user's language; title_en / text_en an English version if you can (else left empty).
    topic: story, camera, prompt, edit, sound, text, motion, color, platform, format, workflow or viral.
    sources: where it comes from (a URL, a project, owner/repo). id: to replace a note of your own (same id)."""
    try:
        n = K.save(title, text, topic, title_en, text_en, tags, sources, id)
    except K.KnowledgeError as e:
        raise ToolError(str(e)) from None
    return f"Saved note {n['id']} ({n['path']}). It shows on the knowledge map and kb_search finds it."


if __name__ == "__main__":
    mcp.run()
