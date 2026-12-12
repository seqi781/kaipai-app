"""The gateway's own pages (sign in, sign up, busy, error), in Chinese and English. Plain HTML, no scripts."""

import json
from html import escape
from urllib.parse import quote

TEXT = {
    "zh": {
        "title": "开拍", "tagline": "说一句话，AI 帮你剪成片。",
        "login": "登录", "signup": "注册", "name": "用户名或邮箱", "password": "密码",
        "password2": "再输一次密码", "to_signup": "还没有账号？注册", "to_login": "已有账号？登录",
        "other": "English", "busy_title": "人有点多", "busy": "现在用的人比较多，稍等一会儿，页面会自动刷新。",
        "error_title": "出了点问题", "error": "你的开拍没能启动，请过一会儿再试。", "retry": "重试",
        "starting_title": "正在准备你的开拍", "starting": "第一次打开要几秒钟，好了会自动进入。",
        "starting_busy": "现在用的人比较多，正在排队，有空位就自动进入。",
        "bad_login": "用户名或密码不对。", "name_taken": "这个用户名已经有人用了。",
        "bad_name": "用户名 3～64 个字符，可以用字母、数字和 . _ @ + -（邮箱也行）。",
        "short_password": "密码至少 8 位。", "mismatch": "两次输入的密码不一样。",
        "signup_closed": "现在不开放注册。", "full": "注册名额已满。",
        "too_many": "尝试太多次了，请过一会儿再试。",
        "privacy": "隐私说明",
        "selfhost": "会用命令行？开拍是开源的，可以在自己电脑上免费运行 →",
        "privacy_body": [
            "我们保存：你的用户名、密码（只存加盐哈希，看不到原文）、登录用的 cookie，以及你在开拍里上传的素材、做的项目、设置和填的 Key。",
            "这些只用来让你使用开拍，不卖给、不分享给任何人。你的项目只有你自己能看到。",
            "你和智能体的对话会发给你选的模型服务商（如 Anthropic、OpenRouter）来生成回复，适用它们的隐私政策。",
            "登录用的 cookie 是必需的，没有广告或统计 cookie。",
            "想要导出或删除你的账号和全部数据，联系服务器的管理员，我们会尽快处理。",
        ],
        "back": "返回",
    },
    "en": {
        "title": "Kaipai", "tagline": "Say what you want. AI cuts the video.",
        "login": "Sign in", "signup": "Sign up", "name": "Username or email", "password": "Password",
        "password2": "Password again", "to_signup": "No account yet? Sign up", "to_login": "Have an account? Sign in",
        "other": "中文", "busy_title": "It's busy", "busy": "Many people are using Kaipai right now. "
        "This page refreshes by itself in a moment.",
        "error_title": "Something went wrong", "error": "Your Kaipai didn't start. Please try again in a while.",
        "retry": "Try again",
        "starting_title": "Getting your Kaipai ready", "starting": "This takes a few seconds the first time; "
        "you'll go in by yourself when it's ready.",
        "starting_busy": "Many people are using Kaipai right now. You're in line and will go in as soon as there's room.",
        "bad_login": "Wrong username or password.", "name_taken": "That username is taken.",
        "bad_name": "A username is 3-64 letters, digits or . _ @ + - (an email works).",
        "short_password": "A password has at least 8 characters.", "mismatch": "The passwords don't match.",
        "signup_closed": "Sign-ups are closed for now.", "full": "No more accounts can be made right now.",
        "too_many": "Too many tries. Please wait a while.",
        "privacy": "Privacy",
        "selfhost": "Comfortable with a command line? Kaipai is open source: run it free on your own computer →",
        "privacy_body": [
            "We keep: your username, your password (only a salted hash, never the password itself), the sign-in "
            "cookie, and what you put into Kaipai: uploaded media, projects, settings and the keys you add.",
            "They are used only to let you use Kaipai, never sold or shared. Only you can see your projects.",
            "What you say to the agent goes to the model provider you chose (Anthropic, OpenRouter …) to make the "
            "replies; their privacy policies apply.",
            "The sign-in cookie is strictly necessary; there are no advertising or analytics cookies.",
            "To get a copy of your data or have your account and all of it deleted, contact this server's "
            "administrator and we'll do it promptly.",
        ],
        "back": "Back",
    },
}

GITHUB = "https://github.com/seqi781/kaipai-app"

STYLE = """
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;background:#f6f6f4;color:#1d1d1b}
.card{width:min(360px,92vw);background:#fff;border-radius:18px;padding:32px 28px;box-shadow:0 2px 24px rgba(0,0,0,.06)}
h1{font-size:26px;margin:0 0 4px}p{color:#6b6b66;margin:0 0 22px;line-height:1.6}
label{display:block;font-size:13px;color:#6b6b66;margin:14px 0 6px}
input{width:100%;font-size:15px;padding:11px 13px;border:1px solid #ddd;border-radius:10px;background:#fff}
input:focus{outline:none;border-color:#1d1d1b}
button,.btn{display:block;width:100%;margin-top:22px;padding:12px;font-size:15px;border:0;border-radius:10px;
background:#1d1d1b;color:#fff;cursor:pointer;text-align:center;text-decoration:none}
.err{background:#fdecea;color:#a12a1f;border-radius:10px;padding:10px 12px;font-size:14px;margin-bottom:4px}
.foot{display:flex;justify-content:space-between;margin-top:18px;font-size:13px}.foot a{color:#6b6b66}
.self{margin-top:16px;padding-top:14px;border-top:1px solid #eee;font-size:12px;color:#8a8a84;line-height:1.6}
.self a{color:#8a8a84}
.spin{width:22px;height:22px;border:2.5px solid #e4e4e0;border-top-color:#1d1d1b;border-radius:50%;
animation:spin .8s linear infinite;margin:6px 0 4px}@keyframes spin{to{transform:rotate(360deg)}}
.hide{display:none}
"""


def _page(lang: str, body: str, refresh: int = 0) -> str:
    t = TEXT[lang]
    meta = f'<meta http-equiv="refresh" content="{refresh}">' if refresh else ""
    return (f'<!doctype html><html lang="{"zh-CN" if lang == "zh" else "en"}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">{meta}<title>{t["title"]}</title>'
            f'<style>{STYLE}</style></head><body><div class="card">{body}</div></body></html>')


def form(kind: str, lang: str, *, error: str = "", name: str = "", next_: str = "/", signup: bool = True) -> str:
    """kind: login | signup. error: a key of TEXT."""
    t = TEXT[lang]
    other = "en" if lang == "zh" else "zh"
    q = escape(f"?next={quote(next_, safe='/')}")
    err = f'<div class="err">{t[error]}</div>' if error else ""
    again = (f'<label>{t["password2"]}</label><input name="password2" type="password" required '
             f'autocomplete="new-password">') if kind == "signup" else ""
    switch = ""
    if kind == "login" and signup:
        switch = f'<a href="/signup{q}&lang={lang}">{t["to_signup"]}</a>'
    elif kind == "signup":
        switch = f'<a href="/login{q}&lang={lang}">{t["to_login"]}</a> · <a href="/privacy?lang={lang}">{t["privacy"]}</a>'
    body = (f'<h1>{t["title"]}</h1><p>{t["tagline"]}</p>{err}'
            f'<form method="post" action="/{kind}">'
            f'<input type="hidden" name="next" value="{escape(next_)}"><input type="hidden" name="lang" value="{lang}">'
            f'<label>{t["name"]}</label><input name="name" value="{escape(name)}" required autofocus '
            f'autocomplete="username">'
            f'<label>{t["password"]}</label><input name="password" type="password" required '
            f'autocomplete="{"new-password" if kind == "signup" else "current-password"}">{again}'
            f'<button type="submit">{t[kind]}</button></form>'
            f'<div class="foot">{switch or "<span></span>"}<a href="/{kind}{q}&lang={other}">{t["other"]}</a></div>'
            f'<div class="self"><a href="{GITHUB}" target="_blank" rel="noreferrer">{t["selfhost"]} GitHub</a></div>')
    return _page(lang, body)


def busy(lang: str) -> str:
    t = TEXT[lang]
    return _page(lang, f'<h1>{t["busy_title"]}</h1><p>{t["busy"]}</p>', refresh=15)


def starting(lang: str) -> str:
    """Shown at once while the user's 开拍 starts; asks /api/hosted/status and goes on when it's ready."""
    t = TEXT[lang]
    script = ("<script>(()=>{const T=" + json.dumps({k: t[k] for k in ("starting", "starting_busy", "error")})
              + ";const msg=document.getElementById('msg'),spin=document.getElementById('spin'),"
              "again=document.getElementById('again');let wait=400,retry='';"
              "async function tick(){let s='starting';try{const r=await fetch('/api/hosted/status'+retry,"
              "{cache:'no-store'});if(r.status===401){location.href='/login';return}s=(await r.json()).state}catch(e){}"
              "retry='';if(s==='ready'){location.reload();return}"
              "if(s==='error'){msg.textContent=T.error;spin.classList.add('hide');again.classList.remove('hide');return}"
              "msg.textContent=s==='busy'?T.starting_busy:T.starting;"
              "setTimeout(tick,s==='busy'?5000:(wait=Math.min(wait*1.3,1500)))}"
              "again.onclick=e=>{e.preventDefault();retry='?retry=1';again.classList.add('hide');"
              "spin.classList.remove('hide');msg.textContent=T.starting;tick()};tick()})()</script>")
    body = (f'<h1>{t["starting_title"]}</h1><div class="spin" id="spin"></div><p id="msg">{t["starting"]}</p>'
            f'<a class="btn hide" id="again" href="#">{t["retry"]}</a><noscript><a class="btn" href="">{t["retry"]}'
            f'</a></noscript>{script}')
    return _page(lang, body)


def error(lang: str) -> str:
    t = TEXT[lang]
    return _page(lang, f'<h1>{t["error_title"]}</h1><p>{t["error"]}</p><a class="btn" href="/">{t["retry"]}</a>')


def privacy(lang: str) -> str:
    t = TEXT[lang]
    body = "".join(f"<p>{escape(x)}</p>" for x in t["privacy_body"])
    return _page(lang, f'<h1>{t["privacy"]}</h1>{body}<a class="btn" href="/login?lang={lang}">{t["back"]}</a>')
