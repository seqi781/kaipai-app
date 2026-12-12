"""The gateway of hosted 开拍: signs people in and passes everything else on to their own 开拍.

    GET  /login, POST /login      sign in (form: name, password, next, lang)
    GET  /signup, POST /signup    make an account (when sign-ups are open)
    GET  /logout                  sign out
    GET  /privacy                 what is kept and how to have it deleted (GDPR)
    GET  /admin …                 the admin pages (lev/hosted/admin.py), for admins only
    GET  /start?ask=TEXT          from the website: sign up (or in) and land on the home page with TEXT in the box
    GET  /_kaipai/…               the gateway pages' own files (the video wall, the title font, the icon)
    GET  /api/hosted/status       {state: ready | starting | busy | error} of the user's 开拍, starting it when it
                                  isn't running (?retry=1 after an error); the waiting page polls it
    GET  /api/hosted/me           {name, admin} of who is signed in (the web app shows it with "Sign out"; 401 if nobody)
    GET  /healthz                 {ok, running}
    anything else (pages, /api/*, files with Range, event streams, the /ws websocket): passed on unchanged to the
    signed-in user's 开拍 (lev/hosted/runner.py). Not signed in: pages go to /login, the rest gets 401.
    A page asked for while their 开拍 isn't running yet gets a waiting page at once (it starts meanwhile, and the
    page goes on by itself when it's ready); signing in starts it already.

Abuse limits for open sign-ups: sign-ups per address per day, a cap on accounts, failed sign-ins per address.
Behind a reverse proxy on this computer (Caddy), the visitor's address is the last X-Forwarded-For entry.
"""

import asyncio
import contextlib
import time
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

import httpx
from fastapi import FastAPI, Request, WebSocket
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response, StreamingResponse
from starlette.background import BackgroundTask
from websockets.asyncio.client import connect as ws_connect
from websockets.exceptions import ConnectionClosed

from . import accounts, admin, pages, settings
from .runner import Busy, Pool, StartError

COOKIE = "kaipai_session"
HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailer", "trailers",
       "transfer-encoding", "upgrade", "host"}
LOCAL = {"127.0.0.1", "::1"}


class Limiter:
    """At most `n` events per key in `window` seconds (kept in memory)."""

    def __init__(self, n: int, window: float):
        self.n, self.window = n, window
        self.hits: dict[str, deque] = defaultdict(deque)

    def full(self, key: str) -> bool:
        q, now = self.hits[key], time.monotonic()
        while q and now - q[0] > self.window:
            q.popleft()
        return len(q) >= self.n

    def add(self, key: str) -> None:
        self.hits[key].append(time.monotonic())


def _addr(conn) -> str:
    host = conn.client.host if conn.client else ""
    fwd = conn.headers.get("x-forwarded-for")
    if host in LOCAL and fwd:
        return fwd.split(",")[-1].strip()
    return host


def _lang(request: Request, given: str = "") -> str:
    lang = given or request.query_params.get("lang", "") or request.cookies.get("kaipai_lang", "")
    if lang in ("zh", "en"):
        return lang
    return "zh" if "zh" in request.headers.get("accept-language", "").lower()[:12] else "en"


def _next(value: str) -> str:
    """Only a path on this site (never //elsewhere)."""
    if not value.startswith("/") or value.startswith("//") or value.startswith("/\\"):
        return "/"
    return value


def _same_origin(conn) -> bool:
    origin = conn.headers.get("origin")
    if not origin:
        return True
    return urlsplit(origin).netloc == conn.headers.get("host", "")


def _https(request: Request) -> bool:
    return request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"


async def _form(request: Request) -> dict[str, str]:
    raw = (await request.body())[:16384].decode("utf-8", "replace")
    return {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items()}


def create_app(pool: Pool, *, signup: bool = True, max_users: int = 200, signups_per_day: int = 3,
               keep_running: bool = False) -> FastAPI:
    """keep_running: leave users' 开拍 running when the gateway stops (containers; taken over on the next start).
    signup, max_users, signups_per_day: defaults; the site settings (settings.py) win when set."""
    proxy = httpx.AsyncClient(timeout=httpx.Timeout(10, read=None, write=None, pool=None), follow_redirects=False)
    sign_ups = Limiter(signups_per_day, 86400)
    fails = Limiter(20, 900)
    signup_default = signup

    def open_signup() -> bool:
        return settings.get("signup", signup_default)

    @contextlib.asynccontextmanager
    async def lifespan(_app):
        await pool.adopt()
        reaper = asyncio.create_task(pool.reap_forever())
        try:
            yield
        finally:
            reaper.cancel()
            await pool.close(stop=not keep_running)
            await proxy.aclose()

    app = FastAPI(title="开拍 hosted", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)

    starting: dict[str, asyncio.Task] = {}  # uid -> starting their 开拍 in the background

    def warm(uid: str) -> None:
        """Start the user's 开拍 in the background (signing in, the waiting page) unless it is already on its way."""
        t = starting.get(uid)
        if t is None or t.done():
            t = starting[uid] = asyncio.create_task(pool.get(uid))
            t.add_done_callback(lambda t: t.cancelled() or t.exception())  # an error is read by state(), not logged

    def ready(uid: str) -> bool:
        return uid in pool.live and pool.runner.alive(uid)

    def state(uid: str) -> str:
        if ready(uid):
            return "ready"
        t = starting.get(uid)
        if t is None or t.cancelled():
            return "stopped"
        if not t.done():
            return "starting"
        e = t.exception()
        return "stopped" if e is None else "busy" if isinstance(e, Busy) else "error"

    def signed_in(response: Response, request: Request, uid: str, lang: str = "") -> Response:
        warm(uid)  # their 开拍 starts while the browser follows the redirect
        response.set_cookie(COOKIE, accounts.login(uid), max_age=accounts.SESSION_DAYS * 86400, httponly=True,
                            samesite="lax", secure=_https(request), path="/")
        if lang in ("zh", "en"):  # the language they signed in with, for the gateway's next pages (waiting …)
            response.set_cookie("kaipai_lang", lang, max_age=365 * 86400, samesite="lax", secure=_https(request), path="/")
        return response

    # ---- sign in / up / out ----

    @app.get("/login")
    def login_page(request: Request, next: str = "/"):
        return HTMLResponse(pages.form("login", _lang(request), next_=_next(next), signup=open_signup()))

    @app.post("/login")
    async def login(request: Request):
        f = await _form(request)
        lang, nxt, name = _lang(request, f.get("lang", "")), _next(f.get("next", "/")), f.get("name", "")
        addr = _addr(request)
        if fails.full(addr):
            return HTMLResponse(pages.form("login", lang, error="too_many", name=name, next_=nxt, signup=open_signup()), 429)
        uid = accounts.verify(name, f.get("password", ""))
        if not uid:
            fails.add(addr)
            return HTMLResponse(pages.form("login", lang, error="bad_login", name=name, next_=nxt, signup=open_signup()), 401)
        return signed_in(RedirectResponse(nxt, 303), request, uid, lang)

    @app.get("/signup")
    def signup_page(request: Request, next: str = "/"):
        lang = _lang(request)
        if not open_signup():
            return HTMLResponse(pages.form("login", lang, error="signup_closed", next_=_next(next), signup=False))
        return HTMLResponse(pages.form("signup", lang, next_=_next(next)))

    @app.post("/signup")
    async def do_signup(request: Request):
        f = await _form(request)
        lang, nxt, name = _lang(request, f.get("lang", "")), _next(f.get("next", "/")), f.get("name", "")

        def again(error: str, status: int = 400):
            return HTMLResponse(pages.form("signup", lang, error=error, name=name, next_=nxt), status)

        if not open_signup():
            return HTMLResponse(pages.form("login", lang, error="signup_closed", next_=nxt, signup=False), 403)
        addr = _addr(request)
        sign_ups.n = settings.get("signups_per_day", signups_per_day)
        if sign_ups.full(addr):
            return again("too_many", 429)
        cap = settings.get("max_users", max_users)
        if cap and accounts.count() >= cap:
            return again("full", 403)
        if f.get("password", "") != f.get("password2", ""):
            return again("mismatch")
        try:
            uid = accounts.create(name, f.get("password", ""))
        except accounts.AccountError as e:
            return again(e.code if e.code in pages.TEXT[lang] else "bad_name")
        sign_ups.add(addr)
        return signed_in(RedirectResponse(nxt, 303), request, uid, lang)

    @app.get("/logout")
    def logout(request: Request):
        token = request.cookies.get(COOKIE)
        if token:
            accounts.logout(token)
        r = RedirectResponse(f"/login?lang={_lang(request)}", 303)
        r.delete_cookie(COOKIE, path="/")
        return r

    @app.get("/privacy")
    def privacy(request: Request):
        return HTMLResponse(pages.privacy(_lang(request)))

    @app.get("/api/hosted/me")
    def me(request: Request):
        uid = accounts.session_user(request.cookies.get(COOKIE))
        if not uid:
            return JSONResponse({"detail": "Sign in first."}, 401)
        return {"name": accounts.name_of(uid), "admin": accounts.is_admin(uid)}

    @app.get("/api/hosted/status")
    async def status(request: Request, retry: str = ""):
        uid = accounts.session_user(request.cookies.get(COOKIE))
        if not uid:
            return JSONResponse({"detail": "Sign in first."}, 401)
        now = state(uid)
        if now in ("stopped", "busy") or (now == "error" and retry):
            warm(uid)  # busy: try again for a place; error: only when asked
            now = state(uid) if now != "busy" else now
        return JSONResponse({"state": now}, headers={"Cache-Control": "no-store"})

    static = Path(__file__).parent / "static"
    own = {"favicon.svg": static / "favicon.svg",
           "qingke.woff2": Path(__file__).resolve().parents[2] / "web" / "public" / "fonts" / "zcool-qingke.woff2",
           **{f"wall/{p.name}": p for p in sorted((static / "wall").glob("*")) if p.suffix in (".mp4", ".jpg")}}

    @app.get("/_kaipai/{name:path}")
    def own_file(name: str):
        f = own.get(name)
        if not f or not f.is_file():
            return JSONResponse({"detail": "Not found"}, 404)
        return FileResponse(f, headers={"Cache-Control": "public, max-age=604800"})

    @app.get("/start")
    def start(request: Request, ask: str = ""):
        """The website's way in: what they typed there goes into the box on the home page."""
        lang = _lang(request)
        target = "/" + (f"?ask={quote(ask[:2000])}" if ask.strip() else "")
        if accounts.session_user(request.cookies.get(COOKIE)):
            return RedirectResponse(target, 303)
        return RedirectResponse(f"/{'signup' if open_signup() else 'login'}?next={quote(target)}&lang={lang}", 303)

    @app.get("/healthz")
    def healthz():
        return {"ok": True, "running": len(pool.live)}

    admin.mount(app, pool, cookie=COOKIE, form=_form, same_origin=_same_origin,
                defaults={"signup": signup, "max_users": max_users, "signups_per_day": signups_per_day,
                          "quota_mb": getattr(pool.runner, "quota_mb", 0),
                          "trial_cents": getattr(pool.runner, "trial_cents", 0)})

    # ---- everything else: the user's own 开拍 ----

    @app.api_route("/{path:path}", methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
    async def pass_on(request: Request, path: str):
        uid = accounts.session_user(request.cookies.get(COOKIE))
        lang = _lang(request)
        page = request.method == "GET" and "text/html" in request.headers.get("accept", "")
        if not uid:
            if page:
                target = request.url.path + (f"?{request.url.query}" if request.url.query else "")
                return RedirectResponse(f"/login?next={quote(_next(target), safe='/')}", 303)
            return JSONResponse({"detail": "Sign in first."}, 401)
        if request.method not in ("GET", "HEAD", "OPTIONS") and not _same_origin(request):
            return JSONResponse({"detail": "Cross-site request refused."}, 403)
        if page and not ready(uid):
            warm(uid)
            return HTMLResponse(pages.starting(lang), headers={"Cache-Control": "no-store"})
        try:
            inst = await pool.get(uid)
        except Busy:
            return HTMLResponse(pages.busy(lang), 503) if page else JSONResponse({"detail": "busy"}, 503)
        except StartError:
            return HTMLResponse(pages.error(lang), 502) if page else JSONResponse({"detail": "not started"}, 502)
        query = f"?{request.url.query}" if request.url.query else ""
        headers = [(k, v) for k, v in request.headers.items() if k.lower() not in HOP and k.lower() != "cookie"]
        cookies = "; ".join(f"{k}={v}" for k, v in request.cookies.items() if k != COOKIE)
        if cookies:
            headers.append(("cookie", cookies))
        has_body = request.method in ("POST", "PUT", "PATCH", "DELETE")
        upstream = None
        for attempt in (1, 2):  # it died (killed, out of memory): start it again; a body can only be sent once
            try:
                upstream = await proxy.send(proxy.build_request(
                    request.method, f"http://{inst.addr}/{path}{query}", headers=headers,
                    content=request.stream() if has_body else None), stream=True)
                break
            except httpx.HTTPError:
                await pool.stop(uid)
                if has_body or attempt == 2:
                    break
                try:
                    inst = await pool.get(uid)
                except (Busy, StartError):
                    break
        if upstream is None:
            return HTMLResponse(pages.error(lang), 502) if page else JSONResponse({"detail": "unreachable"}, 502)
        pool.touch(uid, +1)

        async def done():
            await upstream.aclose()
            pool.touch(uid, -1)

        out = [(k, v) for k, v in upstream.headers.multi_items() if k.lower() not in HOP]
        response = StreamingResponse(upstream.aiter_raw(), status_code=upstream.status_code, background=BackgroundTask(done))
        response.raw_headers = [(k.encode("latin-1"), v.encode("latin-1")) for k, v in out]
        return response

    @app.websocket("/{path:path}")
    async def pass_on_ws(ws: WebSocket, path: str):
        uid = accounts.session_user(ws.cookies.get(COOKIE))
        if not uid or not _same_origin(ws):
            await ws.close(code=4401)
            return
        try:
            inst = await pool.get(uid)
        except (Busy, StartError):
            await ws.close(code=1013)
            return
        url = f"ws://{inst.addr}/{path}" + (f"?{ws.url.query}" if ws.url.query else "")
        try:
            up = await ws_connect(url, max_size=None, ping_interval=None, open_timeout=30)
        except (OSError, ConnectionClosed, asyncio.TimeoutError):
            await ws.close(code=1011)
            return
        await ws.accept()
        pool.touch(uid, +1)

        async def to_upstream():
            while True:
                msg = await ws.receive()
                if msg["type"] == "websocket.disconnect":
                    return
                if msg.get("text") is not None:
                    await up.send(msg["text"])
                elif msg.get("bytes") is not None:
                    await up.send(msg["bytes"])

        async def to_browser():
            async for m in up:
                if isinstance(m, str):
                    await ws.send_text(m)
                else:
                    await ws.send_bytes(m)
                pool.touch(uid)

        tasks = [asyncio.create_task(to_upstream()), asyncio.create_task(to_browser())]
        try:
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for t in tasks:
                t.cancel()
            for t in tasks:
                with contextlib.suppress(BaseException):
                    await t
            await up.close()
            with contextlib.suppress(Exception):
                await ws.close()
            pool.touch(uid, -1)

    return app
