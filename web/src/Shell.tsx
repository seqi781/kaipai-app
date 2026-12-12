// Page frame shared by every page: the sidebar (Side.tsx: new, search, the pages, recent projects, settings menu),
// inside a project also a slim bar with its name and buttons, the update notice (checks GitHub on every load)
// and the changelog popup. Another part of the page can open Setup with window.dispatchEvent(new Event("lev:env")).
import { navigate } from "./nav";
import { useEffect, useRef, useState, type ReactNode } from "react";
import type { Lang } from "./i18n";
import type { T } from "./common";
import { useTheme } from "./Theme";
import Welcome from "./Welcome";
import Guide from "./Guide";
import Side from "./Side";
import Memory from "./Memory";
import { readGuide, startGuide } from "./guideState";

type ChangeEntry = { id: string; date: string; zh: string[]; en: string[] };
type UpdateInfo = { available: boolean; current: string; latest?: string; entries?: ChangeEntry[] };
type Updating = { target: string; error?: string; log?: string[] };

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
  const [memory, setMemory] = useState(false); // Memory.tsx, from the settings menu
  // colour theme (every page)
  const theme = useTheme();
  const onPlugins = new URLSearchParams(location.search).get("page") === "plugins";
  const onWorkflows = new URLSearchParams(location.search).get("page") === "workflows";
  const onKnowledge = new URLSearchParams(location.search).get("page") === "knowledge";
  const tRef = useRef(t);
  tRef.current = t;
  useEffect(() => {
    const env = () => setWelcome(true);
    window.addEventListener("lev:env", env);
    return () => window.removeEventListener("lev:env", env);
  }, []);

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
      <Side
        t={t}
        lang={lang}
        onLang={onLang}
        page={page}
        theme={theme}
        hasUpdate={!!update && !updateOpen && !updating}
        onUpdate={() => setUpdateOpen(true)}
        onEnv={() => setWelcome(true)}
        onChangelog={() => setChangelogView("all")}
        onMemory={() => setMemory(true)}
      />
      <div className="shell-main">
      {/* inside a project: a slim bar with its name and the project's buttons */}
      {page === "work" && (
        <header className="bar">
          {crumb && (
            <div className="crumb">
              <div className="crumb-name">{crumb}</div>
            </div>
          )}
          {actions && <div className="bar-actions">{actions}</div>}
        </header>
      )}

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
            if (page !== "home" || onPlugins || onWorkflows || onKnowledge) navigate("/");
          }}
        />
      )}
      {memory && <Memory t={t} onClose={() => setMemory(false)} />}
      <Guide t={t} lang={lang} onLang={onLang} page={page} />

      {children}
      </div>
    </div>
  );
}
