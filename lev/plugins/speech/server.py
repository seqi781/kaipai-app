"""Speech plugin (MCP server): what people say in the footage, and when. lev/transcript.py does the work
(faster-whisper on this computer); results are kept in .lev/transcripts/ and drive "captions": "auto" in the cut.
The project folder is the working directory (开拍 starts the agent there).
"""

import asyncio
from pathlib import Path

from lev.tool_errors import PluginServer
from mcp.server.mcpserver.exceptions import ToolError

from lev import cut as cutlib
from lev import transcript

mcp = PluginServer("speech")


def _file(file: str) -> tuple[str, Path, dict]:
    workdir = Path.cwd()
    m = cutlib._media(workdir, file)  # noqa: SLF001  同剪辑单：只认 media/ 里的文件
    if not m:
        raise ToolError(f"{file!r} is not a file in media/.")
    rel, path = m
    return rel, path, cutlib._source(workdir, rel, path)  # noqa: SLF001


@mcp.tool(structured_output=False)
async def transcribe(file: str, language: str | None = None, hint: str | None = None) -> str:
    """What people say in a video or audio file in media/, and when: one line per sentence with its start and end
    (seconds in the file). It runs on this computer, free, at roughly a quarter of the file's length (the very first
    time it also downloads the speech model, about 0.5 GB, a few minutes). Results are kept: asking again is instant.
    Use it before cutting footage where people talk (pick moments by what is said, trim to sentences) and for
    voice-overs. For subtitles put "captions": "auto" in the cut: they follow these words and stay in sync when you
    re-cut.
    The model mishears some words (names, terms, similar-sounding Chinese characters): read the result against what
    you know (the script, the topic, names the user gave) and fix them with transcript_fix before making subtitles.
    language: "zh", "en" … if you know it (default: detected from the sound).
    hint: names, places, special words, or the script if you know it (e.g. the voice-over text you generated), to
    help the model hear them right; giving a new hint transcribes the file again."""
    rel, path, info = _file(file)
    if not info.get("audio"):
        raise ToolError(f"{rel} has no sound.")
    workdir = Path.cwd()
    try:
        t = await asyncio.to_thread(transcript.transcribe, workdir, rel, path, info.get("duration_s"), language, hint)
    except transcript.TranscriptError as e:
        raise ToolError(str(e)) from None
    return transcript.summary(workdir, t)


@mcp.tool(structured_output=False)
async def transcript_fix(file: str, replace: dict[str, str] | None = None, script: str | None = None) -> str:
    """Correct misheard words in a file's transcript: {"wrong": "right", …}, e.g. {"嘴城": "罪城", "一把墙": "一把枪"}.
    Every occurrence is replaced and the timing follows the words; subtitles from "captions": "auto" use the
    corrected text (re-render the cut to see it). Transcribing the file again with a new hint drops the fixes.
    script: the text that was actually spoken, when you have it (a voice-over made from your script): the transcript
    is aligned to it, so every word and punctuation mark comes from the script and the timing from the audio
    (subtitles break at the script's punctuation). One call instead of finding each misheard word; replace still
    works on top of it. Returns the corrected transcript."""
    rel, path, _ = _file(file)
    workdir = Path.cwd()
    if not replace and not str(script or "").strip():
        raise ToolError("Give replace ({\"wrong\": \"right\"}) or script (the text that was spoken).")
    try:
        t, n = transcript.fix(workdir, rel, path, replace, script)
    except transcript.TranscriptError as e:
        raise ToolError(str(e)) from None
    if not n:
        if str(script or "").strip() and not replace:
            return "The transcript already matches the script.\n" + transcript.summary(workdir, t)
        raise ToolError("None of these words are in the transcript; copy them exactly as transcribe wrote them.")
    return (f"{n} {'line(s) aligned to the script / words replaced' if script else 'replaced'}.\n"
            + transcript.summary(workdir, t))


if __name__ == "__main__":
    mcp.run()
