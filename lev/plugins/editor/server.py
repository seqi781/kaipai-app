"""Editing plugin (MCP server), built on FFmpeg."""

import json
import subprocess
from pathlib import Path

from lev.tool_errors import PluginServer
from mcp.types import ToolAnnotations

from lev import machine

READ = ToolAnnotations(readOnlyHint=True)  # changes nothing: both cores run such calls side by side
mcp = PluginServer("editor")


def _run(cmd: list[str]) -> str:
    r = subprocess.run(machine.cmd(cmd), capture_output=True, text=True, encoding="utf-8", errors="replace")  # low priority
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])
    return r.stdout


@mcp.tool(annotations=READ)
def probe(path: str) -> str:
    """Get video info: duration, resolution, frame rate, audio tracks."""
    out = _run(["ffprobe", "-v", "error", "-print_format", "json",
                "-show_format", "-show_streams", path])
    info = json.loads(out)
    result = {"duration_s": float(info["format"].get("duration", 0)), "streams": []}
    for s in info["streams"]:
        item = {"type": s["codec_type"], "codec": s.get("codec_name")}
        if s["codec_type"] == "video":
            item.update(width=s.get("width"), height=s.get("height"), fps=s.get("r_frame_rate"))
        result["streams"].append(item)
    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def trim(input: str, output: str, start: float = 0, end: float | None = None) -> str:
    """Trim a video, keeping [start, end] seconds (omit end to keep until the end).
    Re-encodes for frame-accurate cuts (with the encoder that suits this machine).
    Overwrites output if it exists."""
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", input, "-ss", str(start)]
    if end is not None:
        cmd += ["-to", str(end)]
    p = machine.profile()
    cmd += [*(p["h264"] or ["-c:v", "libx264"]), "-c:a", "aac", output]
    _run(cmd)
    return f"Wrote {output} ({start}s -> {end if end is not None else 'end'})"


if __name__ == "__main__":
    mcp.run()
