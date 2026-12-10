// Page frame shared by every page: the blue 开拍 top bar like v1 (red dot, name, "Moteur !", timecode, links,
// theme, language; inside a project also its name and buttons), the update notice (checks GitHub on every load)
// and the changelog popup.
import { useEffect, useRef, useState, type ReactNode } from "react";
import type { Lang } from "./i18n";
import type { T } from "./common";
import { ThemePicker, useTheme } from "./Theme";
import Welcome from "./Welcome";
import Guide from "./Guide";
import { readGuide, startGuide } from "./guideState";

type ChangeEntry = { id: string; date: string; zh: string[]; en: string[] };
type UpdateInfo = { available: boolean; current: string; latest?: string; entries?: ChangeEntry[] };
type Updating = { target: string; error?: string; log?: string[] };

// icon for a top-bar link, shown instead of its text on narrow screens
const NavIcon = ({ d }: { d: string }) => (
  <svg className="nav-ic" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={d} />
  </svg>
);

// CH01 hh:mm:ss:ff (frames at 25 fps), like a camera's timecode; written straight into the DOM 5 times a second
function Clock() {
  const tc = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const pad = (x: number) => String(x).padStart(2, "0");
    const tick = () => {
      const d = new Date();
      if (tc.current)
        tc.current.textContent = `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}:${pad(Math.floor(d.getMilliseconds() / 40))}`;
    };
    tick();
    const id = setInterval(tick, 200);
    return () => clearInterval(id);
  }, []);
  return (
    <span className="clock num" aria-hidden="true">
      <span className="clock-ch">CH01</span>
      <span ref={tc} />
    </span>
  );
}

export default function Shell({
  t,
  lang,
  onLang,
  page,
  crumb,
  actions,
  children,
}: {
  t: T;
  lang: Lang;
  onLang: (l: Lang) => void;
  page: "home" | "work";
  crumb?: ReactNode;
  actions?: ReactNode;
  children: ReactNode;
}) {
  // Changelog: pop up unseen entries once after each update; "Changelog" shows all.
  const [changelog, setChangelog] = useState<ChangeEntry[]>([]);
  const [changelogView, setChangelogView] = useState<"new" | "all" | null>(null);
  // Online update: on every page load ask the server whether GitHub has a newer version.
  const [update, setUpdate] = useState<UpdateInfo | null>(null);
  const [updateOpen, setUpdateOpen] = useState(false);
  const [updating, setUpdating] = useState<Updating | null>(null);
  // usage data (lev/telemetry.py): tell the user once, on installed builds that actually send it
  const [teleNotice, setTeleNotice] = useState(false);
  // Setup (Welcome.tsx): this computer and the model; from the top bar. A new install starts the guide (Guide.tsx).
  const [welcome, setWelcome] = useState(false);
  // colour theme (every page)
  const theme = useTheme();
  const onPlugins = new URLSearchParams(location.search).get("page") === "plugins";
  const onWorkflows = new URLSearchParams(location.search).get("page") === "workflows";
  const onKnowledge = new URLSearchParams(location.search).get("page") === "knowledge";
  const tRef = useRef(t);
  tRef.current = t;

  useEffect(() => {
    // a new install starts the first-run guide (once); then the changelog doesn't pop up too (everything is new)
    const ob = page === "home" && !onPlugins && !onWorkflows && !onKnowledge
      ? fetch("/api/onboarding").then((r) => r.json()).catch(() => ({ done: true }))
      : Promise.resolve({ done: true });
    Promise.all([ob, fetch("/api/changelog").then((r) => r.json())])
      .then(([o, r]) => {
        const entries: ChangeEntry[] = r.entries ?? [];
        setChangelog(entries);
        if (!o.done) {
          if (!readGuide()) startGuide();
          fetch("/api/onboarding", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ done: true }),
          }).catch(() => {});
          if (entries.length) localStorage.setItem("lev.changelogSeen", entries[0].id);
        } else if (entries.length && localStorage.getItem("lev.changelogSeen") !== entries[0].id) setChangelogView("new");
      })
      .catch(() => {});
    fetch("/api/telemetry")
      .then((r) => r.json())
      .then((x) => setTeleNotice(!!x.uploads && !x.notified))
      .catch(() => {});
        fetch("/api/update/check")
      .then((r) => r.json())
      .then((u: UpdateInfo) => {
        if (!u.available) return;
        setUpdate(u);
        if (localStorage.getItem("lev.updateDismissed") !== u.latest) setUpdateOpen(true);
      })
      .catch(() => {});
  }, []);

  const closeTele = (keep: boolean) => {
    setTeleNotice(false);
    fetch("/api/telemetry", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(keep ? { notified: true } : { notified: true, enabled: false }),
    }).catch(() => {});
  };

  const dismissUpdate = () => {
    if (update?.latest) localStorage.setItem("lev.updateDismissed", update.latest);
    setUpdateOpen(false);
  };

  const startUpdate = async () => {
    if (!update?.latest || !window.confirm(t("updateConfirm"))) return;
    const r = await fetch("/api/update", { method: "POST" }).catch(() => null);
    if (!r) return setUpdating({ target: update.latest, error: t("updateFailed") });
    if (!r.ok) {
      const code = (await r.json().catch(() => ({})))?.detail?.code;
      const msg = code === "dirty" ? t("updateDirty") : code === "running" ? t("updateBusy") : t("updateFailed");
      if (code !== "running") return setUpdating({ target: update.latest, error: msg });
    }
    setUpdating({ target: update.latest });
  };

  // While updating: poll until the server comes back on the new version, then reload.
  useEffect(() => {
    if (!updating || updating.error) return;
    const id = window.setInterval(async () => {
      try {
        const v = await fetch("/api/version").then((r) => r.json());
        if (v.commit === updating.target) return location.reload();
        const s = await fetch("/api/update/status").then((r) => r.json());
        if (s.failed) setUpdating({ ...updating, error: tRef.current("updateFailed"), log: s.log });
      } catch {
        /* server restarting */
      }
    }, 2000);
    return () => clearInterval(id);
  }, [updating]);

  const closeWelcome = () => {
    setWelcome(false);
    fetch("/api/onboarding", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ done: true }),
    }).catch(() => {});
  };

  const closeChangelog = () => {
    if (changelog.length) localStorage.setItem("lev.changelogSeen", changelog[0].id);
    setChangelogView(null);
  };
  const seen = localStorage.getItem("lev.changelogSeen");
  const seenIdx = changelog.findIndex((e) => e.id === seen);
  const shownEntries = changelogView === "all" ? changelog : changelog.slice(0, seenIdx > 0 ? seenIdx : 1);

  useEffect(() => {
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
  }, [lang]);

  // changelog dialog: focus moves in, Tab stays inside, Escape closes, focus goes back where it was
  const dialog = useRef<HTMLDivElement>(null);
  const closeRef = useRef(closeChangelog);
  closeRef.current = closeChangelog;
  useEffect(() => {
    if (!changelogView) return;
    const before = document.activeElement as HTMLElement | null;
    dialog.current?.querySelector<HTMLElement>(".modal-ok")?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") return closeRef.current();
      if (e.key !== "Tab" || !dialog.current) return;
      const els = [...dialog.current.querySelectorAll<HTMLElement>("button, a[href], [tabindex]:not([tabindex='-1'])")];
      if (!els.length) return;
      const first = els[0], last = els[els.length - 1];
      if (e.shiftKey && document.activeElement === first) (e.preventDefault(), last.focus());
      else if (!e.shiftKey && document.activeElement === last) (e.preventDefault(), first.focus());
      else if (!dialog.current.contains(document.activeElement)) (e.preventDefault(), first.focus());
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      before?.focus?.();
    };
  }, [changelogView]);

  return (
    <div className={`shell page-${page}`}>
      {/* the 开拍 v1 top bar on every page: red dot, name, "Moteur !" tag, running timecode; inside a project
          also its name and the project's buttons; then the text links (icons on narrow screens) */}
      <header className="bar">
        <a className="bug" href="/" aria-label={t("home")}>
          <span className="rec" aria-hidden="true" />
          <span className="bug-name">开拍</span>
          <span className="bug-tag" lang="fr" aria-hidden="true">
            Moteur&nbsp;!
          </span>
        </a>
        <Clock />
        {crumb && (
          <div className="crumb">
            <span className="crumb-sep" aria-hidden="true">
              /
            </span>
            <div className="crumb-name">{crumb}</div>
          </div>
        )}
        {actions && <div className="bar-actions">{actions}</div>}
        <nav className="nav" aria-label={t("navLabel")}>
          {update && !updateOpen && !updating && (
            <button className="nav-btn nav-update" onClick={() => setUpdateOpen(true)}>
              ● {t("updateAvailable")}
            </button>
          )}
          <a className="nav-home" href="/" aria-current={page === "home" && !onPlugins && !onWorkflows && !onKnowledge ? "page" : undefined} title={t("allProjects")}>
            <NavIcon d="M4 5h7v6H4zM13 5h7v6h-7zM4 13h7v6H4zM13 13h7v6h-7z" />
            <span className="nav-t">{t("projects")}</span>
          </a>
          <a className="nav-wf" href="/?page=workflows" aria-current={onWorkflows ? "page" : undefined} title={t("workflows")}>
            <NavIcon d="M3.5 3.5h7v7h-7zM13.5 13.5h7v7h-7zM10.5 7h3a4 4 0 0 1 4 4v2.5" />
            <span className="nav-t">{t("workflows")}</span>
          </a>
          <a className="nav-kb" href="/?page=knowledge" aria-current={onKnowledge ? "page" : undefined} title={t("kb_title")}>
            <NavIcon d="M8 6.6l8.1 1.3M7 8.3l4 7.8M17.2 10.1l-4.2 6.1M6 4.2a2.2 2.2 0 1 1 0 4.4a2.2 2.2 0 1 1 0-4.4zM18 6a2.2 2.2 0 1 1 0 4.4A2.2 2.2 0 1 1 18 6zM12 15.6a2.2 2.2 0 1 1 0 4.4a2.2 2.2 0 1 1 0-4.4z" />
            <span className="nav-t">{t("kb_nav")}</span>
          </a>
          <a href="/?page=plugins" aria-current={onPlugins ? "page" : undefined} title={t("plugins")}>
            <NavIcon d="M10 4.5a2 2 0 1 1 4 0V6h3.5a1 1 0 0 1 1 1v3.5H17a2 2 0 1 0 0 4h1.5V18a1 1 0 0 1-1 1H14v-1.5a2 2 0 1 0-4 0V19H6.5a1 1 0 0 1-1-1v-3.5H7a2 2 0 1 0 0-4H5.5V7a1 1 0 0 1 1-1H10z" />
            <span className="nav-t">{t("plugins")}</span>
          </a>
          <button className="nav-btn nav-tut" data-guide="nav-env" onClick={() => setWelcome(true)} title={t("tutorial")}>
            <NavIcon d="M4 7h9M17 7h3M15 5v4M4 17h3M11 17h9M9 15v4" />
            <span className="nav-t">{t("tutorial")}</span>
          </button>
          <button className="nav-btn nav-log" onClick={() => setChangelogView("all")} title={t("changelog")}>
            <NavIcon d="M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17zM12 7.5V12l3 2" />
            <span className="nav-t">{t("changelog")}</span>
          </button>
          <ThemePicker t={t} choice={theme.choice} onPick={theme.pick} />
          <div className="lang" role="group" aria-label="Language">
            <button className={lang === "zh" ? "on" : ""} onClick={() => onLang("zh")}>
              中文
            </button>
            <button className={lang === "en" ? "on" : ""} onClick={() => onLang("en")}>
              EN
            </button>
          </div>
        </nav>
      </header>

      {(updateOpen || updating) && update && (
        <div className="toast">
          <div className="toast-title">{updating ? t("updatingTitle") : t("updateAvailable")}</div>
          {!updating && (
            <>
              <ul>
                {(update.entries ?? []).flatMap((e) => (lang === "zh" ? e.zh : e.en)).map((line, i) => (
                  <li key={i}>{line}</li>
                ))}
              </ul>
              <div className="toast-actions">
                <button className="btn btn-line btn-small" onClick={dismissUpdate}>
                  {t("later")}
                </button>
                <button className="btn btn-solid btn-small" onClick={startUpdate}>
                  {t("updateNow")}
                </button>
              </div>
            </>
          )}
          {updating && !updating.error && <div className="dim">{t("updating")}</div>}
          {updating?.error && (
            <>
              <div className="err-text">{updating.error}</div>
              {updating.log && <pre className="log">{updating.log.join("\n")}</pre>}
              <div className="toast-actions">
                <button
                  className="btn btn-line btn-small"
                  onClick={() => {
                    setUpdating(null);
                    setUpdateOpen(false);
                  }}
                >
                  {t("close")}
                </button>
              </div>
            </>
          )}
        </div>
      )}

      {teleNotice && !welcome && !updateOpen && !updating && (
        <div className="toast" role="status">
          <div className="toast-title">{t("tele_title")}</div>
          <div>{t("tele_body")}</div>
          <div className="toast-actions">
            <a className="btn btn-line btn-small" href="/api/telemetry/report" target="_blank" rel="noreferrer">
              {t("tele_view")}
            </a>
            <button className="btn btn-line btn-small" onClick={() => closeTele(false)}>
              {t("tele_turnOff")}
            </button>
            <button className="btn btn-solid btn-small" onClick={() => closeTele(true)}>
              {t("gotIt")}
            </button>
          </div>
        </div>
      )}

      {changelogView && (
        <div className="modal-bg" onClick={closeChangelog}>
          <div
            className="modal"
            ref={dialog}
            role="dialog"
            aria-modal="true"
            aria-labelledby="changelog-title"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 className="display" id="changelog-title">
              {changelogView === "new" ? t("whatsNew") : t("changelog")}
            </h2>
            <div className="modal-body">
              {shownEntries.map((e) => (
                <section key={e.id}>
                  <div className="dim small num">{e.date}</div>
                  <ul>
                    {(lang === "zh" ? e.zh : e.en).map((line, i) => (
                      <li key={i}>{line}</li>
                    ))}
                  </ul>
                </section>
              ))}
            </div>
            <button className="btn btn-solid btn-small modal-ok" onClick={closeChangelog}>
              {changelogView === "new" ? t("gotIt") : t("close")}
            </button>
          </div>
        </div>
      )}

      {welcome && (
        <Welcome
          t={t}
          lang={lang}
          onClose={closeWelcome}
          onGuide={() => {
            setWelcome(false);
            startGuide();
            if (page !== "home" || onPlugins || onWorkflows || onKnowledge) location.href = "/";
          }}
        />
      )}
      <Guide t={t} lang={lang} onLang={onLang} page={page} />

      {children}
    </div>
  );
}
