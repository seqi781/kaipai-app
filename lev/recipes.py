"""网页配方：人教一次「从某类网页上拿什么」，验收过结果，开拍把做法存下来，以后照着抓，不用模型重新琢磨。

配方写给程序执行，由智能体和用户一起做（配方插件 lev/plugins/recipe/ 的工具）：智能体试着写规则、抓出几条给用户看，
用户说对了才保存。规则是 CSS 选择器，不是代码，分享出去也安全。
    ~/lev/recipes/<名字>/recipe.json    配方（lev.recipe@1；抓好几页的写成 @2，旧版本的开拍不改写它）
    ~/lev/recipes/<名字>/old/<时间>.json 改之前的版本
规则：
    {"items": "每一条的选择器",
     "fields": {"字段名": "条目里的选择器" | "选择器@属性" | "" (条目自己的字) | "@属性" (条目自己的属性)},
     "section": "分类标题的选择器（可选）：每条记下它前面最近的一个分类标题"}
要抓的页：pages（一组网址），加上 follow（{"from": 总页, "links": "链接的选择器"}，每次抓时从总页找出链接，
网站新加的分类也会带上），最多 MAX_PAGES 页。抓好几页时每条多一个 page 字段（来自哪一页）。
抓一次：取网页 → 按规则找出每一条 → 每条一个 {字段: 文字}。保存时记下当时的条数和各字段有值的比例（expect）
和前几条（sample，用户验收过的样子）；以后照着抓时比一比，差得多（网站改版了）就报「可能失效了」。
"""

import asyncio
import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup, NavigableString, Tag

from .projects import LEV_HOME

FORMAT = "lev.recipe@1"
FORMAT_VERSION = 2  # 能读、能改的最高版本；更新的版本写的配方不改写。@2 = 抓好几页（pages / follow）
RECIPES_DIR = LEV_HOME / "recipes"
PAGE_MAX = 8 * 1024 * 1024
MAX_ITEMS = 5000
SAMPLE = 5
MAX_PAGES = 60
AT_ONCE = 4  # pages fetched at the same time (be gentle with the site)
BROWSER_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


class RecipeError(ValueError):
    pass


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _clean_name(name) -> str:
    n = re.sub(r"\s+", " ", re.sub(r'[\x00-\x1f<>:"/\\|?*`“”‘’「」《》]', "", str(name or ""))).strip(" .。")[:40]
    if not n:
        raise RecipeError("Give the recipe a name (a few words).")
    return n


# ---------- 取网页 ----------

def _decode(body: bytes, header_type: str) -> str:
    m = re.search(r"charset=[\"']?([\w-]+)", header_type or "", re.I) or \
        re.search(rb"charset=[\"']?([\w-]+)", body[:4096], re.I)
    enc = (m.group(1).decode() if m and isinstance(m.group(1), bytes) else (m.group(1) if m else "utf-8")).lower()
    if enc in ("gb2312", "gbk", "gb_2312-80"):
        enc = "gb18030"
    try:
        return body.decode(enc)
    except (LookupError, UnicodeDecodeError):
        return body.decode("utf-8", errors="replace")


async def fetch(url: str) -> tuple[str, str]:
    """(网页的 HTML, 最后落到的网址)。"""
    url = (url or "").strip()
    if urlparse(url).scheme not in ("http", "https"):
        raise RecipeError("Give a full http(s) link.")
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=30, headers={"User-Agent": BROWSER_UA}) as c:
            async with c.stream("GET", url) as r:
                if r.status_code != 200:
                    raise RecipeError(f"HTTP {r.status_code} for {url}")
                kind = r.headers.get("content-type", "")
                body = b""
                async for chunk in r.aiter_bytes():
                    body += chunk
                    if len(body) > PAGE_MAX:
                        break
                final = str(r.url)
    except httpx.HTTPError as e:
        raise RecipeError(f"Could not open {url}: {type(e).__name__}") from e
    if kind and "html" not in kind and "xml" not in kind:
        raise RecipeError(f"Not a web page ({kind}).")
    return _decode(body, kind), final


# ---------- 存成 Markdown ----------

DROP = {"script", "style", "noscript", "svg", "template", "iframe", "head"}
HEADS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
BLOCKS = {"p", "div", "section", "article", "main", "header", "footer", "nav", "aside", "ul", "ol", "table", "tr",
          "blockquote", "figure", "figcaption", "dl", "dd", "dt", "form", "details", "summary", "body"}


def to_markdown(html: str) -> tuple[str, str]:
    """(网页标题, Markdown)：标题、列表、段落、代码块保留，脚本样式去掉，链接只留文字。"""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    out: list[str] = []

    def text_of(node) -> str:
        return re.sub(r"\s+", " ", node.get_text(" ", strip=True))

    def walk(node) -> None:
        for ch in node.children:
            if isinstance(ch, NavigableString):
                t = re.sub(r"\s+", " ", str(ch))
                if t.strip():
                    out.append(t)
                continue
            if not isinstance(ch, Tag) or ch.name in DROP:
                continue
            if ch.name in HEADS:
                t = text_of(ch)
                if t:
                    out.append(f"\n\n{'#' * HEADS[ch.name]} {t}\n\n")
            elif ch.name == "li":
                out.append("\n- ")
                walk(ch)
                out.append("\n")
            elif ch.name == "pre":
                out.append(f"\n\n```\n{ch.get_text().strip()}\n```\n\n")
            elif ch.name == "br":
                out.append("\n")
            elif ch.name in ("td", "th"):
                walk(ch)
                out.append(" | ")
            elif ch.name in BLOCKS:
                out.append("\n\n")
                walk(ch)
                out.append("\n\n")
            else:
                walk(ch)

    walk(soup.body or soup)
    md = "".join(out)
    md = "\n".join(re.sub(r"[ \t　\xa0]+", " ", line).strip() for line in md.split("\n"))
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    return title, md


def outline(md: str, limit: int = 120) -> list[str]:
    """Markdown 的标题目录：「第几行: ## 标题」。"""
    heads = [f"{i}: {line}" for i, line in enumerate(md.split("\n"), 1) if line.startswith("#")]
    if len(heads) > limit:
        heads = heads[:limit] + [f"… {len(heads) - limit} more headings (grep the file for '^#')"]
    return heads


def class_counts(html: str, limit: int = 40) -> list[str]:
    """最常见的 class（出现几次）：同一种条目的 class 会出现很多次，写选择器时可以从这里找。"""
    counts: dict[str, int] = {}
    for m in re.finditer(r'class="([^"]+)"', html):
        for c in m.group(1).split():
            counts[c] = counts.get(c, 0) + 1
    top = sorted(((n, c) for c, n in counts.items() if n >= 3), reverse=True)[:limit]
    return [f".{c} ×{n}" for n, c in top]


# ---------- 规则 ----------

def check_rules(rules) -> dict:
    if isinstance(rules, str):
        try:
            rules = json.loads(rules)
        except ValueError:
            raise RecipeError("rules must be an object (or its JSON).") from None
    if not isinstance(rules, dict):
        raise RecipeError("rules must be an object: {items, fields, section?}.")
    items = str(rules.get("items") or "").strip()
    fields = rules.get("fields")
    if not items:
        raise RecipeError("rules.items: the CSS selector for each item is missing.")
    if not isinstance(fields, dict) or not fields:
        raise RecipeError('rules.fields: give at least one field, e.g. {"title": "h3", "link": "a@href"}.')
    out = {"items": items, "fields": {str(k).strip(): str(v or "").strip() for k, v in fields.items() if str(k).strip()}}
    if rules.get("section"):
        out["section"] = str(rules["section"]).strip()
    return out


def _value(item: Tag, spec: str, base: str) -> str:
    sel, _, attr = spec.partition("@")
    sel = sel.strip()
    try:
        node = item.select_one(sel) if sel else item
    except Exception as e:  # noqa: BLE001 — soupsieve's syntax errors
        raise RecipeError(f"Bad selector {sel!r}: {e}") from None
    if node is None:
        return ""
    if attr:
        v = node.get(attr.strip())
        v = " ".join(v) if isinstance(v, list) else str(v or "")
        if attr.strip() in ("href", "src") and v:
            v = urljoin(base, v)
        return v.strip()
    return re.sub(r"[ \t　\xa0]+", " ", node.get_text("\n", strip=True)).strip()


def extract(html: str, rules: dict, base: str) -> list[dict]:
    """按规则从网页里抓出每一条。"""
    rules = check_rules(rules)
    soup = BeautifulSoup(html, "html.parser")
    try:
        items = soup.select(rules["items"], limit=MAX_ITEMS)
        heads = soup.select(rules["section"]) if rules.get("section") else []
    except Exception as e:  # noqa: BLE001
        raise RecipeError(f"Bad selector: {e}") from None
    order: dict[int, int] = {}
    if heads:
        for i, node in enumerate(soup.find_all(True)):
            order[id(node)] = i
    head_pos = sorted((order.get(id(h), -1), re.sub(r"\s+", " ", h.get_text(" ", strip=True))) for h in heads)
    out = []
    for it in items:
        row = {k: _value(it, spec, base) for k, spec in rules["fields"].items()}
        if heads:
            at = order.get(id(it), -1)
            before = [t for p, t in head_pos if p < at]
            row["section"] = before[-1] if before else ""
        out.append(row)
    return out


def check_follow(follow) -> dict | None:
    if not follow:
        return None
    if isinstance(follow, str):
        try:
            follow = json.loads(follow)
        except ValueError:
            raise RecipeError('follow must be {"from": "index page", "links": "CSS selector of the links"}.') from None
    if not isinstance(follow, dict) or not follow.get("from") or not follow.get("links"):
        raise RecipeError('follow must be {"from": "index page", "links": "CSS selector of the links"}.')
    return {"from": str(follow["from"]).strip(), "links": str(follow["links"]).strip()}


async def discover(follow: dict) -> list[str]:
    """总页上的链接（去重，按页面上的顺序）。"""
    html, final = await fetch(follow["from"])
    soup = BeautifulSoup(html, "html.parser")
    sel, _, attr = follow["links"].partition("@")
    try:
        nodes = soup.select(sel.strip())
    except Exception as e:  # noqa: BLE001
        raise RecipeError(f"Bad selector in follow.links: {e}") from None
    out = []
    for n in nodes:
        href = n.get((attr or "href").strip())
        if href:
            u = urljoin(final, str(href)).split("#")[0]
            if urlparse(u).scheme in ("http", "https") and u not in out:
                out.append(u)
    return out


def _pages(pages) -> list[str]:
    if isinstance(pages, str):
        pages = [pages]
    out = []
    for u in pages or []:
        u = str(u or "").strip()
        if u and u not in out:
            out.append(u)
    return out


async def collect(pages, rules: dict, follow: dict | None = None) -> dict:
    """抓一组页（加上 follow 找到的）：{"rows", "pages": {网址: 条数}, "errors": {网址: 原因}, "found": [follow 找到的]}。
    抓好几页时每条带上 page。"""
    rules = check_rules(rules)
    urls, found = _pages(pages), []
    if follow:
        found = await discover(follow)
        urls += [u for u in found if u not in urls]
    if not urls:
        raise RecipeError("No page to take things from: give urls (or follow).")
    if len(urls) > MAX_PAGES:
        raise RecipeError(f"{len(urls)} pages: at most {MAX_PAGES} at a time.")
    gate = asyncio.Semaphore(AT_ONCE)

    async def one(u: str):
        async with gate:
            try:
                html, final = await fetch(u)
                return u, extract(html, rules, final), None
            except RecipeError as e:
                return u, [], str(e)

    done = await asyncio.gather(*(one(u) for u in urls))
    rows, counts, errors = [], {}, {}
    for u, got, err in done:
        counts[u] = len(got)
        if err:
            errors[u] = err
        for r in got:
            rows.append({**r, "page": u} if len(urls) > 1 else r)
    if errors and len(errors) == len(urls):
        raise RecipeError("; ".join(f"{u}: {e}" for u, e in errors.items())[:1000])
    return {"rows": rows, "pages": counts, "errors": errors, "found": found}


def stats(rows: list[dict]) -> dict:
    """条数，和每个字段有值的比例。"""
    keys = list(rows[0].keys()) if rows else []
    return {"count": len(rows),
            "filled": {k: round(sum(1 for r in rows if r.get(k)) / len(rows), 2) for k in keys} if rows else {}}


def problems(now: dict, expect: dict, pages: dict | None = None, errors: dict | None = None) -> list[str]:
    """和保存时比，差得多的地方（网站可能改版了）。pages / errors：这次每页的条数、打不开的页。"""
    out = [f"{u}: {e}" for u, e in (errors or {}).items()]
    out += [f"{u}: nothing found on this page" for u, n in (pages or {}).items() if not n and u not in (errors or {})]
    n, was = now.get("count", 0), (expect or {}).get("count", 0)
    if n == 0 and not pages:
        out.append("nothing found")
    elif was and n < was * 0.5:
        out.append(f"only {n} items (it found {was} when saved)")
    for k, f in ((expect or {}).get("filled") or {}).items():
        if k == "page":
            continue
        g = (now.get("filled") or {}).get(k, 0)
        if n and f >= 0.5 and g < f - 0.4:
            out.append(f"field {k!r} is filled in {g:.0%} of the items ({f:.0%} when saved)")
    return out


# ---------- 存取 ----------

def _read(path: Path) -> dict | None:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def _version(r: dict) -> int:
    m = re.fullmatch(r"lev\.recipe@(\d+)", str(r.get("format") or ""))
    return int(m.group(1)) if m else 0


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def load(name: str) -> dict:
    n = _clean_name(name)
    r = _read(RECIPES_DIR / n / "recipe.json")
    if not r:
        have = ", ".join(x["name"] for x in list_all()) or "none yet"
        raise RecipeError(f"No recipe named {n!r} (recipes: {have}).")
    return r


def list_all() -> list[dict]:
    out = []
    for p in sorted(RECIPES_DIR.glob("*/recipe.json")):
        r = _read(p)
        if r and r.get("name"):
            out.append(r)
    return out


def save(name: str, about: str, pages, rules: dict, rows: list[dict], project: str | None = None,
         follow: dict | None = None) -> dict:
    """新建，或者替换同名的配方（旧的放进 old/<时间>.json）。rows：刚按 rules 从这些页抓到的，记下样子。"""
    n = _clean_name(name)
    rules = check_rules(rules)
    pages = _pages(pages)
    follow = check_follow(follow)
    if not pages and not follow:
        raise RecipeError("Give the page(s) it takes things from.")
    if not rows:
        raise RecipeError("These rules find nothing on that page: fix them (recipe_try) before saving.")
    d = RECIPES_DIR / n
    old = _read(d / "recipe.json")
    if old and _version(old) > FORMAT_VERSION:
        raise RecipeError(f"{n!r} was saved by a newer version of 开拍; update 开拍 before changing it.")
    if old:
        keep = d / "old" / (datetime.now().strftime("%Y%m%d-%H%M%S") + ".json")
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(d / "recipe.json", keep)
    many = len(pages) > 1 or bool(follow)
    r = {"format": "lev.recipe@2" if many else FORMAT, "name": n, "about": str(about or "").strip()[:500],
         "url": (pages or [follow["from"]])[0], "rules": rules, "expect": stats(rows), "sample": rows[:SAMPLE],
         "created": (old or {}).get("created") or _now(), "updated": _now()}
    if many:
        r["pages"] = pages
        if follow:
            r["follow"] = follow
    if project or (old or {}).get("from_project"):
        r["from_project"] = project or old["from_project"]
    _write(d / "recipe.json", r)
    return r


def pages_of(r: dict) -> tuple[list[str], dict | None]:
    """配方要抓的页和 follow（@1 的只有 url 一页）。"""
    return (_pages(r.get("pages")) or ([] if r.get("follow") else _pages(r.get("url")))), r.get("follow")


def describe(r: dict) -> str:
    e = r.get("expect") or {}
    pages, follow = pages_of(r)
    where = (f"{len(pages)} pages" if len(pages) > 1 else (pages[0] if pages else "")) + \
        (f" + the links on {follow['from']}" if follow else "")
    return (f"{r['name']}: {r.get('about') or ''} · {where} · {e.get('count', '?')} items when saved · "
            f"fields: {', '.join((r.get('rules') or {}).get('fields', {}).keys())}"
            + (" + section" if (r.get("rules") or {}).get("section") else ""))


def write_results(rows: list[dict], folder: Path, stem: str, url: str) -> tuple[Path, Path]:
    """抓到的存成 <stem>.json 和 <stem>.md（给人看、给模型搜）。"""
    folder.mkdir(parents=True, exist_ok=True)
    j, m = folder / f"{stem}.json", folder / f"{stem}.md"
    j.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# {stem}", "", f"From {url}, {len(rows)} items, {_now()}", ""]
    section = None
    for i, row in enumerate(rows, 1):
        if row.get("section") and row["section"] != section:
            section = row["section"]
            lines += [f"## {section}", ""]
        lines.append(f"### {i}" + (f" · {row['page']}" if row.get("page") else ""))
        for k, v in row.items():
            if k not in ("section", "page") and v:
                lines.append(f"- **{k}**: {v}" if "\n" not in v else f"- **{k}**:\n\n{v}\n")
        lines.append("")
    m.write_text("\n".join(lines), encoding="utf-8")
    return j, m
