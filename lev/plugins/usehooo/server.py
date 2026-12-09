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
import time
import uuid
import wave
from pathlib import Path
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

BASE = os.environ.get("USEHOOO_BASE_URL", "https://api.usehooo.com/v1").rstrip("/")
RATIOS = ["16:9", "9:16", "1:1", "4:3", "3:4", "3:2", "2:3", "5:4", "4:5", "21:9", "9:21", "2:1", "1:2"]
TTS_MAX = 600  # characters per speech request

mcp = MCPServer("usehooo")


def _out(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1)


def _headers() -> dict:
    key = os.environ.get("USEHOOO_API_KEY", "").strip()
    if not key:
        raise ToolError("USEHOOO_API_KEY is not set: ask the user to add it on the plugins page.")
    return {"Authorization": f"Bearer {key}"}


def _error(r: httpx.Response) -> ToolError:
    try:
        e = r.json().get("error") or {}
        code, msg = e.get("code", ""), e.get("message", "")
    except Exception:  # noqa: BLE001
        code, msg = "", r.text[:300]
    hint = {
        "insufficient_balance": " Tell the user the usehooo balance is used up.",
        "paid_balance_required": " This model needs paid balance; tell the user.",
        "upstream_rejected": " The generator refused it (usually content review): change the prompt or image; do not retry the same thing.",
        "content_policy_violation": " The text failed the safety check. Do NOT retry automatically (repeated failures get the key banned); tell the user.",
        "invalid_api_key": " The key is wrong or disabled; ask the user to check it on the plugins page.",
        "model_unavailable": " This model is down on usehooo right now (not charged). Use another tool for the job if you have one (e.g. ElevenLabs for voice-over), otherwise tell the user to try again later.",
        "upstream_unavailable": " usehooo's generator is temporarily unavailable (not charged; already retried). Try again in a minute or tell the user.",
    }.get(code, "")
    return ToolError(f"usehooo HTTP {r.status_code} {code}: {msg}{hint}")


async def _post(c: httpx.AsyncClient, path: str, body: dict, idempotent: bool = True) -> httpx.Response:
    """POST, retrying what the docs say is safe to retry: 503 (temporarily unavailable, not charged) and 429
    (rate limits, wait Retry-After). Image and video posts carry one Idempotency-Key for all attempts, so a
    retry never creates or bills a second task."""
    headers = {**_headers(), **({"Idempotency-Key": uuid.uuid4().hex} if idempotent else {})}
    for attempt in range(4):
        r = await c.post(f"{BASE}{path}", json=body, headers=headers, timeout=120)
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
    """media/<name>.<ext>, never overwriting: ai-image-1.webp, my-shot-2.mp4 …"""
    stem = re.sub(r"[^\w\-]+", "-", (name or "").strip(), flags=re.UNICODE).strip("-")[:60] or f"ai-{kind}"
    media = Path.cwd() / "media"
    media.mkdir(exist_ok=True)
    p = media / f"{stem}.{ext}"
    i = 2
    while p.exists():
        p = media / f"{stem}-{i}.{ext}"
        i += 1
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


async def _poll(c: httpx.AsyncClient, url: str, limit: float) -> dict:
    start = time.monotonic()
    while True:
        await asyncio.sleep(5)
        r = await c.get(url, headers=_headers(), timeout=30)
        if r.status_code != 200:
            raise _error(r)
        task = r.json()
        if task.get("status") in ("completed", "refunded"):
            return task
        if task.get("status") == "failed":
            e = task.get("error") or {}
            raise ToolError(f"Generation failed ({e.get('code')}): {e.get('message')} (not charged)")
        if time.monotonic() - start > limit:
            raise ToolError(f"Still not finished after {int(limit / 60)} minutes; task {task.get('id')} keeps running on usehooo.")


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
) -> str:
    """Generate one AI image and save it into media/ (takes 30 s to 2 min; costs money, ¥0.03 per image with
    muse-image). Use it for shots the user has no footage for: illustrations, backgrounds, covers, scenes.
    prompt: a detailed description of the picture (subject, setting, light, style, composition); it may be
    in any language. aspect_ratio: match the video (9:16 vertical, 16:9 landscape, 1:1 …).
    reference_images: up to 10 project files (media/...) or https links, for keeping a person, product or
    style consistent. name: a short file name without extension. model: "muse-image" (about 2K, 13 aspect
    ratios) or "codex-image" (¥0.10, only 1:1, 3:2, 2:3; better at text in images).
    Returns the saved path and the cost. Never put real people into fake news-like scenes."""
    body: dict[str, Any] = {"model": model, "prompt": prompt, "async": True}
    if r := _ratio(aspect_ratio):
        body["aspect_ratio"] = r
    if reference_images:
        if len(reference_images) > 10:
            raise ToolError("At most 10 reference images.")
        body["images"] = [_image_ref(x) for x in reference_images]
    async with httpx.AsyncClient() as c:
        r = await _post(c, "/images/generations", body)
        if r.status_code not in (200, 202):
            raise _error(r)
        task = r.json()
        if task.get("status") != "completed" or not task.get("data"):
            task = await _poll(c, f"{BASE}/images/tasks/{task['id']}", 10 * 60)
        url = (task.get("data") or [{}])[0].get("url") or task.get("url")
        ext = Path(url.split("?")[0]).suffix.lstrip(".") or "png"
        dest = _name(name, "image", ext)
        await _download(c, url, dest)
    return _out({"path": str(dest.relative_to(Path.cwd())), "model": task.get("model"), "cost": _cost(task)})


@mcp.tool(structured_output=False)
async def ai_video(
    prompt: str,
    duration: int = 5,
    aspect_ratio: str = "9:16",
    images: list[str] | None = None,
    name: str | None = None,
    model: str = "muse-video",
) -> str:
    """Generate one AI video clip (720p MP4, 24 fps, usually with sound) and save it into media/. Takes about
    1 to 3 minutes; costs ¥0.05 per second. duration: 2 to 10 seconds. prompt: what happens, second by
    second if needed (action, camera movement, mood, sound); keep it consistent with the duration.
    images: up to 4 project files (media/...) or https links; the FIRST image is the starting frame (make
    it the same aspect ratio as the clip, e.g. from ai_image), the rest are references for people, scene and
    style. A good way to get a consistent look: ai_image first, then animate it here.
    name: a short file name without extension. Returns the saved path, length and cost."""
    if not 2 <= int(duration) <= 10:
        raise ToolError("duration must be 2 to 10 seconds.")
    body: dict[str, Any] = {"model": model, "prompt": prompt, "duration": int(duration)}
    if r := _ratio(aspect_ratio):
        body["aspect_ratio"] = r
    if images:
        if len(images) > 4:
            raise ToolError("At most 4 images.")
        body["images"] = [_image_ref(x) for x in images]
    async with httpx.AsyncClient() as c:
        r = await _post(c, "/videos", body)
        if r.status_code not in (200, 201, 202):
            raise _error(r)
        task = await _poll(c, f"{BASE}/videos/{r.json()['id']}", 30 * 60)
        dest = _name(name, "video", "mp4")
        await _download(c, task["url"], dest)
    return _out({"path": str(dest.relative_to(Path.cwd())), "seconds": task.get("duration_seconds"),
                 "size": task.get("aspect_ratio"), "cost": _cost(task)})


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
async def ai_voice(text: str, voice: str = "Cherry", name: str | None = None) -> str:
    """Read text aloud (voice-over) and save a WAV into media/. Costs ¥3 per 10,000 characters; long text is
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
    Returns the saved path, length in seconds and cost."""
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
    with wave.open(str(dest), "wb") as w:
        w.setparams(params)
        for f in frames:
            w.writeframes(f)
    with wave.open(str(dest)) as w:
        seconds = round(w.getnframes() / w.getframerate(), 2)
    return _out({"path": str(dest.relative_to(Path.cwd())), "seconds": seconds, "pieces": len(parts),
                 "cost": f"¥{total:.3f}".rstrip("0").rstrip(".") if total else None})


@mcp.tool(structured_output=False)
async def ai_balance() -> str:
    """How much money is left on the usehooo account (CNY). Check it before a big batch of images or
    videos, and tell the user the estimated cost first."""
    async with httpx.AsyncClient() as c:
        r = await c.get(f"{BASE}/account", headers=_headers(), timeout=30)
    if r.status_code != 200:
        raise _error(r)
    a = r.json()
    return _out({"balance": a.get("balance"), "gift": a.get("gift_balance"), "paid": a.get("paid_balance"),
                 "frozen": a.get("frozen"), "prices": "image ¥0.03 (muse-image) / ¥0.10 (codex-image); "
                 "video ¥0.05 per second; voice ¥3 per 10,000 characters"})


if __name__ == "__main__":
    mcp.run()
