"""The admin pages of a hosted 开拍 (/admin), for accounts marked admin (lev hosted user admin NAME).

    GET  /admin                      overview, users, site settings, ideas put up for everyone (one page)
    POST /admin/user                 {action, name, password?}  disable / enable / admin / unadmin / password /
                                     stop (their 开拍, to free memory) / remove (with their projects)
    POST /admin/settings             {signup, max_users, signups_per_day, quota_gb, trial_usd}
    POST /admin/ideas                {action, workflow | name | id}  publish (one of the admin's own workflows) /
                                     unpublish / hide / unhide
    POST /admin/ideas/upload         the body is a shared idea file (.kaipai-idea.zip)

Pages are rendered here (no build step), forms post back and redirect with a message. Others get 404.
"""

import asyncio
import json
import shutil
import tempfile
import time
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote

from fastapi import Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

from . import accounts, quota, settings, site

MAX_UPLOAD = 400 << 20

TEXT = {
    "zh": {
        "title": "管理后台", "back": "回到开拍", "overview": "概况", "users": "用户", "settings": "网站设置",
        "ideas": "上线的玩法",
        "n_users": "用户", "today": "今天注册", "running": "正在用", "memory": "服务器内存", "disk": "服务器硬盘",
        "free": "可用 {x}",
        "name": "用户名", "created": "注册", "last": "最近登录", "used": "已用空间", "state": "状态",
        "actions": "操作", "online": "在线", "offline": "—", "admin_tag": "管理员", "disabled_tag": "已停用",
        "you": "你", "never": "没登录过",
        "disable": "停用", "enable": "恢复", "make_admin": "设为管理员", "unadmin": "取消管理员",
        "stop": "让他下线", "remove": "删除", "new_password": "新密码", "set_password": "重设密码",
        "confirm_remove": "删除账户「{name}」和他的全部项目？删了找不回来。",
        "signup": "开放注册", "max_users": "最多多少个账户（0 = 不限）", "per_day": "每个地址每天能注册几个",
        "quota": "每人存储空间（GB，0 = 不限；各人下次启动时生效）", "save": "保存",
        "trial": "每人试用额度（美元，花在共用 Key 上；0 = 不限；管理员不限；各人下次启动时生效）",
        "put_up": "已上线", "none_up": "还没有上线的玩法。", "with_sample": "有示例成片", "no_sample": "没有示例成片",
        "unpublish": "下线", "confirm_unpublish": "下线「{name}」？已经收下的人，工作流还在。",
        "from_mine": "从我的工作流上线", "no_workflows": "你还没有存下的工作流：先在开拍里做好一个、存成工作流（设好示例成片更好），再回来上线。",
        "publish": "上线（同名的会更新）", "upload": "上传玩法包（.kaipai-idea.zip）", "uploading": "正在上传…",
        "builtin": "自带和插件的玩法", "hide": "隐藏", "unhide": "恢复", "hidden": "已隐藏",
        "builtin_note": "隐藏后，所有用户的玩法页都看不到它。",
        "builtin_failed": "没能读到玩法列表（你的开拍没启动起来），刷新再试。",
        "ok_user": "已处理：{x}", "ok_settings": "设置已保存。", "ok_publish": "已上线：{x}",
        "ok_unpublish": "已下线：{x}", "ok_hide": "已隐藏：{x}", "ok_unhide": "已恢复：{x}",
        "err": "没做成：{x}", "err_self": "不能对自己这么做（免得没人能管理）。", "err_number": "要填 0 或正整数。",
        "err_big": "文件太大（最多 400 MB）。",
    },
    "en": {
        "title": "Admin", "back": "Back to Kaipai", "overview": "Overview", "users": "Users", "settings": "Site settings",
        "ideas": "Ideas for everyone",
        "n_users": "Users", "today": "Signed up today", "running": "In use now", "memory": "Server memory",
        "disk": "Server disk", "free": "{x} free",
        "name": "Name", "created": "Signed up", "last": "Last sign-in", "used": "Storage", "state": "State",
        "actions": "Actions", "online": "online", "offline": "—", "admin_tag": "admin", "disabled_tag": "disabled",
        "you": "you", "never": "never",
        "disable": "Disable", "enable": "Enable", "make_admin": "Make admin", "unadmin": "Remove admin",
        "stop": "Sign out of 开拍 now", "remove": "Delete", "new_password": "New password",
        "set_password": "Reset password",
        "confirm_remove": "Delete the account “{name}” and all their projects? This can't be undone.",
        "signup": "Open sign-ups", "max_users": "Most accounts (0 = no cap)", "per_day": "Sign-ups per address per day",
        "quota": "Storage per user (GB, 0 = no cap; applies when each user's 开拍 next starts)", "save": "Save",
        "trial": "Trial allowance per user (dollars, spent on the shared keys; 0 = no limit; admins have none; "
                 "applies when each user's 开拍 next starts)",
        "put_up": "Put up", "none_up": "Nothing is put up yet.", "with_sample": "with an example video",
        "no_sample": "no example video",
        "unpublish": "Take down", "confirm_unpublish": "Take down “{name}”? Workflows people kept from it stay theirs.",
        "from_mine": "Put up one of my workflows", "no_workflows": "You have no saved workflows yet: make one in 开拍 and "
        "save it as a workflow (ideally with an example video), then come back.",
        "publish": "Put up (one with the same name is updated)", "upload": "Upload a shared idea (.kaipai-idea.zip)",
        "uploading": "Uploading…",
        "builtin": "Built-in and plugin ideas", "hide": "Hide", "unhide": "Show", "hidden": "Hidden",
        "builtin_note": "A hidden idea no longer shows on anyone's Ideas page.",
        "builtin_failed": "Couldn't read the ideas (your 开拍 didn't start); reload to try again.",
        "ok_user": "Done: {x}", "ok_settings": "Settings saved.", "ok_publish": "Put up: {x}",
        "ok_unpublish": "Taken down: {x}", "ok_hide": "Hidden: {x}", "ok_unhide": "Shown again: {x}",
        "err": "Didn't work: {x}", "err_self": "Not on yourself (someone has to be able to manage the site).",
        "err_number": "A whole number, 0 or more.", "err_big": "The file is too big (400 MB at most).",
    },
}

STYLE = """
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",
sans-serif;background:#f6f6f4;color:#1d1d1b;font-size:14px}
.wrap{max-width:1100px;margin:0 auto;padding:28px 20px 60px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:18px}
h1{font-size:24px;margin:0}h2{font-size:17px;margin:0 0 14px}h3{font-size:14px;margin:18px 0 8px;color:#6b6b66}
nav a{margin-left:16px;color:#6b6b66}
section{background:#fff;border-radius:14px;padding:20px 22px;margin-bottom:16px;box-shadow:0 1px 12px rgba(0,0,0,.04)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.stat{background:#f6f6f4;border-radius:10px;padding:12px 14px}.stat b{display:block;font-size:22px;margin-top:4px}
.dim{color:#8a8a84}.small{font-size:12px}
table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:9px 8px;border-bottom:1px solid #eee;
vertical-align:middle}th{font-weight:500;color:#8a8a84;font-size:12px}
.tag{display:inline-block;font-size:11px;padding:1px 7px;border-radius:9px;background:#eef0ff;color:#3340a8;margin-left:6px}
.tag.off{background:#fdecea;color:#a12a1f}.tag.on{background:#e7f6ec;color:#1d7a3e}
form.inline{display:inline}button,.btn{font-size:13px;padding:6px 11px;border:1px solid #ddd;border-radius:8px;
background:#fff;color:#1d1d1b;cursor:pointer;margin:2px 4px 2px 0;white-space:nowrap}.idea>form{flex-shrink:0}button.solid{background:#1d1d1b;color:#fff;border-color:#1d1d1b}
button.danger{color:#a12a1f;border-color:#f1c4be}
input,select{font-size:14px;padding:7px 10px;border:1px solid #ddd;border-radius:8px;background:#fff}
input.pw{width:120px}
.field{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:8px 0;border-bottom:1px solid #f0f0ee}
.field input[type=number]{width:110px}
.msg{border-radius:10px;padding:10px 14px;margin-bottom:16px;background:#e7f6ec;color:#1d7a3e}
.msg.err{background:#fdecea;color:#a12a1f}
.idea{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid #f0f0ee}
.idea p{margin:3px 0 0}.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
details summary{cursor:pointer;color:#6b6b66}
"""


def _lang(request: Request, given: str = "") -> str:
    lang = given or request.query_params.get("lang", "") or request.cookies.get("kaipai_lang", "")
    if lang in ("zh", "en"):
        return lang
    return "zh" if "zh" in request.headers.get("accept-language", "").lower()[:12] else "en"


def _size(n: int | float | None) -> str:
    if n is None:
        return "?"
    n = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.0f} {unit}" if unit in ("B", "KB", "MB") else f"{n:.1f} {unit}"
        n /= 1024
    return ""


def _when(iso: str | None) -> str:
    if not iso:
        return ""
    try:
        return datetime.fromisoformat(iso).astimezone().strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return iso


def _memory() -> tuple[int, int] | None:
    """(total, available) bytes of this server."""
    try:
        info = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines() if ":" in line)
        return int(info["MemTotal"].split()[0]) * 1024, int(info["MemAvailable"].split()[0]) * 1024
    except (OSError, KeyError, ValueError):
        return None


_used: dict[str, tuple[float, int]] = {}  # uid -> (when, bytes): walking every home on each visit is slow


def _used_by(uid: str) -> int:
    hit = _used.get(uid)
    if hit and time.monotonic() - hit[0] < 300:
        return hit[1]
    n = quota._walk(str(accounts.home_of(uid)), set())  # noqa: SLF001
    _used[uid] = (time.monotonic(), n)
    return n


def _form_post(action: str, fields: dict, label: str, lang: str, cls: str = "", confirm: str = "") -> str:
    hidden = "".join(f'<input type="hidden" name="{k}" value="{escape(str(v))}">' for k, v in fields.items())
    ask = f' onsubmit="return confirm({escape(repr(confirm))})"' if confirm else ""
    return (f'<form class="inline" method="post" action="{action}"{ask}><input type="hidden" name="lang" value="{lang}">'
            f'{hidden}<button class="{cls}">{escape(label)}</button></form>')


def page(lang: str, me: str, pool, defaults: dict, builtin: list[dict] | None, msg: str = "", err: bool = False) -> str:
    t = TEXT[lang]
    users = accounts.users()
    today = datetime.now(timezone.utc).date().isoformat()
    mem = _memory()
    disk = shutil.disk_usage(accounts.HOME)
    stats = [
        (t["n_users"], str(len(users)), ""),
        (t["today"], str(sum(1 for r in users.values() if str(r.get("created", "")).startswith(today))), ""),
        (t["running"], f"{len(pool.live)} / {pool.max_running}", ""),
        (t["memory"], _size(mem[0] - mem[1]) + " / " + _size(mem[0]) if mem else "?",
         t["free"].format(x=_size(mem[1])) if mem else ""),
        (t["disk"], _size(disk.used) + " / " + _size(disk.total), t["free"].format(x=_size(disk.free))),
    ]
    overview = "".join(f'<div class="stat"><span class="dim small">{escape(a)}</span><b>{escape(b)}</b>'
                       f'<span class="dim small">{escape(c)}</span></div>' for a, b, c in stats)

    rows = []
    for uid, r in sorted(users.items(), key=lambda kv: kv[1].get("created", ""), reverse=True):
        name = r.get("name", "?")
        self_ = uid == me
        tags = ((f'<span class="tag">{t["admin_tag"]}</span>' if r.get("admin") else "")
                + (f'<span class="tag off">{t["disabled_tag"]}</span>' if r.get("disabled") else "")
                + (f'<span class="tag on">{t["you"]}</span>' if self_ else ""))
        acts = []
        if not self_:
            acts.append(_form_post("/admin/user", {"action": "enable" if r.get("disabled") else "disable", "name": name},
                                   t["enable"] if r.get("disabled") else t["disable"], lang))
            acts.append(_form_post("/admin/user", {"action": "unadmin" if r.get("admin") else "admin", "name": name},
                                   t["unadmin"] if r.get("admin") else t["make_admin"], lang))
        if uid in pool.live:
            acts.append(_form_post("/admin/user", {"action": "stop", "name": name}, t["stop"], lang))
        acts.append(f'<details class="inline"><summary>{t["set_password"]}</summary>'
                    f'<form method="post" action="/admin/user"><input type="hidden" name="lang" value="{lang}">'
                    f'<input type="hidden" name="action" value="password"><input type="hidden" name="name" '
                    f'value="{escape(name)}"><input class="pw" name="password" type="password" minlength="8" required '
                    f'placeholder="{t["new_password"]}" autocomplete="new-password"><button>{t["save"]}</button></form></details>')
        if not self_:
            acts.append(_form_post("/admin/user", {"action": "remove", "name": name}, t["remove"], lang, "danger",
                                   t["confirm_remove"].format(name=name)))
        rows.append(f'<tr><td><b>{escape(name)}</b>{tags}</td><td class="dim">{_when(r.get("created"))}</td>'
                    f'<td class="dim">{_when(r.get("last_login")) or t["never"]}</td><td>{_size(_used_by(uid))}</td>'
                    f'<td>{t["online"] if uid in pool.live else t["offline"]}</td><td>{"".join(acts)}</td></tr>')
    table = (f'<table><tr><th>{t["name"]}</th><th>{t["created"]}</th><th>{t["last"]}</th><th>{t["used"]}</th>'
             f'<th>{t["state"]}</th><th>{t["actions"]}</th></tr>{"".join(rows)}</table>')

    s = {**defaults, **settings.read()}
    quota_gb = s.get("quota_mb", 0) / 1024
    form = (f'<form method="post" action="/admin/settings"><input type="hidden" name="lang" value="{lang}">'
            f'<div class="field"><label for="su">{t["signup"]}</label><input id="su" type="checkbox" name="signup" '
            f'value="on"{" checked" if s.get("signup") else ""}></div>'
            f'<div class="field"><label for="mu">{t["max_users"]}</label><input id="mu" type="number" min="0" '
            f'name="max_users" value="{int(s.get("max_users", 0))}"></div>'
            f'<div class="field"><label for="pd">{t["per_day"]}</label><input id="pd" type="number" min="0" '
            f'name="signups_per_day" value="{int(s.get("signups_per_day", 0))}"></div>'
            f'<div class="field"><label for="qg">{t["quota"]}</label><input id="qg" type="number" min="0" step="0.5" '
            f'name="quota_gb" value="{quota_gb:g}"></div>'
            f'<div class="field"><label for="tr">{t["trial"]}</label><input id="tr" type="number" min="0" step="0.5" '
            f'name="trial_usd" value="{s.get("trial_cents", 0) / 100:g}"></div><p><button class="solid">{t["save"]}</button></p></form>')

    packs = site.packs()
    up = "".join(
        f'<div class="idea"><div><b>{escape(_name(i, lang))}</b> <span class="dim small">{escape(i["id"])} · '
        f'{t["with_sample"] if i.get("sample_file") else t["no_sample"]}</span>'
        f'<p class="dim">{escape(_about(i, lang))}</p></div>'
        + _form_post("/admin/ideas", {"action": "unpublish", "name": i["id"]}, t["unpublish"], lang, "danger",
                     t["confirm_unpublish"].format(name=_name(i, lang))) + "</div>"
        for i in packs) or f'<p class="dim">{t["none_up"]}</p>'
    mine = site.workflows_of(me)
    publish = (f'<form class="row" method="post" action="/admin/ideas"><input type="hidden" name="lang" value="{lang}">'
               f'<input type="hidden" name="action" value="publish"><select name="workflow">'
               + "".join(f'<option>{escape(w)}</option>' for w in mine)
               + f'</select><button class="solid">{t["publish"]}</button></form>') if mine else \
        f'<p class="dim">{t["no_workflows"]}</p>'
    upload = (f'<div class="row"><input id="pack" type="file" accept=".zip"><span id="upmsg" class="dim small"></span></div>'
              f'<script>document.getElementById("pack").onchange=async e=>{{const f=e.target.files[0];if(!f)return;'
              f'document.getElementById("upmsg").textContent={json.dumps(t["uploading"])};'
              f'const r=await fetch("/admin/ideas/upload?lang={lang}",{{method:"POST",body:f,'
              f'headers:{{"Content-Type":"application/octet-stream"}}}});const j=await r.json().catch(()=>({{}}));'
              f'location.href="/admin?lang={lang}&"+(r.ok?"msg=":"err=")+encodeURIComponent(j.message||r.status)+"#ideas"}}'
              f'</script>')
    hidden = site.hidden()
    if builtin is None:
        others = f'<p class="dim">{t["builtin_failed"]}</p>'
    else:
        others = "".join(
            f'<div class="idea"><div><b>{escape(_name(i, lang))}</b> <span class="dim small">{escape(i["id"])}'
            + (f' · {escape(i["plugin"])}' if i.get("plugin") else "") + f'</span>'
            f'<p class="dim">{escape(_about(i, lang))}</p></div>'
            + _form_post("/admin/ideas", {"action": "hide", "id": i["id"]}, t["hide"], lang) + "</div>"
            for i in builtin if i.get("source") in ("builtin", "plugin"))
    others += "".join(
        f'<div class="idea"><div><b>{escape(x)}</b> <span class="tag off">{t["hidden"]}</span></div>'
        + _form_post("/admin/ideas", {"action": "unhide", "id": x}, t["unhide"], lang) + "</div>" for x in hidden)

    note = f'<div class="msg{" err" if err else ""}">{escape(msg)}</div>' if msg else ""
    other = "en" if lang == "zh" else "zh"
    body = (f'<div class="wrap"><header><h1>{t["title"]}</h1><nav><a href="#users">{t["users"]}</a>'
            f'<a href="#settings">{t["settings"]}</a><a href="#ideas">{t["ideas"]}</a>'
            f'<a href="/admin?lang={other}">{"English" if lang == "zh" else "中文"}</a><a href="/">{t["back"]}</a></nav>'
            f'</header>{note}'
            f'<section><h2>{t["overview"]}</h2><div class="stats">{overview}</div></section>'
            f'<section id="users"><h2>{t["users"]}</h2>{table}</section>'
            f'<section id="settings"><h2>{t["settings"]}</h2>{form}</section>'
            f'<section id="ideas"><h2>{t["ideas"]}</h2><h3>{t["put_up"]}</h3>{up}<h3>{t["from_mine"]}</h3>{publish}'
            f'<h3>{t["upload"]}</h3>{upload}<h3>{t["builtin"]}</h3><p class="dim small">{t["builtin_note"]}</p>'
            f'{others}</section></div>')
    return (f'<!doctype html><html lang="{"zh-CN" if lang == "zh" else "en"}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{t["title"]} · 开拍</title>'
            f'<style>{STYLE}</style></head><body>{body}</body></html>')


def _name(i: dict, lang: str) -> str:
    return str(((i.get("i18n") or {}).get(lang) or {}).get("name") or i.get("id", ""))


def _about(i: dict, lang: str) -> str:
    return str(((i.get("i18n") or {}).get(lang) or {}).get("about") or "")


def mount(app, pool, *, cookie: str, form, same_origin, defaults: dict) -> None:
    """Add the admin routes (before the catch-all that passes everything else to the user's 开拍).
    defaults: {signup, max_users, signups_per_day, quota_mb} from `lev hosted serve`."""

    def admin_of(request: Request) -> str | None:
        uid = accounts.session_user(request.cookies.get(cookie))
        return uid if accounts.is_admin(uid) else None

    def back(lang: str, key: str, x: str = "", where: str = "", err: bool = False) -> RedirectResponse:
        text = TEXT[lang][key].format(x=x)
        return RedirectResponse(f"/admin?lang={lang}&{'err' if err else 'msg'}={quote(text)}{where}", 303)

    def failed(lang: str, x: str, where: str) -> RedirectResponse:
        return back(lang, "err", x, where, err=True)

    async def builtin_ideas(uid: str) -> list[dict] | None:
        """What users see on the Ideas page, from the admin's own 开拍 (it knows the plugins installed)."""
        try:
            inst = await pool.get(uid)
            r = await pool.client.get(f"http://{inst.addr}/api/ideas", timeout=15)
            return r.json().get("ideas", []) if r.status_code == 200 else None
        except Exception:  # noqa: BLE001
            return None

    @app.get("/admin")
    async def admin_page(request: Request):
        uid = admin_of(request)
        if not uid:
            return JSONResponse({"detail": "Not found"}, 404)
        lang = _lang(request)
        msg, err = request.query_params.get("err") or request.query_params.get("msg", ""), "err" in request.query_params
        html = page(lang, uid, pool, defaults, await builtin_ideas(uid), msg[:300], err)
        return HTMLResponse(html, headers={"Cache-Control": "no-store"})

    @app.post("/admin/user")
    async def admin_user(request: Request):
        uid = admin_of(request)
        if not uid or not same_origin(request):
            return JSONResponse({"detail": "Not found"}, 404)
        f = await form(request)
        lang, action, name = _lang(request, f.get("lang", "")), f.get("action", ""), f.get("name", "")
        hit = accounts.find(name)
        if not hit:
            return failed(lang, name, "#users")
        if hit[0] == uid and action in ("disable", "unadmin", "remove"):
            return back(lang, "err_self", where="#users", err=True)
        try:
            if action in ("disable", "enable"):
                accounts.set_disabled(name, action == "disable")
                if action == "disable":
                    await pool.stop(hit[0])
            elif action in ("admin", "unadmin"):
                accounts.set_admin(name, action == "admin")
            elif action == "password":
                accounts.set_password(name, f.get("password", ""))
            elif action == "stop":
                await pool.stop(hit[0])
            elif action == "remove":
                await pool.stop(hit[0])
                accounts.remove(name, data=True)
                _used.pop(hit[0], None)
            else:
                return failed(lang, action, "#users")
        except accounts.AccountError as e:
            return failed(lang, str(e), "#users")
        label = {"disable": "disable", "enable": "enable", "admin": "make_admin", "unadmin": "unadmin",
                 "password": "set_password", "stop": "stop", "remove": "remove"}[action]
        return back(lang, "ok_user", f"{name} · {TEXT[lang][label]}", "#users")

    @app.post("/admin/settings")
    async def admin_settings(request: Request):
        uid = admin_of(request)
        if not uid or not same_origin(request):
            return JSONResponse({"detail": "Not found"}, 404)
        f = await form(request)
        lang = _lang(request, f.get("lang", ""))
        try:
            values = {"signup": f.get("signup") == "on", "max_users": int(f.get("max_users") or 0),
                      "signups_per_day": int(f.get("signups_per_day") or 0),
                      "quota_mb": int(round(float(f.get("quota_gb") or 0) * 1024)),
                      "trial_cents": int(round(float(f.get("trial_usd") or 0) * 100))}
            if min(v for k, v in values.items() if k != "signup") < 0:
                raise ValueError
            settings.change(**values)
        except ValueError:
            return back(lang, "err_number", where="#settings", err=True)
        except settings.SettingsError as e:
            return failed(lang, str(e), "#settings")
        return back(lang, "ok_settings", where="#settings")

    @app.post("/admin/ideas")
    async def admin_ideas(request: Request):
        uid = admin_of(request)
        if not uid or not same_origin(request):
            return JSONResponse({"detail": "Not found"}, 404)
        f = await form(request)
        lang, action = _lang(request, f.get("lang", "")), f.get("action", "")
        try:
            if action == "publish":
                pack = await asyncio.to_thread(site.publish_workflow, uid, f.get("workflow", ""), True)
                return back(lang, "ok_publish", _name(pack, lang), "#ideas")
            if action == "unpublish":
                return back(lang, "ok_unpublish", site.unpublish(f.get("name", "")), "#ideas")
            if action in ("hide", "unhide"):
                site.hide(f.get("id", ""), action == "hide")
                return back(lang, f"ok_{action}", f.get("id", ""), "#ideas")
        except site.IdeaError as e:
            return failed(lang, str(e), "#ideas")
        return failed(lang, action, "#ideas")

    @app.post("/admin/ideas/upload")
    async def admin_upload(request: Request):
        uid = admin_of(request)
        if not uid or not same_origin(request):
            return JSONResponse({"detail": "Not found"}, 404)
        t = TEXT[_lang(request)]
        with tempfile.TemporaryDirectory(dir=accounts.HOME, prefix=".upload-") as tmp:
            path = Path(tmp) / "upload.kaipai-idea.zip"
            size = 0
            with open(path, "wb") as out:
                async for chunk in request.stream():
                    size += len(chunk)
                    if size > MAX_UPLOAD:
                        return JSONResponse({"message": t["err_big"]}, 413)
                    out.write(chunk)
            try:
                pack = await asyncio.to_thread(site.publish_file, str(path), True, Path(tmp))
            except site.IdeaError as e:
                return JSONResponse({"message": t["err"].format(x=str(e))}, 400)
        return {"message": t["ok_publish"].format(x=_name(pack, _lang(request)))}

