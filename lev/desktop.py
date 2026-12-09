"""The desktop build's entry points (deploy/desktop/build.py makes the folder; the launchers call these).

Kaipai/
  python/      Python runtime with 开拍 (compiled) and its libraries
  ffmpeg/      ffmpeg, ffprobe
  web/         the web page (built)
  Kaipai …     double-click: starts 开拍 on this computer and opens it in the browser   → web()
  lev …        the command line                                                        → cli()
"""

import os
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(sys.prefix).parent  # python/ is the runtime's prefix
PORT = 8790


def _setup() -> None:
    """Our ffmpeg first on PATH, our web page, Claude Code's own copy that ships with the SDK."""
    ff = ROOT / "ffmpeg"
    if ff.is_dir():
        os.environ["PATH"] = str(ff) + os.pathsep + os.environ.get("PATH", "")
    web = ROOT / "web"
    if (web / "index.html").is_file():
        os.environ.setdefault("LEV_WEB_DIST", str(web))


def _ours(port: int) -> bool:
    """Is 开拍 already answering on this port (opened twice)?"""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=2) as r:
            return r.status == 200 and b"changelog_id" in r.read()
    except OSError:
        return False


def _free(port: int) -> bool:
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def _open_when_ready(url: str) -> None:
    for _ in range(240):
        try:
            urllib.request.urlopen(url + "api/version", timeout=2).close()
            break
        except OSError:
            time.sleep(0.5)
    webbrowser.open(url)


def web() -> None:
    """Start 开拍 on this computer (only this computer can open it) and open it in the browser."""
    import argparse

    p = argparse.ArgumentParser(prog="Kaipai", description="开拍 (Kaipai)")
    p.add_argument("--port", type=int, default=PORT)
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args(sys.argv[1:])
    _setup()
    port = a.port
    if _ours(port):  # already running: just open it again
        print(f"开拍 is already running: http://127.0.0.1:{port}/")
        if not a.no_browser:
            webbrowser.open(f"http://127.0.0.1:{port}/")
        return
    if not _free(port):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
    os.environ["KAIPAI_PORT"] = str(port)  # the npm launcher restarts an update on the same port (server/update.py)
    url = f"http://127.0.0.1:{port}/"
    print(f"开拍 (Kaipai): {url}\nClose this window to stop it.", flush=True)
    if not a.no_browser:
        threading.Thread(target=_open_when_ready, args=(url,), daemon=True).start()
    import uvicorn

    from .server import create_app
    uvicorn.run(create_app(), host="127.0.0.1", port=port, log_level="warning")


def cli() -> None:
    """The `lev` command line, with our ffmpeg."""
    _setup()
    from .cli import main
    main()


main = web


if __name__ == "__main__":  # python -m lev.desktop (the npm launcher)
    web()
