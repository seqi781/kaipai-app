"""Local voice-over (MCP server) for the market plugins "kokoro" and "piper": text to speech on this computer
with sherpa-onnx (Apache 2.0), no key, no internet after install, no cost.

Runs in the plugin's own virtualenv (sherpa-onnx, mcp), so it must not import 开拍 itself.
  server.py --engine kokoro|piper            serve the MCP tools (stdio)
  server.py --download kokoro|piper          fetch the voice models into ./models (install step)

kokoro: Kokoro-82M v1.1-zh (Apache 2.0): 100 Chinese voices + 3 English, Chinese and English in one sentence,
        about real time on a 4-core CPU, ~600 MB memory while loaded.
piper:  Piper voices zh_CN huayan + en_US lessac: very fast (10x real time), ~200 MB, plainer sound.
The model is loaded on the first request and unloaded after 5 idle minutes, so it doesn't hold memory.
"""

import argparse
import asyncio
import json
import os
import re
import sys
import tarfile
import time
import urllib.request
import wave
from pathlib import Path

BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models"
PACKS = {
    "kokoro": ["kokoro-multi-lang-v1_1"],
    "piper": ["vits-piper-zh_CN-huayan-medium", "vits-piper-en_US-lessac-medium"],
}
IDLE_UNLOAD = 300


def _models_dir() -> Path:
    # serving: the agent starts us in the project folder, so find the models next to this plugin's venv
    return Path(sys.prefix).parent / "models"


# ---------- install ----------

def download(engine: str) -> None:
    dest = _models_dir()
    dest.mkdir(exist_ok=True)
    for pack in PACKS[engine]:
        if (dest / pack).is_dir():
            print(f"{pack}: already here", flush=True)
            continue
        url = f"{BASE}/{pack}.tar.bz2"
        tmp = dest / f"{pack}.tar.bz2.part"
        print(f"Downloading {url}", flush=True)
        with urllib.request.urlopen(url, timeout=60) as r, open(tmp, "wb") as f:
            total, done, shown = int(r.headers.get("Content-Length") or 0), 0, 0
            while chunk := r.read(1 << 20):
                f.write(chunk)
                done += len(chunk)
                if total and done * 10 // total > shown:
                    shown = done * 10 // total
                    print(f"  {pack}: {shown * 10}% of {total >> 20} MB", flush=True)
        print(f"Unpacking {pack}", flush=True)
        with tarfile.open(tmp, "r:bz2") as t:
            t.extractall(dest, filter="data")
        tmp.unlink()
    print("Models ready", flush=True)


# ---------- engines ----------

class Engine:
    def __init__(self, engine: str):
        self.engine = engine
        self.tts: dict = {}  # model key -> sherpa_onnx.OfflineTts
        self.last = 0.0
        self.lock = asyncio.Lock()

    def _load(self, key: str):
        import sherpa_onnx

        d = _models_dir() / key
        threads = max(1, min(4, os.cpu_count() or 1))
        if self.engine == "kokoro":
            model = sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
                model=str(d / "model.onnx"), voices=str(d / "voices.bin"), tokens=str(d / "tokens.txt"),
                data_dir=str(d / "espeak-ng-data"), dict_dir=str(d / "dict"),
                lexicon=f"{d / 'lexicon-us-en.txt'},{d / 'lexicon-zh.txt'}"), num_threads=threads)
            fsts = ",".join(str(d / f) for f in ("date-zh.fst", "phone-zh.fst", "number-zh.fst"))
        else:
            onnx = next(d.glob("*.onnx"))
            model = sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=str(onnx), tokens=str(d / "tokens.txt"), data_dir=str(d / "espeak-ng-data")),
                num_threads=threads)
            fsts = ""
        return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=model, rule_fsts=fsts,
                                                                   max_num_sentences=1))

    def synth(self, key: str, text: str, sid: int, speed: float):
        if key not in self.tts:
            if not (_models_dir() / key).is_dir():
                raise RuntimeError(f"Voice model {key} is missing; reinstall the plugin.")
            self.tts[key] = self._load(key)
        return self.tts[key].generate(text, sid=sid, speed=speed)

    async def run(self, key: str, text: str, sid: int, speed: float):
        async with self.lock:  # one at a time: it uses all CPU cores
            audio = await asyncio.to_thread(self.synth, key, text, sid, speed)
            self.last = time.monotonic()
            asyncio.get_running_loop().call_later(IDLE_UNLOAD + 1, self._maybe_unload)
            return audio

    def _maybe_unload(self):
        if self.tts and not self.lock.locked() and time.monotonic() - self.last >= IDLE_UNLOAD:
            self.tts.clear()  # frees the memory until the next request
            _give_back_memory()


def _give_back_memory() -> None:
    """Hand the freed model memory back to the system; the C allocator keeps it otherwise, and the process stays."""
    import gc

    gc.collect()
    if sys.platform.startswith("linux"):
        try:
            import ctypes

            ctypes.CDLL("libc.so.6").malloc_trim(0)
        except (OSError, AttributeError):  # not glibc
            pass


def _save(name: str | None, default: str, samples, rate: int) -> Path:
    import numpy as np

    stem = re.sub(r"[^\w\-]+", "-", (name or "").strip(), flags=re.UNICODE).strip("-")[:60] or default
    media = Path.cwd() / "media"
    media.mkdir(exist_ok=True)
    p, i = media / f"{stem}.wav", 2
    while p.exists():
        p, i = media / f"{stem}-{i}.wav", i + 1
    pcm = (np.clip(np.asarray(samples, dtype=np.float32), -1, 1) * 32767).astype("<i2")
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())
    return p


def serve(engine: str) -> None:
    from mcp.server.mcpserver import MCPServer  # not lev's PluginServer: 开拍 isn't in this plugin's virtualenv
    from mcp.server.mcpserver.exceptions import ToolError

    if hasattr(os, "nice"):
        os.nice(10)  # the web page and the terminal come first
    eng = Engine(engine)
    mcp = MCPServer(engine)

    async def speak(key: str, text: str, sid: int, speed: float, name: str | None, default: str) -> str:
        text = (text or "").strip()
        if not text:
            raise ToolError("No text to read.")
        if not 0.5 <= speed <= 2.0:
            raise ToolError("speed must be 0.5 to 2.0")
        t0 = time.monotonic()
        try:
            audio = await eng.run(key, text, sid, speed)
        except Exception as e:  # noqa: BLE001
            raise ToolError(f"{type(e).__name__}: {e}") from None
        if not len(audio.samples):
            raise ToolError("The voice produced no sound for this text (unsupported characters?).")
        p = _save(name, default, audio.samples, audio.sample_rate)
        return json.dumps({"path": str(p.relative_to(Path.cwd())), "seconds": round(len(audio.samples) / audio.sample_rate, 2),
                           "took_seconds": round(time.monotonic() - t0, 1), "cost": "free (on this computer)"},
                          ensure_ascii=False)

    if engine == "kokoro":
        @mcp.tool(structured_output=False)
        async def kokoro_speak(text: str, voice: int = 50, speed: float = 1.0, name: str | None = None) -> str:
            """Voice-over on this computer with Kokoro (free, no key, nothing leaves the computer); saves a WAV
            into media/. Reads Chinese, English, and both mixed in one sentence. Takes about as long as the
            audio itself (the first call also loads the model, ~15 s), so split long scripts into a few calls.
            voice: a number. 3-57 are Chinese female voices, 58-102 Chinese male voices, 0-2 English female
            voices (0 American, 1 American, 2 British). Good starting points: 50 (warm female), 10 (bright
            female), 80 (steady male), 95 (deep male); try a couple and let the user choose.
            speed: 0.5-2.0 (1 = normal). name: a short file name without extension.
            Returns the saved path and the length in seconds."""
            if not 0 <= voice <= 102:
                raise ToolError("voice must be 0 to 102")
            return await speak(PACKS["kokoro"][0], text, voice, speed, name, "kokoro-voice")
    else:
        @mcp.tool(structured_output=False)
        async def piper_speak(text: str, language: str = "zh", speed: float = 1.0, name: str | None = None) -> str:
            """Voice-over on this computer with Piper (free, no key, very fast: about 10x faster than real
            time); saves a WAV into media/. One plain voice per language: language "zh" (Chinese female,
            Mandarin; it cannot read English words) or "en" (American English male). For mixed Chinese and
            English, or a choice of voices, use another voice tool if there is one.
            speed: 0.5-2.0 (1 = normal). name: a short file name without extension.
            Returns the saved path and the length in seconds."""
            packs = {"zh": PACKS["piper"][0], "en": PACKS["piper"][1]}
            if language not in packs:
                raise ToolError('language must be "zh" or "en"')
            return await speak(packs[language], text, 0, speed, name, f"piper-{language}")

    mcp.run()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", choices=list(PACKS))
    ap.add_argument("--download", choices=list(PACKS))
    a = ap.parse_args()
    if a.download:
        download(a.download)
    elif a.engine:
        serve(a.engine)
    else:
        ap.error("--engine or --download")
