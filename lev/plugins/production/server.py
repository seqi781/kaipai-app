"""Production records plugin (MCP server): what the agents working on one project share, so the work is organised in
the project and not in any one agent's head.
- The bible (lev/bible.py): what must stay the same in every shot (people, products, places, props, look, voices),
  with reference pictures and the things that never change. The image and video plugins follow it by themselves.
- The shot list (lev/shots.py): every shot of the video, what it shows, who is in it, who is making it, its takes,
  the one chosen and why a shot was redone. The image, video and voice plugins record takes on it by themselves when
  they are told the shot.

A built-in general plugin: every kind of video has shots and things that must look the same. One server for all the
records (each plugin is a process per agent, about 30 MB). The project folder is the working directory.
"""

from pathlib import Path
from typing import Any

from lev.tool_errors import PluginServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from lev import bible as B
from lev import shots as S

READ = ToolAnnotations(readOnlyHint=True)  # changes nothing: both cores run such calls side by side
mcp = PluginServer("production", instructions=(
    "Production records: what every agent working in this project shares. Read them before you plan or generate "
    "shots in a project that has them: other agents may have written to them.\n"
    "The bible keeps what must look the same in every shot: people, products, places, props and visual style (and "
    "which voices to use). The image and video tools use it by themselves: when a prompt names an entry (by its "
    "name or an alias), or the shot it is for has the entry in its cast, that entry's look, the things that never "
    "change and its reference pictures are added; every style entry's look goes into every generation. When "
    "someone or something appears in more than one generated shot, before generating the shots: 1) bible_set an "
    "entry for each, with the exact look and the few things that must never change, plus a style entry for the "
    "look of the whole video; 2) give each a reference picture: the user's own photo in media/ if there is one, "
    "otherwise generate one master image (the whole subject, plain background, in the video's style), look at it, "
    "and attach it (bible_set refs) only when it is right: a wrong master spreads to every shot; 3) name the entries "
    "in the shot prompts (\"Lin opens the can\"). What the user says about a character or a product (\"she's "
    "thirty, not a teenager\") goes into the bible right away.\n"
    "The shot list is the plan of the video's shots and where each stands. When a video needs more than a few "
    "generated shots, write it first (shots_plan: what each shows, length, camera, its line, its cast), then pass "
    "shot=\"s3\" to the image, video and voice tools: the file is recorded as a take of that shot by itself and the "
    "shot's cast comes from the bible. Pick the take you use (shot_update chosen); when a take is wrong, set the "
    "shot to redo with the reason, so whoever makes it next knows. Helpers you give shots to mark them doing and "
    "record their takes on them; leave a shot another agent is doing. The user follows the progress on it."))


def _call(fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except (B.BibleError, S.ShotsError) as e:
        raise ToolError(str(e)) from None


# ---------- the bible ----------

@mcp.tool(structured_output=False, annotations=READ)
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


# ---------- the shot list ----------

@mcp.tool(structured_output=False, annotations=READ)
async def shots_list(all: bool = False) -> str:
    """The shot list: every shot in the order of the video with its status (todo, doing: who is making it, done,
    redo: needs another take, dropped), length, cast, what it shows, camera, its line, its takes (✓ chosen, ✂ used
    in the newest cut) and the last note. all: every take of every shot (default: the last 6 of each), and the
    dropped shots."""
    b = S.board(Path.cwd())
    if not b["shots"]:
        return ("No shot list yet. For a video with more than a few generated shots, write one with shots_plan "
                "before generating them.")
    live = [s for s in b["shots"] if s.get("status") != "dropped"]
    pos = {s["id"]: i for i, s in enumerate(live, 1)}  # place in the video (dropped shots have none)
    shown = b["shots"] if all else live
    out = "\n\n".join(S.describe(s, 1000 if all else 6, pos.get(s["id"])) for s in shown) + "\n\n" + S.summary(b)
    if b.get("newer"):
        out += "\n(Written by a newer 开拍: it can be read here, not changed; takes aren't recorded.)"
    return out


@mcp.tool(structured_output=False)
async def shots_plan(shots: list[dict[str, Any]], replace: bool = False) -> str:
    """Write the shot list, or change it. shots: a list of {"what": what the shot shows, in a sentence or two,
    "dur": seconds, "camera": shot size and movement, "line": its narration, dialogue or caption, "cast": [bible
    entries in it]}. A shot without "id" is new (added at the end, or after the shot named in "after": "s3");
    with "id": "s3" only the fields you give change on that shot. replace: true when the list is the whole new plan,
    in this order: shots left out are dropped (kept, with their takes). Returns the shots as written; a cast name
    that isn't in the bible yet is pointed out."""
    r = _call(S.plan, Path.cwd(), shots, replace)
    out = "\n".join(S.describe({**s, "in_cut": []}, 0).split("\n")[0] + (f" · {s['what'][:80]}" if s.get("what") else "")
                    for s in r["shots"])
    out = f"Wrote {len(r['shots'])} shot(s):\n{out}"
    for w in r["warnings"]:
        out += f"\n{w}"
    return out + "\nPass shot=\"<id>\" to the image, video and voice tools so their files are recorded on it."


@mcp.tool(structured_output=False)
async def shot_update(shot: str, status: str | None = None, chosen: str | None = None, note: str | None = None,
                      takes: list[str] | None = None, force: bool = False) -> str:
    """Progress on one shot (by id, e.g. "s3").
    status: "doing" (you are making it: other agents leave it; it fails when another agent is making it, unless
    force=true because that agent has ended), "done", "redo" (needs another take: say why in note), "todo",
    "dropped" (not in the video any more).
    chosen: the take you use, by number ("2") or file; the shot becomes done.
    note: kept in the shot's log (what you tried, what the user said).
    takes: files made another way (the user's footage, a render, a frame you cut out) to record as takes; files the
    image, video and voice tools make for a shot are recorded by themselves."""
    s = _call(S.update, Path.cwd(), shot, status, chosen, note, takes, force)
    b = S.board(Path.cwd())
    s = next((x for x in b["shots"] if x["id"] == s["id"]), {**s, "in_cut": []})
    return S.describe(s) + "\n\n" + S.summary(b)


if __name__ == "__main__":
    mcp.run()
