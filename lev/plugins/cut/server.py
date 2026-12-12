"""Cut plugin (MCP server): edit with a cut list (lev.cut@1 … @5), one saved version at a time.

cut_propose takes a whole cut; cut_edit changes a few things in one by id (the rest stays as it was). Every one
becomes a new version (.lev/timelines/v1.json, v2.json …) with a quick 540p preview; the
web page shows each one in the conversation as it lands. All the logic lives in lev/cut.py (shared with the web
server); this file only exposes it. The project folder is the working directory (开拍 starts the agent there).
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Any

from lev.tool_errors import PluginServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from lev import cut as cutlib
from lev import ideas, works

READ = ToolAnnotations(readOnlyHint=True)  # changes nothing: both cores run such calls side by side
mcp = PluginServer("cut")


def _out(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1)


async def _call(fn, *args):
    """Run in a thread (renders take a while); turn every failure into a message the agent can act on."""
    try:
        return await asyncio.to_thread(fn, *args)
    except cutlib.CutError as e:
        raise ToolError(str(e)) from None
    except Exception as e:  # noqa: BLE001
        raise ToolError(f"{type(e).__name__}: {e}") from None


@mcp.tool(structured_output=False, annotations=READ)
async def cut_read(version: str | None = None) -> str:
    """Read a version of the cut (default: the latest) with a summary of every source file it uses and the
    list of all versions. Read it before revising, then change what was asked with cut_edit (by id: the rest
    stays exactly as it is)."""
    return _out(await _call(cutlib.read, Path.cwd(), version))


@mcp.tool(structured_output=False)
async def cut_propose(cut: dict[str, Any] | str) -> str:
    """Save a new version of the cut and render a quick 540p preview the user plays right in the conversation.
    Pass the whole cut: for a first version, or when most of it changes. To change a few things (segments, the
    music, captions, an overlay), use cut_edit instead: faster, and nothing else moves. It is checked first: on errors nothing is saved and you get
    them back to fix; small problems (values out of range, a segment running past the end of its file) are
    fixed and listed in "warnings" (tell the user). Returns the new version id (v1, v2 …), the start of each
    segment, the preview path, "changes" (what differs from the version before) and warnings.

    Cut:
    {"title": short title of the video in the user's language (names the exported file),
     "note": one sentence in the user's language: what this version changes,
     "aspect": "9:16" | "16:9" | "1:1",
     "segs": [{"id": "c1" (keep the id of a segment you keep or adjust; new segments get new ids),
               "src": "media/<video or image>",
               "in": seconds into the source where the segment starts (videos),
               "dur": seconds it lasts in the video (it uses dur x speed seconds of the source),
               "speed": 0.25-4 (1 = normal; never speed up people talking),
               "fit": "cover" (fill the frame, edges cropped) | "blur" (whole picture over a blurred copy) |
                      "contain" (black bars),
               "move": "none" | "in" | "out" | "left" | "right" | "up" | "down" (slow push / pull / pan),
               "text": overlay text or "", "text_style": "title" (big, centred) | "caption" (bottom line) |
                       "label" (small tag, top left),
               "trans": to the next segment: "cut" | "fade" | "black" | "white"; on the last segment: how the
                        video ends (fade / black: fade to black, white: fade to white),
               "trans_dur": seconds (default 0.5; it overlaps the next segment, the total length stays the same),
               "why": one short sentence in the user's language: why this cut (shown on the timeline)}],
     "music": {"src": "media/<audio file>", "start": seconds into the song, "volume": 0-2} or null,
     "keep_audio": volume of the clips' own sound, 0-1}
    Images ignore "in" and "speed"; "dur" sets how long they show. The video is as long as all "dur" added up.

    Optional extras (leave out what you don't need):
     on a segment: "look" (overrides the cut's look for that segment) and "focus": what "cover" keeps when it
       crops, {"x": 0-1, "y": 0-1} (0 = left / top edge, 1 = right / bottom; default the centre), or keyframes
       [{"t": seconds into the segment, "x", "y"}, …] the crop follows (e.g. keep a face centred in a vertical
       video: find it in the frame images).
     "look": colour of the whole video: "none" | "warm" | "cool" | "vivid" | "film" | "bw" | "vintage" |
       "media/<file>.cube" (a LUT).
     "overlays": on top of the picture, later ones on top: logos, watermarks, picture-in-picture, a title across
       several segments, text anywhere. [{"id": "o1", "kind": "image" | "video" | "text",
       "src": "media/<image or video>" or "text": "…", "start": seconds on the video's timeline,
       "dur": seconds (default: to the end), "pos": "top-left" | "top" | "top-right" | "left" | "center" | "right" |
       "bottom-left" | "bottom" | "bottom-right" (or "x", "y": 0-1, where its centre goes),
       "w": width as a share of the frame (images, videos; default 0.3), "style": "title" | "caption" | "label" |
       "plain" and "color": "#RRGGBB" (text), "opacity": 0-1, "fade": seconds in and out (default 0.3),
       "in": seconds into a video, "volume": 0-2 (a video's own sound; default 0, silent), "why": one sentence}]
     "sounds": voice-over, sound effects, a second song: [{"id": "a1", "src": "media/<file with sound>",
       "start": seconds on the video's timeline, "in": seconds into the file, "dur": seconds (default: the rest of
       the file), "volume": 0-2, "why": one sentence}]
     "music": {…, "duck": true}: the music dips while sounds (voice-over, effects) play, and under the clips' own
       sound when keep_audio is 0.5 or more (people talking); a lower keep_audio counts as background.
     "captions": "auto": subtitles from what is said in the sounds (voice-over) and in the clips when keep_audio is
       0.5 or more (transcribe them first); they follow the words and stay in sync when you re-cut. Or write them yourself: [{"start", "end": seconds on the video's timeline,
       "text": one short line, "words": [[start, end, "word"], …] (optional)}] with "caption_style": "plain" |
       "box" | "karaoke" (the whole line shows, each word lights up as it's said) | "typewriter" (words appear one
       by one, in place); without "words" the time is spread evenly over the line. Don't also put caption text on
       the segments. "caption_size": "s" | "m" (default) | "l" (big: vertical short videos) | "xl" (huge, a few
       words a line); "caption_pos": "bottom" (default) | "lower" (higher up, clear of the title and buttons
       short-video apps lay over the bottom) | "middle".
     Motion graphics from a motion plugin (e.g. remotion; its tools list the templates and their props):
       a segment {"id", "motion": {"plugin": "remotion", "template": "title", "props": {…}}, "dur", "trans", …}
       without "src" (it fills the frame), or an overlay {"kind": "motion", "motion": {…}, "start", "dur"}
       (transparent, over the whole frame). They are rendered with the preview (the first time takes a while;
       unchanged ones are reused) into media/motion/ and "src" is filled in; keep "motion" when you revise.
    Times on the video's timeline count from 0 at its first frame; the result lists where each segment starts.
    When you do rewrite a version whole, start from cut_read and keep its "id" in the cut you pass: the new version
    records it as parent; keep the ids of segments you keep."""
    return _out(await _call(cutlib.propose, Path.cwd(), cut))


@mcp.tool(structured_output=False)
async def cut_edit(changes: list[dict[str, Any]] | str, note: str, version: str | None = None) -> str:
    """Change a few things in a version of the cut (default: your latest) and save the result as a new version
    with its preview, like cut_propose; everything you don't mention stays exactly as it is. Use it for revisions;
    write the whole cut with cut_propose only for a first version or when most of it changes.
    note: one sentence in the user's language: what this version changes.
    changes, applied in order (ids as cut_read shows them: segments c1 …, overlays o1 …, sounds a1 …):
     {"op": "set", "id": "c3", "dur": 2.5, "text": "…"}: change fields of a segment, overlay or sound (the fields
       of cut_propose). null removes an optional field ("look": null); a field holding an object ("focus",
       "motion" and its "props") is merged: give only what changes.
     {"op": "set", "id": "cut", …}: the whole video: "title", "aspect", "look", "music" (merged: {"volume": 0.5}
       changes only the volume; a new "src" swaps the song; null removes it), "keep_audio", "captions" ("auto",
       or the whole list of lines; null removes them), "caption_style", "caption_size", "caption_pos".
     {"op": "add", "seg": {…}, "after": "c5"} ("before": "c2"; neither: at the end): a new segment; or
       "overlay": {…} / "sound": {…}. Leave "id" out: it gets a new one (see "starts" and "changes").
     {"op": "delete", "id": "c7"} · {"op": "move", "id": "c2", "after": "c9"} (or "before").
    On errors nothing is saved and you get them back to fix. Returns what cut_propose returns; "changes" lists
    what differs from the version you started from: check it holds only what you meant."""
    return _out(await _call(cutlib.edit, Path.cwd(), changes, note, version))


@mcp.tool(structured_output=False)
async def cut_export(version: str | None = None) -> str:
    """Render a version of the cut (default: the latest) at full quality (1080p, from the original files)
    into output/<title>.mp4; later exports of the same title get v2, v3. Use it when the user is happy with
    the preview or asks for the final video. When other agents are exporting too, it waits its turn (this computer exports as many at once as it can take).
    The video is listed as one of this project's finished videos ("work"); see works_update."""
    out = _out(await _call(cutlib.export, Path.cwd(), version))
    if not os.environ.get("LEV_TASK_ID"):  # the agent you talk to writes it; background tasks don't
        out += ("\nWhen this is the final video, write its publishing copy in the user's language (a title, a "
                "short description, a few tags) into output/ as a .md file with the same name as the video.")
    out += ("\nIt is now listed as a finished video of this project. When the project makes several (episodes of a "
            "series, versions for different platforms or sizes), give each a group with works_update; if this "
            "export was only a test, works_update final=false.")
    return out


@mcp.tool(structured_output=False, annotations=READ)
async def works_list(all: bool = False) -> str:
    """This project's finished videos, newest first: what the user takes away (cut versions are the drafts).
    Each: id, file, title, aspect, duration, group, idea (the kind of video it is), copy (its publishing-copy .md),
    version (the cut version it came from). Videos put in output/ some other way are listed too.
    all: also the ones marked as not finished videos. "ideas" lists the kinds of video 开拍 knows (for idea=…)."""
    def run():
        return {"works": works.list_works(Path.cwd(), all),
                "ideas": [{"id": i["id"], "name": ideas.text(i, "en", "name")} for i in ideas.list_ideas()]}
    return _out(await _call(run))


@mcp.tool(structured_output=False)
async def works_update(video: str, title: str | None = None, group: str | None = None, cover: float | None = None,
                       idea: str | None = None, final: bool | None = None, sample: bool = False) -> str:
    """Change how a finished video is shown (video: its id like w3, or its file name). Only what you pass changes.
    title: the name people see (the file keeps its name). group: which set it belongs to when the project makes
    several, e.g. "Episode 3", "Douyin version", "16:9 version" ("" clears it). cover: the second whose frame is its
    cover (-1: default). idea: the kind of video (an id from works_list's ideas; "" clears it). final: false when it isn't
    a finished video (a test export), true to bring it back. sample: true only when the user asks to show this video
    as the example of its idea (the idea's sample on the home page)."""
    def run():
        w = works.update(Path.cwd(), video, title, group, cover, idea, final)
        if sample:
            if not w.get("idea"):
                raise works.WorksError("This video has no idea yet: pass idea=… too.")
            ideas.set_sample(w["idea"], Path.cwd().name, w["file"])
            w["sample_of"] = w["idea"]
        return w
    try:
        return _out(await asyncio.to_thread(run))
    except (works.WorksError, ideas.IdeaError, ValueError) as e:
        raise ToolError(str(e)) from None


if __name__ == "__main__":
    mcp.run()
