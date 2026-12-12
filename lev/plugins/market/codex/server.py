"""Codex plugin (MCP server, market plugin "codex"; run as a script with 开拍's Python): AI images made by the Codex
CLI on this computer. Codex's built-in image generation runs on the ChatGPT plan Codex is logged in with, so there is
no key here and nothing is billed to 开拍.

Each image is one `codex exec` run in an empty temporary folder: read-only sandbox, never asks for approval, not kept
in Codex's session list. Codex saves the picture under $CODEX_HOME/generated_images/<thread>/; it is moved into the
project's media/ and cut to the asked shape. The project folder is the working directory.
"""

import asyncio
import glob
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from lev import bible as project_bible
from lev import jobs as project_jobs
from lev import shots as project_shots
from lev.system import which
from lev.tool_errors import PluginServer, Refusals, reason

mcp = PluginServer("codex")
_refusals = Refusals()

CODEX_HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
AT_ONCE = 3  # Codex runs at the same time (about 200 MB each)
MOST = 8  # prompts per call
TIMEOUT = 8 * 60  # seconds for one image
# shape: (what to ask Codex for: it draws 1024x1536, 1536x1024 or 1024x1024, the crop afterwards (width / height))
SHAPES = {  # what to ask Codex for (it makes 2:3, 1:1 or 3:2) and the ratio to crop to afterwards
    "9:16": ("tall portrait (2:3). It will be cropped to 9:16: about 8% is cut off the left and the right, so keep "
             "every face, subject and all lettering inside the central 9:16 area, and keep text at least 12% of the "
             "width away from the left and right edges", 9 / 16),
    "2:3": ("tall portrait (2:3)", None),
    "3:4": ("tall portrait (2:3). It will be cropped to 3:4: about 6% is cut off the top and the bottom, so keep "
            "every face, subject and all lettering away from the top and bottom edges", 3 / 4),
    "1:1": ("square (1:1)", None),
    "4:3": ("wide landscape (3:2). It will be cropped to 4:3: about 6% is cut off the left and the right, so keep "
            "every face, subject and all lettering away from the left and right edges", 4 / 3),
    "3:2": ("wide landscape (3:2)", None),
    "16:9": ("wide landscape (3:2). It will be cropped to 16:9: about 8% is cut off the top and the bottom, so keep "
             "every face, subject and all lettering inside the central 16:9 area, and keep text at least 12% of the "
             "height away from the top and bottom edges", 16 / 9),
}
ASK = """Generate exactly one image with your built-in image_gen tool, then stop.
Do not run shell commands, do not read or write files, do not ask questions. When the image is done, reply with the single word DONE.
Shape: {shape}.{refs}{alpha}
Image description:
{prompt}"""

_slots: asyncio.Semaphore | None = None
_taken: set[Path] = set()  # names given to images still being made


def _out(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1)


def _dest(name: str | None, ext: str) -> Path:
    """media/<name>.<ext>, never overwriting: codex-image.jpg, codex-image-2.jpg … The name is kept for this image
    (the images finish in any order) until _taken.discard."""
    stem = re.sub(r"[^\w\-]+", "-", (name or "").strip(), flags=re.UNICODE).strip("-")[:60] or "codex-image"
    media = Path.cwd() / "media"
    media.mkdir(exist_ok=True)
    p, i = media / f"{stem}.{ext}", 2
    while p.exists() or p in _taken:
        p, i = media / f"{stem}-{i}.{ext}", i + 1
    _taken.add(p)
    return p


def _ref(ref: str) -> str:
    p = Path(ref)
    if not p.is_absolute():
        p = Path.cwd() / p
    if not p.is_file():
        raise ToolError(f"Reference image not found: {ref}")
    if p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
        raise ToolError(f"Not an image: {ref} (take a still frame from a video first)")
    return str(p)


def _crop(src: Path, dest: Path, ratio: float | None) -> None:
    """Cut the middle to width/height = ratio (none: keep the shape) and write PNG or JPEG by dest's extension."""
    vf = f"crop='min(iw,ih*{ratio:.6f})':'min(ih,iw/{ratio:.6f})'" if ratio else "null"
    q = ["-q:v", "2"] if dest.suffix == ".jpg" else []
    r = subprocess.run([which("ffmpeg") or "ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", vf, "-frames:v", "1",
                        *q, str(dest)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not dest.is_file():
        raise ToolError(f"Could not save the image: {r.stderr.strip()[-300:]}")


def _kill(proc) -> None:
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass


def _why(events: list[dict], stderr: str, what: str, pictures: int) -> str:
    """Codex made no picture: its error, else what it said instead (often a refusal), and what to do about it.
    what: the shot or file name it was for; pictures: how many reference images went with it."""
    said = ""
    for e in events:
        if e.get("type") in ("error", "turn.failed"):
            err = e.get("error") or e
            said = str(err.get("message") or err)
            hint = f"\n{_refusals.advice(said, what, pictures)}" if re.search(r"policy|safety|limit|quota", said, re.I) else ""
            return said[:400] + hint
        item = e.get("item") or {}
        if item.get("type") == "agent_message" and item.get("text", "").strip() != "DONE":
            said = item.get("text", "")
    if said:
        return f"Codex answered instead of drawing: {said[:600]}\n{_refusals.advice(said, what, pictures)}"
    tail = stderr.strip().splitlines()[-3:]
    hint = " Codex may not be logged in: run `codex login` on this computer." if "login" in stderr.lower() else ""
    return ("; ".join(tail)[:400] or "no reason given") + hint


async def _one(codex: str, prompt: str, shape: str, refs: list[str], transparent: bool, dest: Path, what: str) -> dict:
    global _slots
    if _slots is None:
        _slots = asyncio.Semaphore(AT_ONCE)
    async with _slots:
        start = time.monotonic()
        text = ASK.format(
            shape=SHAPES[shape][0], prompt=prompt.strip(),
            refs=("\nThe attached image(s) are references: keep what the description says to keep from them "
                  "(a person, product or style); do not copy them." if refs else ""),
            alpha="\nTransparent background (a cut-out), keep the alpha channel." if transparent else "")
        work = tempfile.mkdtemp(prefix="lev-codex-")
        cmd = [codex, "exec", "--skip-git-repo-check", "-s", "read-only", "-c", 'approval_policy="never"',
               "-c", 'model_reasoning_effort="low"', "--ephemeral", "--json", "-C", work]
        for r in refs:
            cmd += ["--image", r]
        proc = await asyncio.create_subprocess_exec(*cmd, cwd=work, stdin=asyncio.subprocess.PIPE,
                                                    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                                                    start_new_session=True)
        try:
            out, err = await asyncio.wait_for(proc.communicate(text.encode("utf-8")), TIMEOUT)
        except asyncio.TimeoutError:
            _kill(proc)
            raise ToolError(f"Codex took more than {TIMEOUT // 60} minutes for one image; stopped it.")
        except asyncio.CancelledError:
            _kill(proc)
            raise
        finally:
            shutil.rmtree(work, ignore_errors=True)
        events = []
        for line in out.decode("utf-8", "replace").splitlines():
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
        thread = next((e.get("thread_id") for e in events if e.get("type") == "thread.started"), None)
        folder = CODEX_HOME / "generated_images" / str(thread)
        made = sorted(glob.glob(str(folder / "*")), key=os.path.getmtime) if thread else []
        if not made:
            raise ToolError(_why(events, err.decode("utf-8", "replace"), what, len(refs)))
        try:
            _crop(Path(made[-1]), dest, SHAPES[shape][1])
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        _refusals.made(what)
        return {"path": str(dest.relative_to(Path.cwd())), "seconds": round(time.monotonic() - start)}


@mcp.tool(structured_output=False)
async def codex_image(
    prompts: list[str],
    aspect_ratio: str = "9:16",
    reference_images: list[str] | None = None,
    name: str | None = None,
    transparent: bool = False,
    bible: list[str] | None = None,
    shot: str | list[str] | None = None,
    background: bool = False,
) -> str:
    """Make AI images with the Codex CLI on this computer (OpenAI's image model, through the ChatGPT plan Codex is
    logged in with: free here, no key). About 45-90 s per image; give up to 8 prompts in one call and 3 are made at
    a time, so a whole shot list is one or two calls. Good at photorealism, any illustration style, and readable
    text inside the image (covers, title cards: put the exact words in quotes).
    prompts: one full description per image (subject, setting, light, shot size / lens, style, mood); any language.
    Each image is made separately and knows nothing of the others, so repeat the look (characters' age, clothes,
    hair; art style; colours) in every prompt to keep a series consistent.
    aspect_ratio: "9:16" (vertical video, default), "16:9", "1:1", "3:4", "4:3", "2:3", "3:2". Codex draws 2:3,
    3:2 or 1:1; other shapes are cut from the middle, so keep the subject centred.
    reference_images: up to 4 project files (media/...) to keep a person, product or style the same; say in the
    prompt what to keep from them ("the same old woman as in the reference image").
    name: short file name without extension (numbered when there are several). transparent: true for a cut-out on
    a transparent background (PNG); otherwise JPEG.
    The project's bible (bible_list) is followed by itself: the entries a prompt names, and every style entry, add
    their look to that prompt and their reference pictures after yours (4 in all). bible: more entries by name, or
    [] for none. A result's "bible" lists what was used.
    shot: the shot on the project's shot list the images are for ("s3"), or a list with one per prompt: each file
    is recorded as a take of its shot, and the shot's cast comes from the bible.
    Returns the saved paths in media/ and, for any image that failed, why (a refusal: change the wording; Codex not
    logged in or its plan's limit reached: use another image tool if you have one). Never put real people into fake
    news-like scenes.
    background: true returns right away with a job id; get the files with codex_wait. Use it whenever there is other
    work to do meanwhile (the voice-over, transcripts, music, the cut list)."""
    prompts = [p for p in (prompts or []) if str(p).strip()]
    if not prompts:
        raise ToolError("Give at least one prompt.")
    if len(prompts) > MOST:
        raise ToolError(f"At most {MOST} prompts per call; split the list.")
    if aspect_ratio not in SHAPES:
        raise ToolError(f"aspect_ratio must be one of {', '.join(SHAPES)}")
    refs = [_ref(r) for r in (reference_images or [])]
    if len(refs) > 4:
        raise ToolError("At most 4 reference images.")
    if bible is not None and not isinstance(bible, list):
        raise ToolError("bible: a list of entry names ([] = don't use the bible for these).")
    if isinstance(shot, list) and len(shot) != len(prompts):
        raise ToolError("shot: one shot id for all the prompts, or a list with one per prompt.")
    plans = []  # (prompt with the bible's look, its reference pictures, the entries used, its shot), one per image
    for p, sid in zip(prompts, shot if isinstance(shot, list) else [shot] * len(prompts)):
        try:
            sh = project_shots.get(Path.cwd(), str(sid)) if sid not in (None, "") else None
            b = project_bible.for_prompt(Path.cwd(), p, bible, room=4 - len(refs),
                                         have=[str(r) for r in reference_images or []], soft=sh and sh.get("cast"))
        except (project_bible.BibleError, project_shots.ShotsError) as e:
            raise ToolError(str(e)) from None
        plans.append((b["prompt"], refs + [_ref(x) for x in b["refs"]], b["used"], sh and sh["id"]))
    codex = which("codex")
    if not codex:
        raise ToolError("The Codex CLI is not installed on this computer (npm install -g @openai/codex, then "
                        "codex login). Use another image tool if you have one.")
    ext = "png" if transparent else "jpg"
    base = name or "codex-image"
    dests = [_dest(base if len(prompts) == 1 else f"{base}-{i + 1}", ext) for i in range(len(prompts))]

    async def make(i: int) -> dict:
        (p, r, used, sid), d = plans[i], dests[i]
        try:
            out = await _one(codex, p, aspect_ratio, r, transparent, d, sid or (f"{base}-{i + 1}" if len(prompts) > 1 else base))
        except BaseException:
            d.unlink(missing_ok=True)
            raise
        finally:
            _taken.discard(d)
        if used:
            out["bible"] = used
        if sid:
            try:  # the image is made: trouble with the record is only reported
                t = project_shots.add_take(Path.cwd(), sid, out["path"], "codex-image", prompts[i])
                out["shot"], out["take"] = t["shot"], t["take"]
            except Exception as e:  # noqa: BLE001
                out["shot_note"] = f"Not recorded on shot {sid}: {e}"
        return out

    if background:
        _jobs.adopt()
        jid = _jobs.start(f"{len(prompts)} images", [(d.stem, lambda note, i=i: make(i)) for i, d in enumerate(dests)])
        return _out(project_jobs.started(jid, len(prompts), "codex_wait"))
    results = await asyncio.gather(*(make(i) for i in range(len(prompts))), return_exceptions=True)
    out = [{"prompt": p[:80], "error": reason(r)} if isinstance(r, BaseException) else r for p, r in zip(prompts, results)]
    if all("error" in r for r in out):
        raise ToolError(_out(out))
    return _out(out)


_jobs = project_jobs.Jobs("codex")  # nothing to resume: Codex runs on this computer and ends with this process


@mcp.tool(structured_output=False, annotations=ToolAnnotations(readOnlyHint=True))
async def codex_wait(jobs: list[str] | None = None, max_wait_s: int = 300) -> str:
    """Get the images started with codex_image background=true: waits until they are made, at most max_wait_s seconds
    (0: only look; at most 600), and returns the path (or the error) of each one that is there. jobs: the job ids
    (default: all not collected yet). Call it when the rest of the work is done and you need the files; if "running"
    isn't 0, use what is there and call it again."""
    try:
        r = await _jobs.wait(jobs, max_wait_s)
    except project_jobs.JobError as e:
        raise ToolError(str(e)) from None
    return _out(r) if r["jobs"] else "Nothing is being made in the background."


if __name__ == "__main__":
    mcp.run()
