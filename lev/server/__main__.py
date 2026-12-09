"""python -m lev.server  /  lev-web"""

import argparse

import uvicorn

from . import create_app


def main() -> None:
    p = argparse.ArgumentParser(prog="lev-web", description="开拍 web UI")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8790)
    a = p.parse_args()
    # On stop (an update restarts the service) wait at most 3 s for open requests: the live agents stream
    # (/api/agents/live) never ends by itself while a page is open, and without a limit the old server waited for
    # it until systemd killed it 90 s later, with the page unreachable all that time.
    uvicorn.run(create_app(), host=a.host, port=a.port, timeout_graceful_shutdown=3)


if __name__ == "__main__":
    main()
