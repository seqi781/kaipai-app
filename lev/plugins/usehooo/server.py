"""usehooo plugin (MCP server): AI images, AI video clips and Chinese/multilingual voice-over via api.usehooo.com.

One key (USEHOOO_API_KEY, saved on the plugins page or with `/plugins key usehooo USEHOOO_API_KEY`) for all
models. Every result is downloaded into the project's media/ right away (the service's links expire after 7
days), so the agent can cut with it like any other material. The project folder is the working directory.
API docs: https://api.usehooo.com/docs.md
"""

import asyncio
import base64
import io
import json
import mimetypes
import os
import re
import shutil
import subprocess
import time
import uuid
import wave
from pathlib import Path
from typing import Any, Callable

import httpx
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from lev import bible as project_bible
from lev import jobs as project_jobs
from lev import shots as project_shots
from lev.tool_errors import PluginServer, Refusals, reason

BASE = os.environ.get("USEHOOO_BASE_URL", "https://api.usehooo.com/v1").rstrip("/")
RATIOS = ["16:9", "9:16", "1:1", "4:3", "3:4", "3:2", "2:3", "5:4", "4:5", "21:9", "9:21", "2:1", "1:2"]
TTS_MAX = 600  # characters per speech request
VIDEO_BATCH = 12  # clips per ai_videos call
IMAGE_BATCH = 12  # images per ai_images call
AT_ONCE = 8  # images and clips generating at the same time, over all calls (the account's limit; past it: 429, wait)
API_AT_ONCE = 3  # requests with the key in flight at the same time (the docs' limit per key)
_api_slots: asyncio.Semaphore | None = None
_gen_slots: asyncio.Semaphore | None = None
_taken: set[Path] = set()  # names given to files still being made (several calls may be at work at once)
READ = ToolAnnotations(readOnlyHint=True)  # changes nothing: both cores run such calls side by side

mcp = PluginServer("usehooo")
_refusals = Refusals()


def _api() -> asyncio.Semaphore:
    """Keeps this plugin under the per-key limit of requests in flight (many clips poll at once)."""
    global _api_slots
    if _api_slots is None:
        _api_slots = asyncio.Semaphore(API_AT_ONCE)
    return _api_slots


def _making() -> asyncio.Semaphore:
    """A place among the images and clips generating right now."""
    global _gen_slots
    if _gen_slots is None:
        _gen_slots = asyncio.Semaphore(AT_ONCE)
    return _gen_slots


def _retry_after(r: httpx.Response, default: float) -> float:
    try:
        return max(float(r.headers.get("retry-after") or 0), default)
    except ValueError:
        return default


def _out(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1)


class NotMade(ToolError):
    """The generator failed without a reason (upstream_failed, not charged): the same request may well work later."""


RETRY_WAITS = (15, 30, 60, 90, 120)  # seconds before sending a request again that the generator failed on
RETRY_FOR = 10 * 60  # ... unless it has been at it for this long already

Note = Callable[[dict], None]  # lev/jobs.py: keeps what is needed to fetch the result later


def _headers() -> dict:
    key = os.environ.get("USEHOOO_API_KEY", "").strip()
    if not key:
        raise ToolError("USEHOOO_API_KEY is not set: ask the user to add it on the plugins page.")
    return {"Authorization": f"Bearer {key}"}


def _what(data: dict | None) -> str | None:
    """What an image or clip is for: its shot, else its file name (refusals in a row are counted by it)."""
    data = data or {}
    return (data.get("meta") or {}).get("shot") or data.get("name")


def _hint(code: str, msg: str, data: dict | None = None) -> str:
    """What the agent should do about an error of the service, the same wherever it comes up: when a request is sent
    or while it is being made. data: what was being made ({"name", "meta", "pictures"})."""
    if code == "upstream_rejected":
        return "\n" + _refusals.advice(msg, _what(data), (data or {}).get("pictures") or 0)
    hint = {
        "insufficient_balance": " Tell the user the usehooo balance is used up.",
        "paid_balance_required": " This model needs paid balance; tell the user.",
        "upstream_failed": " usehooo's generator failed and gave no reason; the same request was already sent again a few times, with pauses. The prompt is most likely fine: don't rewrite it and don't send it again right away. Use another tool for the job if you have one (codex_image for pictures), go on with what is made, or tell the user the service is having trouble and to try later.",
        "content_policy_violation": " The text failed the safety check. Do NOT retry automatically (repeated failures get the key banned); tell the user.",
        "model_not_found": " usehooo has taken this model down: other voices or prompts won't help. For voice-over load the kokoro plugin (free, on this computer) or elevenlabs; otherwise tell the user.",
        "invalid_api_key": " The key is wrong or disabled; ask the user to check it on the plugins page.",
        "model_unavailable": " This model is down on usehooo right now (not charged). Use another tool for the job if you have one (e.g. ElevenLabs for voice-over), otherwise tell the user to try again later.",
        "upstream_unavailable": " usehooo's generator is temporarily unavailable (not charged; already retried). Try again in a minute or tell the user.",
    }.get(code, "")
    return hint


def _error(r: httpx.Response, data: dict | None = None) -> ToolError:
    try:
        e = r.json().get("error") or {}
        code, msg = str(e.get("code") or ""), str(e.get("message") or "")
    except Exception:  # noqa: BLE001
        code, msg = "", r.text[:300]
    return ToolError(f"usehooo HTTP {r.status_code} {code}: {msg}{_hint(code, msg, data)}")


async def _post(c: httpx.AsyncClient, path: str, body: dict, idempotent: bool = True) -> httpx.Response:
    """POST, retrying what the docs say is safe to retry: 503 (temporarily unavailable, not charged) and 429
    (rate limits, wait Retry-After). Image and video posts carry one Idempotency-Key for all attempts, so a
    retry never creates or bills a second task; so a dropped connection is retried for them too, and for the rest
    only when the request never got there."""
    headers = {**_headers(), **({"Idempotency-Key": uuid.uuid4().hex} if idempotent else {})}
    for attempt in range(4):
        try:
            async with _api():
                r = await c.post(f"{BASE}{path}", json=body, headers=headers, timeout=120)
        except httpx.HTTPError as e:
            unsent = isinstance(e, (httpx.ConnectError, httpx.ConnectTimeout))
            if attempt < 3 and (unsent or idempotent):
                await asyncio.sleep(5 * (attempt + 1))
                continue
            raise ToolError(f"No answer from usehooo ({reason(e)}): a network problem, nothing is wrong with the "
                            "request. " + ("It never got there, so nothing was charged. " if unsent else
                                           "It may have been received and charged: check ai_balance. ")
                            + "Try once more in a minute, or tell the user.") from None
        if r.status_code not in (429, 503) or attempt == 3:
            return r
        try:
            code = (r.json().get("error") or {}).get("code")
        except Exception:  # noqa: BLE001
            code = None
        if code == "model_unavailable":
            return r
        try:
            wait = float(r.headers.get("retry-after") or 0)
        except ValueError:
            wait = 0
        await asyncio.sleep(min(max(wait, 5 * (attempt + 1)), 30))
    return r


def _name(name: str | None, kind: str, ext: str) -> Path:
    """media/<name>.<ext>, never overwriting: ai-image-1.webp, my-shot-2.mp4 …, nor a name given to a file still
    being made (_taken: give it back with _taken.discard once the file is there, or won't come)."""
    stem = re.sub(r"[^\w\-]+", "-", (name or "").strip(), flags=re.UNICODE).strip("-")[:60] or f"ai-{kind}"
    media = Path.cwd() / "media"
    media.mkdir(exist_ok=True)
    p = media / f"{stem}.{ext}"
    i = 2
    while p.exists() or p in _taken:
        p = media / f"{stem}-{i}.{ext}"
        i += 1
    _taken.add(p)
    return p


def _image_ref(ref: str) -> str:
    """A reference image: an https link is passed as is; a file in the project becomes a data: URL."""
    if ref.startswith(("http://", "https://", "data:")):
        return ref
    p = Path(ref)
    if not p.is_absolute():
        p = Path.cwd() / p
    if not p.is_file():
        raise ToolError(f"Reference image not found: {ref}")
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    if not mime.startswith("image/"):
        raise ToolError(f"Not an image: {ref} (use a still frame instead of a video)")
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def _ratio(aspect_ratio: str | None) -> str | None:
    if not aspect_ratio or aspect_ratio == "auto":
        return None
    if aspect_ratio not in RATIOS:
        raise ToolError(f"aspect_ratio must be one of {', '.join(RATIOS)}")
    return aspect_ratio


def _bible(prompt: str, names: Any, have: list[str], most: int, cast: list[str] | None = None
           ) -> tuple[str, list[str], list[str]]:
    """The project's bible (lev/bible.py): the look of the entries the prompt names (and of every style entry, and
    of the cast of the shot it is for) is added to the prompt, their reference pictures to the request while there is
    room (most: how many it takes in all; 0 = words only). -> (prompt, every reference picture, the entries used)."""
    if names is not None and not isinstance(names, list):
        raise ToolError("bible: a list of entry names ([] = don't use the bible for this one).")
    try:
        b = project_bible.for_prompt(Path.cwd(), prompt, names, room=max(0, most - len(have)), have=have, soft=cast)
    except project_bible.BibleError as e:
        raise ToolError(str(e)) from None
    return b["prompt"], [*have, *b["refs"]], b["used"]


def _shot(shot: Any) -> dict | None:
    """The shot on the shot list (lev/shots.py) a file is for, checked before anything is generated (or paid for)."""
    if shot in (None, ""):
        return None
    if not isinstance(shot, str):
        raise ToolError('shot: the id of a shot on the shot list, like "s3".')
    try:
        return project_shots.get(Path.cwd(), shot)
    except project_shots.ShotsError as e:
        raise ToolError(str(e)) from None


def _record(meta: dict | None, out: dict, tool: str, prompt: str) -> dict:
    """The bible entries a file used, and the file recorded as a take of its shot. The file is made and paid for by
    then: trouble with the record is only reported, never lost the file."""
    meta = meta or {}
    if meta.get("bible"):
        out["bible"] = meta["bible"]
    if meta.get("shot"):
        try:
            r = project_shots.add_take(Path.cwd(), meta["shot"], out["path"], tool, prompt, out.get("cost"))
            out["shot"], out["take"] = r["shot"], r["take"]
        except Exception as e:  # noqa: BLE001
            out["shot_note"] = f"Not recorded on shot {meta['shot']}: {e}"
    return out


async def _download(c: httpx.AsyncClient, url: str, dest: Path) -> None:
    """Right after a task finishes the file sometimes answers 503 for several minutes (a 7 s clip was still 503
    after 2 min): retry for about 8 min. The task is paid for by then, so it is worth the wait."""
    status: Any = None
    for wait in (0, 3, 5, 10, 15, 20, 30, 40, 60, 60, 60, 60, 60, 60):
        await asyncio.sleep(wait)
        try:
            r = await c.get(url, timeout=300, follow_redirects=True)
        except httpx.HTTPError as e:
            status = type(e).__name__
            continue
        if r.status_code == 200:
            dest.write_bytes(r.content)
            return
        status = r.status_code
        if r.status_code < 500 and r.status_code != 429:
            break
    raise ToolError(f"Generated, but the download failed ({status}). The link works for 7 days, "
                    f"download it later with curl into media/: {url}")


async def _poll(c: httpx.AsyncClient, url: str, limit: float, data: dict | None = None) -> dict:
    start = time.monotonic()
    wait = 5.0
    while True:
        await asyncio.sleep(wait)
        wait = 5.0
        if time.monotonic() - start > limit:
            raise ToolError(f"Still not finished after {int(limit / 60)} minutes; it keeps running on usehooo "
                            f"({url.rsplit('/', 1)[-1]}).")
        try:
            async with _api():
                r = await c.get(url, headers=_headers(), timeout=30)
        except httpx.HTTPError:  # a dropped connection while it generates: ask again
            continue
        if r.status_code in (429, 503):  # busy (many clips asking at once): ask again a bit later
            wait = min(_retry_after(r, 5), 30)
            continue
        if r.status_code != 200:
            raise _error(r, data)
        task = r.json()
        if task.get("status") in ("completed", "refunded"):
            return task
        if task.get("status") == "failed":
            e = task.get("error") or {}
            code, msg = str(e.get("code") or "no code"), str(e.get("message") or "no reason given")
            raise (NotMade if code == "upstream_failed" else ToolError)(f"Generation failed ({code}): {msg} (not charged).{_hint(code, msg, data)}")


async def _again(make: Callable[[], Any]) -> dict:
    """Run make() (send a request and wait for its file); when the generator fails without a reason, which isn't
    charged and often passes, send it again after a pause."""
    start = time.monotonic()
    for wait in (*RETRY_WAITS, None):
        try:
            return await make()
        except NotMade:
            if wait is None or time.monotonic() - start > RETRY_FOR:
                raise
            await asyncio.sleep(wait)
    raise AssertionError("unreachable")


def _cost(task: dict) -> str | None:
    c = task.get("cost") or {}
    return f"¥{c['amount']}" if c.get("amount") else None


@mcp.tool(structured_output=False)
async def ai_image(
    prompt: str,
    aspect_ratio: str = "9:16",
    reference_images: list[str] | None = None,
    name: str | None = None,
    model: str = "muse-image",
    bible: list[str] | None = None,
    shot: str | None = None,
    background: bool = False,
) -> str:
    """Generate one AI image and save it into media/ (takes 30 s to 2 min; costs money, ¥0.05 per image with
    muse-image). Use it for shots the user has no footage for: illustrations, backgrounds, covers, scenes.
    prompt: a detailed description of the picture (subject, setting, light, style, composition); it may be
    in any language. aspect_ratio: match the video (9:16 vertical, 16:9 landscape, 1:1 …).
    reference_images: up to 10 project files (media/...) or https links, for keeping a person, product or
    style consistent. name: a short file name without extension. model: "muse-image" (about 2K, 13 aspect
    ratios) or "codex-image" (only when ai_balance lists it; 1:1, 3:2, 2:3; better at text in images).
    Returns the saved path and the cost. Never put real people into fake news-like scenes.
    Several images (a set of starting frames): ai_images makes them at the same time.
    A product whose packaging carries words (a brand name on a can): muse-image keeps pictures free of text of its
    own accord and may refuse (upstream_rejected, not charged) a prompt that asks for printed words; say they are
    already on the reference's packaging and stay unchanged ("keep the words printed on the reference can exactly
    as they are"), which usually goes through; it can still be refused now and then: try once more.
    The project's bible (bible_list) is followed by itself: the entries the prompt names, and every style entry,
    add their look and their reference pictures (after yours). bible: more entries to add by name, or [] for none
    (a shot where someone must look different on purpose). The result's "bible" lists what was used.
    shot: the shot on the project's shot list this image is for ("s3"): the file is recorded as a take of it, and
    the shot's cast comes from the bible.
    background: true returns right away with a job id and you go on with other work; get the file with ai_wait."""
    body, meta = _image_body(prompt, aspect_ratio, reference_images, model, bible, shot)
    if background:
        return _background("1 image", [(name or "image 1", lambda c, note: _image(c, body, name, meta, note))])
    async with httpx.AsyncClient() as c:
        return _out(await _image(c, body, name, meta))


def _image_body(prompt: Any, aspect_ratio: Any = "9:16", reference_images: Any = None, model: Any = "muse-image",
                bible: Any = None, shot: Any = None) -> tuple[dict, dict]:
    """One image's request, checked before anything is generated (or paid for), and what to record when it is made:
    {"bible": the entries it uses, "shot": the shot it is for}."""
    if not isinstance(prompt, str) or not prompt.strip():
        raise ToolError("Each image needs a prompt.")
    if reference_images and (not isinstance(reference_images, list) or len(reference_images) > 10):
        raise ToolError("reference_images: a list of at most 10.")
    sh = _shot(shot)
    prompt, refs, used = _bible(prompt, bible, [str(x) for x in reference_images or []], 10, sh and sh.get("cast"))
    body: dict[str, Any] = {"model": model or "muse-image", "prompt": prompt, "async": True}
    if r := _ratio(aspect_ratio):
        body["aspect_ratio"] = r
    if refs:
        body["images"] = [_image_ref(x) for x in refs]
    return body, {"bible": used, "shot": sh and sh["id"]}


async def _image(c: httpx.AsyncClient, body: dict, name: str | None, meta: dict | None = None,
                 note: Note | None = None) -> dict:
    """Generate one image and save it into media/. While usehooo's queue or the account is full (429
    capacity_full / too_many_tasks: other images of a batch, other agents), it waits its turn (up to 10 min)."""
    data = {"kind": "image", "name": name, "meta": meta, "model": body.get("model"), "prompt": body.get("prompt"),
            "pictures": len(body.get("images") or [])}
    async def make() -> dict:
        start = time.monotonic()
        while True:
            r = await _post(c, "/images/generations", body)
            if r.status_code in (200, 202):
                break
            if r.status_code != 429 or time.monotonic() - start > 10 * 60:
                raise _error(r, data)
            await asyncio.sleep(_retry_after(r, 15))
        task = r.json()
        data["id"] = task.get("id")
        if note and data["id"]:
            note(data)  # paid from here on: a job can fetch it later even if this process ends
        return await _image_made(c, data, task)

    async with _making():
        return await _again(make)


async def _image_made(c: httpx.AsyncClient, data: dict, task: dict | None = None) -> dict:
    """Wait for an image usehooo is making and save it into media/."""
    if not task or task.get("status") != "completed" or not task.get("data"):
        task = await _poll(c, f"{BASE}/images/tasks/{data['id']}", 10 * 60, data)
    url = (task.get("data") or [{}])[0].get("url") or task.get("url")
    ext = Path(url.split("?")[0]).suffix.lstrip(".") or "png"
    dest = _name(data.get("name"), "image", ext)
    try:
        await _download(c, url, dest)
    finally:
        _taken.discard(dest)
    _refusals.made(_what(data))
    out = {"path": str(dest.relative_to(Path.cwd())), "model": task.get("model"), "cost": _cost(task)}
    return _record(data.get("meta"), out, data.get("model") or "ai_image", data.get("prompt") or "")


@mcp.tool(structured_output=False)
async def ai_images(images: list[dict[str, Any]], background: bool = False) -> str:
    """Generate several AI images at the same time and save them into media/: up to 12 per call (8 generating at
    once; past the account's limit an image waits its turn), so a set (the starting frames of a video's clips,
    covers to choose from) takes about as long as its slowest images instead of a minute each, one after another. images: a list of {"prompt", "aspect_ratio" (default "9:16"),
    "reference_images", "name", "model", "bible", "shot"}, each the same as in ai_image (the project's bible is
    followed too) (¥0.05 per image with muse-image). Every
    image gets its own result (path, cost, or its error); one failing doesn't stop the others. An image that
    needs another as its reference (a product shot made first, then the scenes with it) has to exist first:
    make that one with ai_image, then the rest here.
    background: true returns right away with a job id; get the files with ai_wait. Use it whenever there is other
    work to do meanwhile (the voice-over, transcripts, music, the cut list)."""
    if not images:
        raise ToolError("No images.")
    if len(images) > IMAGE_BATCH:
        raise ToolError(f"At most {IMAGE_BATCH} images per call; send the rest in another call.")
    todo = []
    for i, x in enumerate(images, 1):
        if not isinstance(x, dict):
            raise ToolError(f"Image {i} must be an object with a prompt.")
        try:
            body, meta = _image_body(x.get("prompt"), x.get("aspect_ratio", "9:16"), x.get("reference_images"),
                                     x.get("model", "muse-image"), x.get("bible"), x.get("shot"))
            todo.append((body, x.get("name") if isinstance(x.get("name"), str) else None, meta))
        except ToolError as e:
            raise ToolError(f"Image {i}: {e}") from None
    if background:
        return _background(f"{len(todo)} images", [
            (name or f"image {i}", lambda c, note, b=body, n=name, m=meta: _image(c, b, n, m, note))
            for i, (body, name, meta) in enumerate(todo, 1)])

    async def one(c: httpx.AsyncClient, i: int, body: dict, name: str | None, meta: dict) -> dict:
        try:
            return {"image": i, **await _image(c, body, name, meta)}
        except Exception as e:  # noqa: BLE001  one image's trouble mustn't lose the others
            return {"image": i, "error": reason(e)}

    async with httpx.AsyncClient() as c:
        results = await asyncio.gather(*(one(c, i, body, name, meta) for i, (body, name, meta) in enumerate(todo, 1)))
    total = sum(float(r["cost"].lstrip("¥")) for r in results if r.get("cost"))
    made = sum(1 for r in results if "path" in r)
    return _out({"made": made, "failed": len(results) - made, "cost": f"¥{total:.2f}" if total else None,
                 "images": results})


def _sound(p: Path) -> bool | None:
    """Does the clip have a sound track? None when ffprobe isn't there to tell."""
    exe = shutil.which("ffprobe")
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                            "-of", "csv=p=0", str(p)], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return bool(r.stdout.strip()) if r.returncode == 0 else None


def _clip(prompt: Any, duration: Any = 5, aspect_ratio: Any = "9:16", images: Any = None, name: Any = None,
          model: Any = "muse-video", bible: Any = None, shot: Any = None) -> dict:
    """One clip's settings, checked before anything is generated (or paid for)."""
    if not isinstance(prompt, str) or not prompt.strip():
        raise ToolError("Each clip needs a prompt.")
    try:
        duration = int(duration)
    except (TypeError, ValueError):
        raise ToolError("duration must be 2 to 10 seconds.") from None
    if not 2 <= duration <= 10:
        raise ToolError("duration must be 2 to 10 seconds.")
    if images and (not isinstance(images, list) or len(images) > 4):
        raise ToolError("images: a list of at most 4.")
    # the bible's pictures go after a starting frame; without one the first picture would become the clip's start
    sh = _shot(shot)
    prompt, images, used = _bible(prompt, bible, [str(x) for x in images or []], 4 if images else 0,
                                  sh and sh.get("cast"))
    body: dict[str, Any] = {"model": model or "muse-video", "prompt": prompt, "duration": duration}
    if r := _ratio(aspect_ratio):
        body["aspect_ratio"] = r
    if images:
        body["images"] = [_image_ref(str(x)) for x in images]
    return {"body": body, "name": name if isinstance(name, str) else None, "meta": {"bible": used, "shot": sh and sh["id"]}}


async def _video(c: httpx.AsyncClient, clip: dict, note: Note | None = None) -> dict:
    """Generate one clip and save it into media/. While the account already has as many clips generating as it
    may (429 too_many_tasks: other clips of a batch, other agents), it waits for one to finish (up to 20 min)."""
    body = clip["body"]
    data = {"kind": "video", "name": clip["name"], "meta": clip.get("meta"), "model": body.get("model"),
            "prompt": body.get("prompt"), "pictures": len(body.get("images") or [])}
    async def make() -> dict:
        start = time.monotonic()
        while True:
            r = await _post(c, "/videos", body)
            if r.status_code in (200, 201, 202):
                break
            if r.status_code != 429 or time.monotonic() - start > 20 * 60:
                raise _error(r, data)
            await asyncio.sleep(_retry_after(r, 20))
        data["id"] = r.json()["id"]
        if note:
            note(data)  # paid from here on: a job can fetch it later even if this process ends
        return await _video_made(c, data)

    async with _making():
        return await _again(make)


async def _video_made(c: httpx.AsyncClient, data: dict) -> dict:
    """Wait for a clip usehooo is making and save it into media/."""
    task = await _poll(c, f"{BASE}/videos/{data['id']}", 30 * 60, data)
    dest = _name(data.get("name"), "video", "mp4")
    try:
        await _download(c, task["url"], dest)
    finally:
        _taken.discard(dest)
    _refusals.made(_what(data))
    out = {"path": str(dest.relative_to(Path.cwd())), "seconds": task.get("duration_seconds"),
           "size": task.get("aspect_ratio"), "cost": _cost(task)}
    _record(data.get("meta"), out, data.get("model") or "ai_video", data.get("prompt") or "")
    if await asyncio.to_thread(_sound, dest) is False:
        out["sound"] = False
        out["note"] = "This clip came without sound: add sound in the cut, or make it again if it needs its own."
    return out


async def _resume(data: dict) -> dict:
    """A job left by an earlier process (the conversation was closed): fetch what usehooo was already making."""
    async with httpx.AsyncClient() as c:
        return await (_video_made if data.get("kind") == "video" else _image_made)(c, data)


_jobs = project_jobs.Jobs("usehooo", _resume)


def _background(what: str, todo: list[tuple[str, Callable[[httpx.AsyncClient, Note], Any]]]) -> str:
    """Start a job (lev/jobs.py) for background=true. todo: (label, make), make(client, note) -> a result."""
    _headers()  # no key: say so now
    _jobs.adopt()

    def runner(make):
        async def run(note: Note) -> dict:
            async with httpx.AsyncClient() as c:
                return await make(c, note)
        return run

    return _out(project_jobs.started(_jobs.start(what, [(label, runner(make)) for label, make in todo]), len(todo),
                                     "ai_wait"))


@mcp.tool(structured_output=False)
async def ai_video(
    prompt: str,
    duration: int = 5,
    aspect_ratio: str = "9:16",
    images: list[str] | None = None,
    name: str | None = None,
    model: str = "muse-video",
    bible: list[str] | None = None,
    shot: str | None = None,
    background: bool = False,
) -> str:
    """Generate one AI video clip (720p MP4, 24 fps, usually with sound) and save it into media/. Takes about
    1 to 3 minutes; costs ¥0.10 per second. Several clips: ai_videos makes them at the same time.
    duration: 2 to 10 seconds. aspect_ratio: 16:9, 9:16, 1:1, 4:3, 3:4, 3:2, 2:3, 5:4, 4:5, 21:9, 9:21, 2:1 or
    1:2; if the prompt names a ratio it must be this one (a prompt that says another gets refused).
    prompt: what happens, second by second if needed (action, camera movement, mood, sound); keep it consistent
    with the duration. images: up to 4 project files (media/...) or https links; the FIRST image is the starting
    frame (make it the same aspect ratio as the clip, e.g. from ai_image), the rest are references for people,
    scene and style. name: a short file name without extension. Returns the saved path, length and cost.
    How this generator tends to behave (from tests; what to make is still up to the user's request):
    - It follows about 3 to 5 actions in 10 s; more get merged or dropped, and things tend to happen a little
      earlier than the times written.
    - Hard cuts inside one clip are unreliable (the face may change after the cut): when the video needs several
      shots or cuts on the beat, one clip per shot, joined in the cut, is steadier.
    - A starting frame keeps people, clothes and framing steady. For a first-person (POV) view, a starting frame
      seen through the viewer's eyes keeps the viewer out of the picture; text alone often shows them.
    - It knows only what the prompt says: a shot taken from a longer script needs its setting (era, place, who),
      and a one-line idea gives a generic clip unless it is written out (who, where, action, camera, sound).
    - What happens to objects goes better spelled out in order (pick it up, tap it, cut it, then taste it).
    - Now and then a clip comes without sound; the result then says "sound": false.
    The project's bible (bible_list) is followed by itself: the entries the prompt names, and every style entry, add
    their look to the prompt and, when there is a starting frame, their reference pictures after it. bible: more
    entries by name, or [] for none. The result's "bible" lists what was used.
    shot: the shot on the project's shot list this clip is for ("s3"): the file is recorded as a take of it, and
    the shot's cast comes from the bible.
    background: true returns right away with a job id and you go on with other work; get the clip with ai_wait."""
    clip = _clip(prompt, duration, aspect_ratio, images, name, model, bible, shot)
    if background:
        return _background("1 video", [(name or "clip 1", lambda c, note: _video(c, clip, note))])
    async with httpx.AsyncClient() as c:
        return _out(await _video(c, clip))


@mcp.tool(structured_output=False)
async def ai_videos(clips: list[dict[str, Any]], background: bool = False) -> str:
    """Generate several AI video clips at the same time and save them into media/: up to 12 per call, 8
    generating at once, so a batch takes about as long as its slowest clip instead of one after another (several
    minutes; with more than 8, or other agents generating too, some wait their turn). clips: a list of
    {"prompt", "duration" (2-10, default 5), "aspect_ratio" (default "9:16"), "images", "name", "bible", "shot"}, each the
    same as in ai_video (read its notes on how the generator behaves; the project's bible is followed too). Costs ¥0.10 per second of every clip made; before
    a big batch, check ai_balance and tell the user what it may cost. Every clip gets its own result (path,
    seconds, cost, or its error); one failing doesn't stop the others. Make the starting frames first, then send
    all the clips here.
    background: true returns right away with a job id; get the clips with ai_wait. Use it whenever there is other
    work to do meanwhile (the voice-over, transcripts, music, the cut list): clips take minutes."""
    if not clips:
        raise ToolError("No clips.")
    if len(clips) > VIDEO_BATCH:
        raise ToolError(f"At most {VIDEO_BATCH} clips per call; send the rest in another call.")
    todo = []
    for i, x in enumerate(clips, 1):
        if not isinstance(x, dict):
            raise ToolError(f"Clip {i} must be an object with a prompt.")
        try:
            todo.append(_clip(x.get("prompt"), x.get("duration", 5), x.get("aspect_ratio", "9:16"),
                              x.get("images"), x.get("name"), x.get("model", "muse-video"), x.get("bible"),
                              x.get("shot")))
        except ToolError as e:
            raise ToolError(f"Clip {i}: {e}") from None
    if background:
        return _background(f"{len(todo)} videos", [
            (clip["name"] or f"clip {i}", lambda c, note, clip=clip: _video(c, clip, note)) for i, clip in enumerate(todo, 1)])

    async def one(c: httpx.AsyncClient, i: int, clip: dict) -> dict:
        try:
            return {"clip": i, **await _video(c, clip)}
        except Exception as e:  # noqa: BLE001  one clip's trouble mustn't lose the others
            return {"clip": i, "error": reason(e)}

    async with httpx.AsyncClient() as c:
        results = await asyncio.gather(*(one(c, i, clip) for i, clip in enumerate(todo, 1)))
    total = sum(float(r["cost"].lstrip("¥")) for r in results if r.get("cost"))
    made = sum(1 for r in results if "path" in r)
    return _out({"made": made, "failed": len(results) - made, "cost": f"¥{total:.2f}" if total else None,
                 "clips": results})


@mcp.tool(structured_output=False, annotations=READ)
async def ai_wait(jobs: list[str] | None = None, max_wait_s: int = 300) -> str:
    """Get the images and clips started with background=true: waits until they are made, at most max_wait_s seconds
    (0: only look; at most 600), and returns the path and cost (or the error) of each one that is there. jobs: the
    job ids (default: all not collected yet, also ones left from an earlier conversation in this project). Call it when
    the rest of the work is done and you need the files; if "running" isn't 0, use what is there and call it again."""
    try:
        r = await _jobs.wait(jobs, max_wait_s)
    except project_jobs.JobError as e:
        raise ToolError(str(e)) from None
    return _out(r) if r["jobs"] else "Nothing is being made in the background."


def _chunks(text: str) -> list[str]:
    """Split at sentence ends (then commas, then hard) so each piece is at most TTS_MAX characters."""
    out, rest = [], text.strip()
    while len(rest) > TTS_MAX:
        window = rest[:TTS_MAX]
        cut = max(window.rfind(ch) for ch in "。！？!?.\n")
        if cut < TTS_MAX // 3:
            cut = max(window.rfind(ch) for ch in "，,；;、 ")
        if cut < TTS_MAX // 3:
            cut = TTS_MAX - 1
        out.append(rest[: cut + 1].strip())
        rest = rest[cut + 1:].strip()
    if rest:
        out.append(rest)
    return out


@mcp.tool(structured_output=False)
async def ai_voice(text: str, voice: str = "Cherry", name: str | None = None, shot: str | None = None) -> str:
    """Read text aloud (voice-over) and save a WAV into media/. Since December 2026 usehooo has this voice model
    taken down (model_not_found): for voice-over load the kokoro plugin (free, on this computer) or elevenlabs
    first, and use this one only when the user asks for it. Costs ¥3 per 10,000 characters; long text is
    split and joined automatically. Speaks Chinese, English, Japanese, Korean, French, German, Spanish,
    Italian, Portuguese, Russian. voice (write it exactly):
    women: Cherry (sunny, default), Serena (gentle), Maia (calm, intelligent), Elias (lecturer, explainer),
      Chelsie (anime girl), Momo (playful), Vivian (cute, sassy), Nini (soft, sweet), Stella (sweet girl),
      Mia (meek), Bella / Bunny (little girl), Katerina (mature, commanding), Seren (soothing),
      Bellona (loud, wuxia), Jennifer (cinematic American English), Sonrisa (cheerful Latina),
      Sohee (Korean), Ono Anna (Japanese girl);
    men: Ethan (warm, slight northern accent), Neil (news anchor), Andre (deep, steady), Moon (cool),
      Kai (relaxed), Ryan (punchy, dramatic), Eldric Sage (wise elder), Arthur (old man), Vincent (husky),
      Aiden (American English), Nofish, Mochi (boy), Pip (naughty kid), Radio Gol (football commentator),
      Bodega (Spanish), Alek (Russian), Dolce (Italian), Lenn (German), Emilien (French);
    Chinese dialects: Jada (Shanghainese, f), Dylan (Beijing, m), Li (Nanjing, m), Marcus (Shaanxi, m),
      Roy (Hokkien, m), Peter (Tianjin, m), Sunny (Sichuan, f), Eric (Sichuan, m), Rocky (Cantonese, m),
      Kiki (Cantonese, f).
    Speed can't be changed. If the text fails the safety check, do not retry: tell the user.
    shot: the shot on the project's shot list this line is for ("s3"): the file is recorded as a take of it.
    Returns the saved path, length in seconds and cost."""
    sh = _shot(shot)
    parts = _chunks(text)
    if not parts:
        raise ToolError("No text to read.")
    params = None
    frames: list[bytes] = []
    total = 0.0
    async with httpx.AsyncClient() as c:
        for part in parts:
            r = await _post(c, "/audio/speech", {"model": "qwen-tts", "input": part, "voice": voice},
                            idempotent=False)
            if r.status_code != 200:
                raise _error(r)
            total += float(r.headers.get("x-cost") or 0)
            with wave.open(io.BytesIO(r.content)) as w:
                if params is None:
                    params = w.getparams()
                frames.append(w.readframes(w.getnframes()))
    dest = _name(name, "voice", "wav")
    try:
        with wave.open(str(dest), "wb") as w:
            w.setparams(params)
            for f in frames:
                w.writeframes(f)
    finally:
        _taken.discard(dest)
    with wave.open(str(dest)) as w:
        seconds = round(w.getnframes() / w.getframerate(), 2)
    out = {"path": str(dest.relative_to(Path.cwd())), "seconds": seconds, "pieces": len(parts),
           "cost": f"¥{total:.3f}".rstrip("0").rstrip(".") if total else None}
    return _out(_record({"shot": sh and sh["id"]}, out, f"qwen-tts {voice}", text))


@mcp.tool(structured_output=False, annotations=READ)
async def ai_balance() -> str:
    """How much money is left on the usehooo account (CNY), and which models it offers now at what price. Check it before a big batch of images or
    videos, and tell the user the estimated cost first."""
    async with httpx.AsyncClient() as c:
        r, m = await asyncio.gather(*(c.get(f"{BASE}/{p}", headers=_headers(), timeout=30) for p in ("account", "models")))
    if r.status_code != 200:
        raise _error(r)
    a = r.json()
    models = [x for x in (m.json().get("data") or []) if not x.get("alias_of")] if m.status_code == 200 else []
    unit = {"per_second": "per second", "per_request": "each"}
    prices = {x["id"]: f"¥{p.get('unit_price')} {unit.get(p.get('billing_mode'), p.get('billing_mode') or '')}".strip()
              + ("" if x.get("available", True) else " (down right now)")
              + ("" if x.get("gift_allowed", True) else " (paid balance only)")
              for x in models if (p := x.get("pricing") or {})}
    return _out({"balance": a.get("balance"), "gift": a.get("gift_balance"), "paid": a.get("paid_balance"),
                 "frozen": a.get("frozen"), "models_now": prices or "couldn't be read; see the tools' notes"})


if __name__ == "__main__":
    mcp.run()
