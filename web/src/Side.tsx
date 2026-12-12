// The sidebar on every page (Shell.tsx): New, Search, the pages (finished videos, ideas, workflows, plugins), the
// recent projects (each with how many finished videos it has), and at the bottom the settings menu (memory, setup
// and models, changelog, theme, language) with the update notice above it. It folds to a rail of icons; inside a
// project it starts folded so the cutting desk keeps its room (remembered per kind of page, localStorage).
// The projects stay where they are: newest made first, under the day they were made (opening one doesn't move it).
import SelfHost from "./SelfHost";
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import type { Lang } from "./i18n";
import type { Project, T } from "./common";
import { Swatch, THEMES, type useTheme } from "./Theme";
import "./side.css";

const Icon = ({ d }: { d: string }) => (
  <svg className="side-ic" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={d} />
  </svg>
);

const D = {
  new: "M12 5v14M5 12h14",
  search: "M10.5 4a6.5 6.5 0 1 0 0 13a6.5 6.5 0 0 0 0-13zM15.5 15.5L20 20",
  works: "M4 6h16v12H4zM10 9.5v5l4.5-2.5z",
  ideas: "M12 3.5l2.4 5 5.4.6-4 3.7 1.1 5.4L12 15.5l-4.9 2.7 1.1-5.4-4-3.7 5.4-.6z",
  workflows: "M3.5 3.5h7v7h-7zM13.5 13.5h7v7h-7zM10.5 7h3a4 4 0 0 1 4 4v2.5",
  plugins: "M10 4.5a2 2 0 1 1 4 0V6h3.5a1 1 0 0 1 1 1v3.5H17a2 2 0 1 0 0 4h1.5V18a1 1 0 0 1-1 1H14v-1.5a2 2 0 1 0-4 0V19H6.5a1 1 0 0 1-1-1v-3.5H7a2 2 0 1 0 0-4H5.5V7a1 1 0 0 1 1-1H10z",
  settings: "M4 7h9M17 7h3M15 5v4M4 17h3M11 17h9M9 15v4",
  fold: "M4 5h16v14H4zM9.5 5v14",
  memory: "M6 4h9l3 3v13H6zM9 9h6M9 13h6M9 17h3",
  log: "M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17zM12 7.5V12l3 2",
  trash: "M5 7h14M10 7V5h4v2M7 7l1 12h8l1-12M10 11v5M14 11v5",
};

// kept between pages (each page draws its own sidebar): the list shows at once and stays scrolled where it was
let cache: Project[] | null = null;
let scrolled = 0;

const made = (p: Project) => p.created || p.id;
const dayKey = (d: Date) => `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;
// the day a project was made: Today, Yesterday, or the date (with the year when it isn't this year)
function dayLabel(created: string | undefined, t: T, lang: Lang): string {
  const d = new Date(created ?? "");
  if (isNaN(d.getTime())) return t("side_recent");
  const now = new Date();
  if (dayKey(d) === dayKey(now)) return t("side_today");
  if (dayKey(d) === dayKey(new Date(now.getTime() - 86400000))) return t("side_yesterday");
  return d.toLocaleDateString(lang === "zh" ? "zh-CN" : "en-US", {
    month: lang === "zh" ? "long" : "short",
    day: "numeric",
    ...(d.getFullYear() === now.getFullYear() ? {} : { year: "numeric" }),
  });
}

export default function Side({
  t,
  lang,
  onLang,
  page,
  theme,
  hasUpdate,
  onUpdate,
  onEnv,
  onChangelog,
  onMemory,
}: {
  t: T;
  lang: Lang;
  onLang: (l: Lang) => void;
  page: "home" | "work";
  theme: ReturnType<typeof useTheme>;
  hasUpdate: boolean;
  onUpdate: () => void;
  onEnv: () => void;
  onChangelog: () => void;
  onMemory?: () => void;
}) {
  const key = `lev.side.${page}`;
  const [open, setOpen] = useState(() => (localStorage.getItem(key) ?? (page === "home" && innerWidth > 900 ? "open" : "closed")) === "open");
  const [list, setList] = useState<Project[] | null>(cache);
  const recent = useRef<HTMLDivElement>(null);
  const [searching, setSearching] = useState(false);
  const [q, setQ] = useState("");
  const [menu, setMenu] = useState(false);
  const [me, setMe] = useState(""); // hosted 开拍: who is signed in (the gateway answers /api/hosted/me)
  const [admin, setAdmin] = useState(false); // … and whether they manage the site (/admin)
  const [selfHost, setSelfHost] = useState(false); // hosted, not an admin: plugins and workflows aren't offered
  const [storage, setStorage] = useState<{ used_mb: number | null; limit_mb: number } | null>(null); // hosted: the cap
  const [trial, setTrial] = useState<{ limit_usd: number; spent_usd: number; shared: boolean } | null>(null); // hosted: allowance
  const foot = useRef<HTMLDivElement>(null);
  const searchBox = useRef<HTMLInputElement>(null);
  const params = new URLSearchParams(location.search);
  const pid = params.get("p");
  const where = pid ? "" : (params.get("page") ?? "new");

  useEffect(() => {
    fetch("/api/hosted/me")
      .then((r) => (r.ok ? r.json() : null))
      .then((r) => {
        if (!r?.name) return;
        setMe(r.name);
        setAdmin(!!r.admin);
      })
      .catch(() => {});
  }, []);
  useEffect(() => {
    fetch("/api/projects")
      .then((r) => r.json())
      .then((r) => {
        cache = [...((r.projects ?? []) as Project[])].sort((a, b) => (made(a) < made(b) ? 1 : made(a) > made(b) ? -1 : 0));
        setList(cache);
      })
      .catch(() => setList((x) => x ?? []));
  }, []);
  // the open project got a name (the first request, then a short one, then its finished video's): show it at once
  useEffect(() => {
    const named = (e: Event) => {
      const { id, name } = (e as CustomEvent<{ id: string; name: string }>).detail;
      setList((xs) => {
        if (!xs) return xs;
        cache = xs.map((p) => (p.id === id ? { ...p, name } : p));
        return cache;
      });
    };
    window.addEventListener("lev:project", named);
    return () => window.removeEventListener("lev:project", named);
  }, []);
  useLayoutEffect(() => {
    if (recent.current) recent.current.scrollTop = scrolled;
  }, [list === null]);

  const fold = (v: boolean) => {
    setOpen(v);
    localStorage.setItem(key, v ? "open" : "closed");
  };

  useEffect(() => {
    if (searching) searchBox.current?.focus();
  }, [searching, open]);

  // the storage cap (hosted 开拍), fresh each time the settings menu opens
  useEffect(() => {
    if (!menu || !me) return;
    fetch("/api/storage")
      .then((r) => (r.ok ? r.json() : null))
      .then((r) => r && setStorage(r))
      .catch(() => {});
    fetch("/api/allowance")
      .then((r) => (r.ok ? r.json() : null))
      .then((r) => r && setTrial(r))
      .catch(() => {});
  }, [menu, me]);

  const remove = async (p: Project) => {
    if (!confirm(t("side_deleteConfirm", { name: p.name }))) return;
    const r = await fetch(`/api/projects/${encodeURIComponent(p.id)}`, { method: "DELETE" }).catch(() => null);
    if (!r?.ok) return alert(t("side_deleteFailed"));
    if (p.id === pid) return void (location.href = "/");
    setList((xs) => (cache = (xs ?? []).filter((x) => x.id !== p.id)));
  };
  const size = (mb: number) => (mb >= 1024 ? `${(mb / 1024).toFixed(1)} GB` : `${mb} MB`);

  // the settings menu: a click outside or Escape closes it
  useEffect(() => {
    if (!menu) return;
    const down = (e: PointerEvent) => !foot.current?.contains(e.target as Node) && setMenu(false);
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setMenu(false);
    document.addEventListener("pointerdown", down);
    document.addEventListener("keydown", esc);
    return () => {
      document.removeEventListener("pointerdown", down);
      document.removeEventListener("keydown", esc);
    };
  }, [menu]);

  const link = (id: string, href: string, label: string, d: string) =>
    me && !admin && (id === "workflows" || id === "plugins") ? (
      <button type="button" className="side-item" data-guide={`nav-${id}`} title={open ? undefined : label} onClick={() => setSelfHost(true)}>
        <Icon d={d} />
        <span className="side-t">{label}</span>
      </button>
    ) : (
      <a className="side-item" href={href} data-guide={`nav-${id}`} aria-current={where === id ? "page" : undefined} title={open ? undefined : label}>
        <Icon d={d} />
        <span className="side-t">{label}</span>
      </a>
    );
  const words = q.trim().toLowerCase();
  const shown = (list ?? []).filter((p) => !words || p.name.toLowerCase().includes(words)).slice(0, words ? 200 : 60);
  const days: [string, Project[]][] = [];
  for (const p of shown) {
    const label = dayLabel(p.created, t, lang);
    if (days.length && days[days.length - 1][0] === label) days[days.length - 1][1].push(p);
    else days.push([label, [p]]);
  }
  const act = (fn?: () => void) => () => {
    setMenu(false);
    fn?.();
  };

  return (
    <aside className={"side" + (open ? "" : " is-closed")} aria-label={t("navLabel")}>
      {selfHost && <SelfHost onClose={() => setSelfHost(false)} />}
      <div className="side-top">
        <a className="side-brand" href="/" aria-label={t("home")}>
          <span className="rec" aria-hidden="true" />
          <span className="side-name display">开拍</span>
        </a>
        <button type="button" className="side-fold" onClick={() => fold(!open)} aria-label={open ? t("side_close") : t("side_open")} title={open ? t("side_close") : t("side_open")}>
          <Icon d={D.fold} />
        </button>
      </div>

      <nav className="side-nav">
        {link("new", "/", t("side_new"), D.new)}
        <button
          type="button"
          className="side-item"
          aria-pressed={searching && open}
          title={open ? undefined : t("side_search")}
          onClick={() => {
            if (!open) fold(true);
            setSearching(!(searching && open));
            if (searching && open) setQ("");
          }}
        >
          <Icon d={D.search} />
          <span className="side-t">{t("side_search")}</span>
        </button>
        {link("works", "/?page=works", t("side_works"), D.works)}
        {link("ideas", "/?page=ideas", t("nav_ideas"), D.ideas)}
        {link("workflows", "/?page=workflows", t("workflows"), D.workflows)}
        {link("plugins", "/?page=plugins", t("plugins"), D.plugins)}
      </nav>

      <div className="side-recent" ref={recent} onScroll={(e) => (scrolled = e.currentTarget.scrollTop)}>
        {searching && (
          <input
            ref={searchBox}
            className="side-search"
            type="search"
            value={q}
            placeholder={t("side_searchPh")}
            aria-label={t("side_searchPh")}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => e.key === "Escape" && (setSearching(false), setQ(""))}
          />
        )}
        {days.length === 0 && <h2 className="side-h">{t("side_recent")}</h2>}
        {list !== null && shown.length === 0 && <p className="side-empty dim small">{words ? t("side_noMatch") : t("noProjectsYet")}</p>}
        {days.map(([label, ps]) => (
        <section key={label} aria-label={label}>
        <h2 className="side-h">{label}</h2>
        <ul>
          {ps.map((p) => (
            <li key={p.id}>
              <a className="side-proj" href={`/?p=${encodeURIComponent(p.id)}`} aria-current={p.id === pid ? "page" : undefined} title={p.name}>
                <span className="side-proj-name">{p.name}</span>
                {(p.output ?? 0) > 0 && (
                  <span className="side-count num" title={t("side_videos", { n: p.output ?? 0 })}>
                    {p.output}
                  </span>
                )}
              </a>
              <button type="button" className="side-del" onClick={() => remove(p)} aria-label={t("side_delete") + " " + p.name} title={t("side_delete")}>
                <Icon d={D.trash} />
              </button>
            </li>
          ))}
        </ul>
        </section>
        ))}
      </div>

      <div className="side-foot" ref={foot}>
        {hasUpdate && (
          <button type="button" className="side-item side-update" onClick={onUpdate} title={open ? undefined : t("updateAvailable")}>
            <span className="side-dot" aria-hidden="true">
              ●
            </span>
            <span className="side-t">{t("updateAvailable")}</span>
          </button>
        )}
        <button type="button" className="side-item" data-guide="nav-env" aria-haspopup="true" aria-expanded={menu} title={open ? undefined : t("side_settings")} onClick={() => setMenu(!menu)}>
          <Icon d={D.settings} />
          <span className="side-t">{t("side_settings")}</span>
        </button>
        {menu && (
          <div className="side-menu">
            {onMemory && (
              <button type="button" data-guide="menu-memory" onClick={act(onMemory)}>
                <Icon d={D.memory} />
                {t("side_memory")}
              </button>
            )}
            <button type="button" data-guide="menu-env" onClick={act(onEnv)}>
              <Icon d={D.settings} />
              {t("side_env")}
            </button>
            {admin && (
              <button type="button" onClick={() => (location.href = `/admin?lang=${lang}`)}>
                <Icon d={D.settings} />
                {t("side_admin")}
              </button>
            )}
            <button type="button" onClick={act(onChangelog)}>
              <Icon d={D.log} />
              {t("changelog")}
            </button>
            <div className="side-menu-row">
              <span className="dim small">{t("theme")}</span>
              <div className="side-themes" role="radiogroup" aria-label={t("theme")}>
                {(["system", ...THEMES.map((x) => x.id)] as const).map((id) => (
                  <button
                    key={id}
                    type="button"
                    role="radio"
                    aria-checked={theme.choice === id}
                    title={id === "system" ? t("themeSystem") : t(THEMES.find((x) => x.id === id)!.key)}
                    aria-label={id === "system" ? t("themeSystem") : t(THEMES.find((x) => x.id === id)!.key)}
                    onClick={() => theme.pick(id)}
                  >
                    <Swatch id={id} />
                  </button>
                ))}
              </div>
            </div>
            {me && (
              <div className="side-menu-row">
                <span className="side-me">
                  <span className="small" title={t("side_account")}>
                    {me}
                  </span>
                  {storage && storage.limit_mb > 0 && storage.used_mb !== null && (
                    <span className={"dim small" + (storage.used_mb >= storage.limit_mb ? " err-text" : "")}>
                      {t("side_storage", { used: size(storage.used_mb), limit: size(storage.limit_mb) })}
                    </span>
                  )}
                  {trial && trial.limit_usd > 0 && trial.shared && (
                    <span className={"dim small" + (trial.spent_usd >= trial.limit_usd ? " err-text" : "")}>
                      {t("side_trial", { used: trial.spent_usd.toFixed(2), limit: trial.limit_usd.toFixed(2) })}
                    </span>
                  )}
                </span>
                <button type="button" className="btn btn-line btn-small" onClick={() => (location.href = `/logout?lang=${lang}`)}>
                  {t("side_logout")}
                </button>
              </div>
            )}
            <div className="side-menu-row">
              <span className="dim small">{t("side_lang")}</span>
              <div className="side-lang" role="group" aria-label="Language">
                <button type="button" className={lang === "zh" ? "on" : ""} onClick={() => onLang("zh")}>
                  中文
                </button>
                <button type="button" className={lang === "en" ? "on" : ""} onClick={() => onLang("en")}>
                  EN
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}
