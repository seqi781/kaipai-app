"""Bible plugin (MCP server): the project's bible (lev/bible.py), what must stay the same in every shot: its people,
products, places, props, visual style and voices, each with reference pictures and the things that never change.

A built-in general plugin: every kind of video has something that has to look the same from shot to shot. Every agent
working in the project (in front, in the background, side by side) shares the one bible; the image and video plugins
read it by themselves (bible.for_prompt), so keeping a character or a product the same doesn't depend on each agent
remembering it. The project folder is the working directory.
"""

from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from lev import bible as B

mcp = MCPServer("bible", instructions=(
    "The bible keeps what must look the same in every shot of this project: its people, products, places, props and "
    "visual style (and which voices to use). Every agent working in the project shares it, and the image and video "
    "tools use it by themselves: when a prompt names an entry (by its name or an alias), that entry's look, the "
    "things that never change and its reference pictures are added to the generation; every style entry's look "
    "goes into every generation.\n"
    "When someone or something appears in more than one generated shot (a character, a product, a mascot, a room), "
    "before you generate the shots: 1) bible_set an entry for each, with the exact look and the few things that "
    "must never change, plus a style entry for the look of the whole video; 2) give each a reference picture: the "
    "user's own photo in media/ if there is one, otherwise generate one master image (the whole subject, plain "
    "background, in the video's style), look at it, and attach it (bible_set refs) only when it is right: a wrong "
    "master spreads to every shot; 3) name the entries in the shot prompts (\"Lin opens the can\").\n"
    "What the user says about a character or a product (\"she's thirty, not a teenager\", \"the logo is on the "
    "front\") goes into the bible right away, so every later shot and every other agent keeps it. Read it "
    "(bible_list) before planning shots in a project that has one: other agents may have added to it."))


def _call(fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except B.BibleError as e:
        raise ToolError(str(e)) from None


@mcp.tool(structured_output=False)
async def bible_list() -> str:
    """The project's bible: every entry with its look, what never changes, its reference pictures ("MISSING": the
    file is gone, attach another) and notes. Read it before planning shots, writing prompts for generated pictures
    and clips, or picking a voice."""
    work = Path.cwd()
    es = B.entries(work)
    if not es:
        return ("The bible is empty. When people or things appear in more than one generated shot, add them with "
                "bible_set before generating the shots.")
    out = "\n\n".join(B.describe(e) for e in es)
    if B.newer(work):
        out += "\n\n(Written by a newer 开拍: it is used as it is, but can't be changed here.)"
    return out


@mcp.tool(structured_output=False)
async def bible_set(name: str, kind: str | None = None, desc: str | None = None, keep: list[str] | None = None,
                    refs: list[str] | None = None, aliases: list[str] | None = None, notes: str | None = None,
                    rename: str | None = None) -> str:
    """Add an entry to the project's bible, or change one (found by name, alias or id). Only the fields you give
    change; a list you give replaces the old one.
    name: what the prompts call it, short and distinctive ("Lin", "小林", "Osmanthus can"). A common word ("girl",
    "can") would be found in every prompt that says it.
    kind: character, product, place, prop, style, voice or other (needed for a new entry).
    desc: the look, precise enough to draw it the same way again: age, build, face, hair, clothes; or shape,
    colours, materials and the words on the packaging; for a style: medium, palette, light, lens, texture; for a
    voice: which voice tool and voice, pace, tone.
    keep: the few things that must never change, each a short sentence ("an adult in his late twenties, not a
    child", "the label faces the camera, its words unchanged").
    refs: up to 4 reference pictures, the main one first (a clean, whole view of the subject): files in media/, or
    any picture on this computer (copied into media/bible/).
    aliases: other names prompts may use for it (another language, a nickname); 2 or more characters.
    notes: anything else for whoever works on it later (personality, how they move or talk, which voice); not
    added to prompts. rename: a new name."""
    e, new = _call(B.set_entry, Path.cwd(), name, kind=kind, desc=desc, keep=keep, refs=refs, aliases=aliases,
                   notes=notes, rename=rename)
    e = next((x for x in B.entries(Path.cwd()) if x["id"] == e["id"]), e)
    out = f"{'Added' if new else 'Changed'} {e['id']}:\n{B.describe(e)}"
    if not e.get("refs") and e.get("kind") not in ("voice", "style"):
        out += ("\nNo reference picture yet: attach the user's photo, or generate a master image, check it, and "
                "bible_set refs.")
    return out


@mcp.tool(structured_output=False)
async def bible_remove(name: str) -> str:
    """Take an entry out of the bible (by name, alias or id); its pictures stay in media/."""
    e = _call(B.remove, Path.cwd(), name)
    return f"Removed {e['id']} {e['name']} from the bible."


if __name__ == "__main__":
    mcp.run()
