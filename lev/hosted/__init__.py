"""Hosted 开拍: many people use one server through the web, nothing to install (lev hosted).

How it is put together (the kernel is unchanged: every 开拍 file lives under LEV_HOME):

    browser ──► gateway (lev/hosted/gateway.py: sign in, sign up, sign out)
                   │  signed in: every request, page, file and websocket goes on, as it is, to
                   ▼
                that user's own 开拍 (lev-web with LEV_HOME=<hosted home>/users/<id>, LEV_HOSTED=1),
                started on their first visit, stopped when idle (lev/hosted/runner.py)

    <hosted home> = LEV_HOSTED_HOME, else ~/lev-hosted:
        accounts.json, sessions.json   accounts and sign-ins (lev/hosted/accounts.py), mode 600
        users/<id>/                    one user's 开拍 home: projects, settings, memory, tasks ...

This module is what lev-web itself needs: with LEV_HOSTED=1 it refuses what belongs to the server's owner,
not to one of its users (updating the service, setting up software on the computer, installing plugins).
"""

import os
import re

ON = os.environ.get("LEV_HOSTED") == "1"

# (method, path) a hosted user's 开拍 refuses
BLOCKED = [
    ("POST", re.compile(r"/api/update")),
    ("POST", re.compile(r"/api/system/apply")),
    ("POST", re.compile(r"/api/plugins/[^/]+/install")),
    ("DELETE", re.compile(r"/api/plugins/[^/]+")),
]


class Guard:
    """ASGI middleware for lev-web in hosted mode (plain ASGI: it must not buffer uploads or event streams)."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            from starlette.responses import JSONResponse

            method, path = scope["method"], scope["path"]
            if method == "GET" and path == "/api/update/check":  # the server's owner updates it, not its users
                await JSONResponse({"available": False, "hosted": True})(scope, receive, send)
                return
            if any(method == m and p.fullmatch(path) for m, p in BLOCKED):
                await JSONResponse({"detail": "Not available on hosted 开拍.", "hosted": True},
                                   status_code=403)(scope, receive, send)
                return
        await self.app(scope, receive, send)
