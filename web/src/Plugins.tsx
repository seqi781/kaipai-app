// Plugins page (/?page=plugins): a one-line summary of this computer (and what 开拍 can set up for you) on top,
// then three tabs (#installed, #market, #computer): what's installed (on/off, API keys, remove), the market
// (search, install) and this computer in detail. Cards needing a key come first and are marked.
// The kernel is lev/plugins (also behind the CLI's /plugins); this page only calls /api/plugins and /api/system.
// Keys are sent once and never come back: the server only returns them masked.
import { useCallback, useEffect, useMemo, useState } from "react";
import Shell from "./Shell";
import "./plugins.css";
import { initialLang, translator, type Key, type Lang } from "./i18n";
import { GITHUB, type T } from "./common";

type I18n = Partial<Record<Lang, { name?: string; description?: string }>>;
type EnvItem = {
  name: string;
  url?: string;
  i18n?: Partial<Record<Lang, string>>;
  set?: boolean;
  masked?: string;
  from?: "lev" | "environment" | null;
};
type Installed = {
  name: string;
  version?: string;
  description?: string;
  i18n: I18n;
  tools: { name: string }[];
  source: "builtin" | "user";
  enabled: boolean;
  status: "ready" | "needs_key" | "disabled";
  env: EnvItem[];
};
type Problem = { code: string; need: unknown; have: unknown };
type MarketItem = {
  fit?: { ok: boolean; problems: Problem[] };
  machine?: { ram_mb?: number; disk_mb?: number; gpu?: string };
  name: string;
  version?: string;
  description?: string;
  category?: string;
  homepage?: string;
  i18n: I18n;
  env: EnvItem[];
  installed: boolean;
};
type Job = { state: "queued" | "running" | "done" | "failed"; log: string[]; error?: string };
type Data = { installed: Installed[]; market: MarketItem[]; jobs: Record<string, Job> };
type Tool = { found: boolean; path: string | null; on_path: boolean; version: string };
type Suggestion = { id: string; kind: "plugin_key" | "provider_key" | "install"; plugin?: string; provider?: string; var: string; from: string; masked: string };
type SystemInfo = {
  hosted?: boolean; // the web version (lev/hosted): plugins come from the server; nothing to set up here
  hardware: {
    cores: number; cpu: string; ram_mb: number | null; ram_free_mb: number | null; disk_free_mb: number | null;
    gpus: { name: string; vram_mb: number }[];
  };
  tools: Record<string, Tool>;
  accounts: {
    claude: { logged_in: boolean };
    codex: { installed: boolean; logged_in: boolean; how: string | null };
  };
  keys: { var: string; service: string; from: string[]; masked: string }[];
  suggestions: Suggestion[];
};

// a small picture per plugin (by name, else by market category), so the cards are easy to tell apart
const ICON: Record<string, string> = {
  film: "M4 5h16v14H4zM8 5v14M16 5v14M4 9.5h4M4 14.5h4M16 9.5h4M16 14.5h4",
  cut: "M6 8.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM6 20.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM8 7.5L20 19M8 16.5L20 5",
  mic: "M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3",
  talk: "M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M17.5 8.5c.9.7 1.4 1.7 1.4 2.8s-.5 2.1-1.4 2.8",
  wave: "M3 12h2M7 8.5v7M11 5v14M15 8.5v7M19 11v2",
  globe: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3.5 12h17M12 3c2.4 2.5 3.6 5.5 3.6 9s-1.2 6.5-3.6 9c-2.4-2.5-3.6-5.5-3.6-9S9.6 5.5 12 3z",
  spark: "M12 3.5l1.9 5.1 5.1 1.9-5.1 1.9L12 17.5l-1.9-5.1L5 10.5l5.1-1.9zM18.5 15.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z",
  flow: "M4 5h6v5H4zM14 14h6v5h-6zM7 10v3a3 3 0 0 0 3 3h4",
  search: "M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM15.5 15.5L20 20",
  puzzle: "M10 4.5a2 2 0 1 1 4 0V6h3.5a1 1 0 0 1 1 1v3.5H17a2 2 0 1 0 0 4h1.5V18a1 1 0 0 1-1 1H14v-1.5a2 2 0 1 0-4 0V19H6.5a1 1 0 0 1-1-1v-3.5H7a2 2 0 1 0 0-4H5.5V7a1 1 0 0 1 1-1H10z",
};
const BY_NAME: Record<string, string> = {
  cut: "film", editor: "cut", speech: "mic", talk: "talk", usehooo: "spark", workflow: "flow",
  playwright: "globe", elevenlabs: "wave", kokoro: "wave", piper: "wave",
};
const BY_CAT: Record<string, string> = { audio: "wave", browser: "globe", image: "spark", search: "search", video: "film" };
const PlIcon = ({ name, category }: { name: string; category?: string }) => (
  <span className="pl-ic" aria-hidden="true">
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d={ICON[BY_NAME[name] ?? BY_CAT[category ?? ""] ?? "puzzle"]} />
    </svg>
  </span>
);

type Tab = "installed" | "market" | "computer";
const TABS: Tab[] = ["installed", "market", "computer"];
const tabFromHash = (): Tab => (TABS as string[]).includes(location.hash.slice(1)) ? (location.hash.slice(1) as Tab) : "installed";

const gb = (mb: unknown) => (typeof mb === "number" ? `${(mb / 1024).toFixed(mb < 1024 ? 1 : mb < 10240 ? 1 : 0)} GB` : "?");

// a reason from lev/system.py fit() in the user's language
function problemText(p: Problem, t: T): string {
  const list = (v: unknown) => (Array.isArray(v) ? v.join(" / ") : String(v ?? ""));
  switch (p.code) {
    case "tool": return t("fit_tool", { need: list(p.need) });
    case "os": return t("fit_os", { need: list(p.need) });
    case "arch": return t("fit_arch", { need: list(p.need) });
    case "ram": return t("fit_ram", { need: gb(p.need), have: gb(p.have) });
    case "disk": return t("fit_disk", { need: gb(p.need), have: gb(p.have) });
    case "gpu": return p.need === "nvidia" ? t("fit_gpu") : t("fit_gpuAny");
    case "vram": return t("fit_vram", { need: gb(p.need), have: gb(p.have) });
    default: return p.code;
  }
}

const title = (p: { name: string; i18n: I18n }, lang: Lang) => p.i18n[lang]?.name || p.i18n.en?.name || p.name;
const blurb = (p: { description?: string; i18n: I18n }, lang: Lang) =>
  p.i18n[lang]?.description || p.i18n.en?.description || p.description || "";
const envLabel = (e: EnvItem, lang: Lang) => e.i18n?.[lang] || e.i18n?.en || e.name;

async function call(url: string, method: string, body?: unknown) {
  const r = await fetch(url, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!r.ok) {
    const d = await r.json().catch(() => ({}));
    throw new Error(d?.detail?.detail || `HTTP ${r.status}`);
  }
}

export default function Plugins() {
  const [lang, setLang] = useState<Lang>(initialLang);
  const t = useMemo(() => translator(lang), [lang]);
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState("");
  const [q, setQ] = useState("");
  const [tab, setTabState] = useState<Tab>(tabFromHash);
  const setTab = (x: Tab) => {
    setTabState(x);
    history.replaceState(null, "", `#${x}`);
  };

  const load = useCallback(async () => {
    try {
      const r = await fetch("/api/plugins");
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      setData(await r.json());
    } catch (e) {
      setError(String((e as Error).message || e));
    }
  }, []);
  useEffect(() => {
    load();
  }, [load]);

  // while something is installing, follow its progress
  const running = !!data && Object.values(data.jobs).some((j) => j.state === "running" || j.state === "queued");
  useEffect(() => {
    if (!running) return;
    const id = window.setInterval(load, 1500);
    return () => clearInterval(id);
  }, [running, load]);

  const act = async (fn: () => Promise<void>) => {
    setError("");
    try {
      await fn();
    } catch (e) {
      setError(String((e as Error).message || e));
    }
    await load();
  };

  const switchLang = (l: Lang) => {
    setLang(l);
    localStorage.setItem("lev.lang", l);
  };

  const sys = useSystem(running, load, t);
  const hosted = !!sys.info?.hosted;
  const tabs: Tab[] = hosted ? ["installed"] : TABS;

  // cards that need something from you first, then the ones on, then the ones switched off
  const installed = useMemo(() => {
    const rank = (p: Installed) => (p.status === "needs_key" ? 0 : p.enabled ? 1 : 2);
    return [...(data?.installed ?? [])].sort((a, b) => rank(a) - rank(b));
  }, [data]);
  const todo = installed.filter((p) => p.status === "needs_key").length;

  const market = useMemo(() => {
    const words = q.trim().toLowerCase();
    return (data?.market ?? []).filter(
      (p) =>
        !words ||
        [p.name, title(p, lang), blurb(p, lang), p.category ?? "", p.i18n.en?.name ?? "", p.i18n.zh?.name ?? ""]
          .join(" ")
          .toLowerCase()
          .includes(words),
    );
  }, [data, q, lang]);

  return (
    <Shell t={t} lang={lang} onLang={switchLang} page="home">
      <main className="home pl-page">
        <header className="pl-head">
          <h1 className="display">{t("plugins")}</h1>
          <p className="pl-lead">{t("pl_lead")}</p>
          <p className="dim small">{t("pl_effect")}</p>
          {hosted && (
            <p className="dim small">
              {t("pl_hostedMore")}{" "}
              <a href={GITHUB} target="_blank" rel="noreferrer">
                GitHub ↗
              </a>
            </p>
          )}
          {error && (
            <p className="err-text" role="alert">
              {t("pl_error", { msg: error })}
            </p>
          )}
        </header>

        {!hosted && <SysStrip sys={sys} t={t} onMore={() => setTab("computer")} busy={running} />}

        <section className="pl-body">
          <div className="pl-tabs" role="tablist" aria-label={t("plugins")}>
            {tabs.map((x) => (
              <button
                key={x}
                type="button"
                role="tab"
                id={`pl-tab-${x}`}
                aria-selected={tab === x}
                aria-controls="pl-panel"
                className={tab === x ? "on" : ""}
                onClick={() => setTab(x)}
                onKeyDown={(e) => {
                  if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
                  const next = tabs[(tabs.indexOf(x) + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
                  setTab(next);
                  document.getElementById(`pl-tab-${next}`)?.focus();
                }}
              >
                {x === "installed" ? t("pl_installed") : x === "market" ? t("pl_market") : t("sys_title")}
                {x === "installed" && data && <span className="num">{data.installed.length}</span>}
                {x === "market" && data && <span className="num">{data.market.length}</span>}
                {x === "installed" && todo > 0 && (
                  <span className="pl-tab-todo" title={t("pl_todo", { n: todo })}>
                    {todo}
                  </span>
                )}
              </button>
            ))}
            {tab === "market" && (
              <input
                className="pl-search"
                type="search"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder={t("pl_search")}
                aria-label={t("pl_search")}
              />
            )}
          </div>

          <div id="pl-panel" role="tabpanel" aria-labelledby={`pl-tab-${tab}`}>
            {hosted && tab !== "installed" ? (
              <p className="dim">{t("pl_hostedMore")}</p>
            ) : tab === "computer" ? (
              <SysDetail sys={sys} t={t} />
            ) : !data ? (
              <p className="dim">{t("loading")}</p>
            ) : tab === "installed" ? (
              installed.length === 0 ? (
                <p className="dim">{t("pl_noInstalled")}</p>
              ) : (
                <ul className="pl-list">
                  {installed.map((p) => (
                    <InstalledCard key={p.name} p={p} t={t} lang={lang} act={act} hosted={hosted} />
                  ))}
                </ul>
              )
            ) : market.length === 0 ? (
              <p className="dim">{t("pl_none")}</p>
            ) : (
              <ul className="pl-list">
                {market.map((p) => (
                  <MarketCard key={p.name} p={p} job={data.jobs[p.name]} busy={running} t={t} lang={lang} act={act} />
                ))}
              </ul>
            )}
          </div>
        </section>
      </main>
    </Shell>
  );
}

function InstalledCard({
  p,
  t,
  lang,
  act,
  hosted,
}: {
  p: Installed;
  t: T;
  lang: Lang;
  act: (fn: () => Promise<void>) => Promise<void>;
  hosted: boolean; // the server's plugins: can't be removed from here
}) {
  const name = title(p, lang);
  const statusKey: Key = p.status === "ready" ? "pl_ready" : p.status === "needs_key" ? "pl_needsKey" : "pl_off";
  return (
    <li className={`pl-card is-${p.status}`}>
      <div className="pl-top">
        <PlIcon name={p.name} />
        <div className="pl-title">
          <h3>{name}</h3>
          <span className="pl-sub dim small">{p.source === "builtin" ? t("pl_builtin") : t("pl_user")}</span>
          {p.status !== "ready" && <span className={`pl-status st-${p.status}`}>{t(statusKey)}</span>}
        </div>
        <label className="pl-switch">
          <input
            type="checkbox"
            checked={p.enabled}
            onChange={(e) => act(() => call(`/api/plugins/${encodeURIComponent(p.name)}/enabled`, "POST", { enabled: e.target.checked }))}
            aria-label={t("pl_enabled", { name })}
          />
          <span aria-hidden="true" />
        </label>
      </div>
      <p className="pl-desc">{blurb(p, lang)}</p>
      {p.env.map((e) => (
        <KeyRow key={e.name} plugin={p.name} e={e} t={t} lang={lang} act={act} />
      ))}
      <div className="pl-foot dim small">
        {p.tools.length > 0 && <span>{p.tools.length === 1 ? t("pl_tool1") : t("pl_tools", { n: p.tools.length })}</span>}
        <span className="pl-id num">
          {p.name}
          {p.version && ` · v${p.version}`}
        </span>
        {p.source === "user" && !hosted && (
          <button
            className="btn btn-line btn-small pl-remove"
            onClick={() =>
              window.confirm(t("pl_removeConfirm", { name })) &&
              act(() => call(`/api/plugins/${encodeURIComponent(p.name)}`, "DELETE"))
            }
          >
            {t("pl_remove")}
          </button>
        )}
      </div>
    </li>
  );
}

function KeyRow({
  plugin,
  e,
  t,
  lang,
  act,
}: {
  plugin: string;
  e: EnvItem;
  t: T;
  lang: Lang;
  act: (fn: () => Promise<void>) => Promise<void>;
}) {
  const [value, setValue] = useState("");
  const [open, setOpen] = useState(false);
  const save = (v: string) =>
    act(async () => {
      await call(`/api/plugins/${encodeURIComponent(plugin)}/env`, "POST", { var: e.name, value: v });
      setValue("");
      setOpen(false);
    });
  const id = `key-${plugin}-${e.name}`;
  if (e.set && !open)
    return (
      <div className="pl-keyline small">
        <span className="ok">✓</span>
        <span className="pl-keyline-t">
          {envLabel(e, lang)} ·{" "}
          {e.from === "environment" ? t("pl_keyEnv", { masked: e.masked ?? "" }) : t("pl_keySet", { masked: e.masked ?? "" })}
        </span>
        <button type="button" className="link" onClick={() => setOpen(true)}>
          {t("pl_change")}
        </button>
      </div>
    );
  return (
    <form
      className="pl-key"
      onSubmit={(ev) => {
        ev.preventDefault();
        if (value.trim()) save(value.trim());
      }}
    >
      <label htmlFor={id}>
        <b>{envLabel(e, lang)}</b> <span className="num dim">{e.name}</span>
      </label>
      <div className="pl-key-state small">
        {e.set ? (
          <span className="ok">
            {e.from === "environment" ? t("pl_keyEnv", { masked: e.masked ?? "" }) : t("pl_keySet", { masked: e.masked ?? "" })}
          </span>
        ) : (
          <span className="warn">{t("pl_keyMissing")}</span>
        )}
        {e.url && (
          <a href={e.url} target="_blank" rel="noreferrer">
            {t("pl_getKey")} ↗
          </a>
        )}
      </div>
      <div className="pl-key-row">
        <input
          id={id}
          type="password"
          autoComplete="off"
          spellCheck={false}
          value={value}
          onChange={(ev) => setValue(ev.target.value)}
          placeholder={t("pl_keyPlaceholder")}
        />
        <button className="btn btn-solid btn-small" disabled={!value.trim()}>
          {t("pl_save")}
        </button>
        {e.from === "lev" && (
          <button type="button" className="btn btn-line btn-small" onClick={() => save("")}>
            {t("pl_clear")}
          </button>
        )}
        {e.set && (
          <button type="button" className="btn btn-line btn-small" onClick={() => (setOpen(false), setValue(""))}>
            {t("pl_cancel")}
          </button>
        )}
      </div>
    </form>
  );
}

function MarketCard({
  p,
  job,
  busy,
  t,
  lang,
  act,
}: {
  p: MarketItem;
  job?: Job;
  busy: boolean;
  t: T;
  lang: Lang;
  act: (fn: () => Promise<void>) => Promise<void>;
}) {
  const installing = job?.state === "running" || job?.state === "queued";
  const cantRun = !p.installed && p.fit && !p.fit.ok;
  const cat = p.category ? (`pl_cat_${p.category}` as Key) : null;
  let catText = p.category ?? "";
  try {
    if (cat) catText = t(cat) || catText;
  } catch {
    /* unknown category: show it as is */
  }
  return (
    <li className={"pl-card" + (cantRun ? " is-cant" : "")}>
      <div className="pl-top">
        <PlIcon name={p.name} category={p.category} />
        <div className="pl-title">
          <h3>{title(p, lang)}</h3>
          {catText && catText !== title(p, lang) && <span className="pl-sub dim small">{catText}</span>}
        </div>
        {p.installed ? (
          <span className="pl-status st-ready">{t("pl_isInstalled")}</span>
        ) : (
          <button
            className="btn btn-solid btn-small"
            disabled={busy || cantRun}
            onClick={() => act(() => call(`/api/plugins/${encodeURIComponent(p.name)}/install`, "POST"))}
          >
            {installing ? t("pl_installing") : t("pl_install")}
          </button>
        )}
      </div>
      <p className="pl-desc">{blurb(p, lang)}</p>
      {cantRun && (
        <div className="pl-fit" role="note">
          <b>{t("fit_no")}</b>
          <ul>
            {p.fit!.problems.map((x, i) => (
              <li key={i}>{problemText(x, t)}</li>
            ))}
          </ul>
        </div>
      )}
      {job && job.state !== "done" && (
        <div className="pl-job" aria-live="polite">
          {installing && <div className="small">{t("pl_installing")}</div>}
          {job.state === "failed" && <div className="err-text small">{t("pl_installFailed")}: {job.error}</div>}
          {job.log.length > 0 && <pre className="pl-log">{job.log.join("\n")}</pre>}
        </div>
      )}
      <div className="pl-foot dim small">
        <span>{p.env.length ? t("pl_needs", { keys: p.env.map((e) => envLabel(e, lang)).join(", ") }) : t("pl_free")}</span>
        {p.machine?.ram_mb && <span>{t("pl_machine", { ram: gb(p.machine.ram_mb), disk: gb(p.machine.disk_mb) })}</span>}
        {p.homepage && (
          <a href={p.homepage} target="_blank" rel="noreferrer">
            {t("pl_homepage")} ↗
          </a>
        )}
        <span className="pl-id num">
          {p.name}
          {p.version && ` · v${p.version}`}
        </span>
      </div>
    </li>
  );
}

type Sys = ReturnType<typeof useSystem>;

// what /api/system says about this computer; "set it up" applies the suggestions (keys found here, installs)
function useSystem(busy: boolean, reload: () => Promise<void>, t: T) {
  const [info, setInfo] = useState<SystemInfo | null>(null);
  const [checking, setChecking] = useState(false);
  const [applying, setApplying] = useState(false);
  const [done, setDone] = useState("");
  const [error, setError] = useState("");

  const check = useCallback(async (fresh: boolean) => {
    setChecking(true);
    try {
      const r = await fetch(`/api/system${fresh ? "?fresh=1" : ""}`);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      setInfo(await r.json());
    } catch (e) {
      setError(String((e as Error).message || e));
    }
    setChecking(false);
  }, []);
  useEffect(() => {
    if (!busy) check(false); // again after installs finish: what's left to set up has changed
  }, [check, busy]);

  const apply = async () => {
    setApplying(true);
    setError("");
    try {
      const r = await fetch("/api/system/apply", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ids: null }),
      });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const d = await r.json();
      const failed = d.results.filter((x: { ok: boolean }) => !x.ok);
      setDone(t("sys_applied", { n: d.results.length - failed.length + d.installing.length }));
      if (failed.length) setError(failed.map((x: { id: string; error: string }) => `${x.id}: ${x.error}`).join("; "));
    } catch (e) {
      setError(String((e as Error).message || e));
    }
    setApplying(false);
    await check(false);
    await reload();
  };
  return { info, checking, applying, done, error, check, apply };
}

// one line on top of the page: the machine in short, logins, and what 开拍 can set up (only when there is something)
function SysStrip({ sys, t, onMore, busy }: { sys: Sys; t: T; onMore: () => void; busy: boolean }) {
  const { info } = sys;
  if (!info) return null;
  const hw = info.hardware;
  const sugText = (s: Suggestion) =>
    s.kind === "plugin_key"
      ? t("sug_plugin_key", { name: s.plugin ?? "", var: s.var })
      : s.kind === "provider_key"
        ? t("sug_provider_key", { name: s.provider ?? "", var: s.var })
        : t("sug_install", { name: s.plugin ?? "", var: s.var });
  const toolsOk = Object.values(info.tools).filter((x) => x.found).length;
  return (
    <div className="pl-sysbar-wrap">
      <div className="pl-sysbar small">
        <b>{t("sys_title")}</b>
        <span>{t("sys_short", { cores: hw.cores, ram: gb(hw.ram_mb), disk: gb(hw.disk_free_mb) })}</span>
        <span>{hw.gpus.length ? hw.gpus.map((g) => `${g.name} (${gb(g.vram_mb)})`).join(", ") : t("sys_noGpuShort")}</span>
        <span className={info.accounts.claude.logged_in ? "ok" : "warn"}>
          {info.accounts.claude.logged_in ? t("sys_claudeShortIn") : t("sys_claudeShortOut")}
        </span>
        <span>{t("sys_toolsShort", { n: toolsOk, all: Object.keys(info.tools).length })}</span>
        <button type="button" className="link" onClick={onMore}>
          {t("sys_details")} ›
        </button>
      </div>
      {info.suggestions.length > 0 && (
        <div className="pl-sug-box">
          <div>
            <b>{t("sys_todoN", { n: info.suggestions.length })}</b>
            <ul className="pl-sug">
              {info.suggestions.map((s) => (
                <li key={s.id} className="small">
                  {sugText(s)} <span className="num dim">{s.masked}</span> <span className="dim">{t("sys_in", { where: s.from })}</span>
                </li>
              ))}
            </ul>
          </div>
          <button className="btn btn-solid btn-small" disabled={sys.applying || busy} onClick={sys.apply}>
            {sys.applying ? t("sys_applying") : t("sys_apply")}
          </button>
        </div>
      )}
      {sys.done && !info.suggestions.length && <p className="small ok">{sys.done}</p>}
      {sys.error && <p className="err-text small">{t("pl_error", { msg: sys.error })}</p>}
    </div>
  );
}

// usage data (lev/telemetry.py): on/off and what is sent
function TelemetryCard({ t }: { t: T }) {
  const [st, setSt] = useState<{ enabled: boolean; uploads: boolean; sent?: number | null } | null>(null);
  useEffect(() => {
    fetch("/api/telemetry").then((r) => r.json()).then(setSt).catch(() => {});
  }, []);
  if (!st) return null;
  const toggle = () =>
    fetch("/api/telemetry", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ enabled: !st.enabled, notified: true }),
    })
      .then((r) => r.json())
      .then(setSt)
      .catch(() => {});
  const when = st.sent ? new Date(st.sent * 1000).toLocaleString() : t("tele_never");
  return (
    <div className="pl-card">
      <h3 className="pl-sys-h">{t("tele_title")}</h3>
      <p className="small">{!st.enabled ? t("tele_off") : st.uploads ? t("tele_on", { when }) : t("tele_source")}</p>
      <p className="small dim">{t("tele_body")}</p>
      <div className="toast-actions">
        <a className="btn btn-line btn-small" href="/api/telemetry/report" target="_blank" rel="noreferrer">
          {t("tele_view")}
        </a>
        <button className="btn btn-line btn-small" onClick={toggle}>
          {st.enabled ? t("tele_turnOff") : t("tele_turnOn")}
        </button>
      </div>
    </div>
  );
}

// the "This computer" tab: hardware, logins, keys found, tools (as small chips; version on hover)
function SysDetail({ sys, t }: { sys: Sys; t: T }) {
  const { info } = sys;
  if (!info) return <p className="dim">{t("loading")}</p>;
  const hw = info.hardware;
  const a = info.accounts;
  return (
    <div className="pl-sys">
      <div className="pl-sys-top">
        <p className="pl-desc">{t("sys_lead")}</p>
        <button className="btn btn-line btn-small" disabled={sys.checking} onClick={() => sys.check(true)}>
          {sys.checking ? t("sys_checking") : t("sys_recheck")}
        </button>
      </div>
      <div className="pl-sys-grid">
        <div className="pl-card">
          <h3 className="pl-sys-h">{t("sys_machine")}</h3>
          <p>{t("sys_hw", { cores: hw.cores, ram: gb(hw.ram_mb), free: gb(hw.ram_free_mb), disk: gb(hw.disk_free_mb) })}</p>
          <p className="small dim">{hw.cpu}</p>
          <p className="small">
            {hw.gpus.length ? t("sys_gpu", { gpus: hw.gpus.map((g) => `${g.name} (${gb(g.vram_mb)})`).join(", ") }) : t("sys_noGpu")}
          </p>
        </div>
        <div className="pl-card">
          <h3 className="pl-sys-h">{t("sys_logins")}</h3>
          <p className={`small ${a.claude.logged_in ? "ok" : "warn"}`}>{a.claude.logged_in ? t("sys_claudeIn") : t("sys_claudeOut")}</p>
          <p className="small dim">
            {!a.codex.installed ? t("sys_codexNone") : a.codex.logged_in ? t("sys_codexIn", { how: a.codex.how ?? "" }) : t("sys_codexOut")}
          </p>
          <h3 className="pl-sys-h">{t("sys_keys")}</h3>
          {info.keys.length === 0 ? (
            <p className="small dim">{t("sys_noKeys")}</p>
          ) : (
            <ul className="pl-tools">
              {info.keys.map((k) => (
                <li key={k.var}>
                  <b className="num">{k.var}</b> <span className="num dim small">{k.masked}</span>
                  <div className="dim small">
                    {k.service} · {t("sys_in", { where: k.from.join(", ") })}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
        <TelemetryCard t={t} />
        <div className="pl-card pl-sys-tools">
          <h3 className="pl-sys-h">{t("sys_tools")}</h3>
          <ul className="pl-chips">
            {Object.entries(info.tools).map(([id, x]) => (
              <li
                key={id}
                className={x.found ? "on" : ""}
                title={x.found ? `${x.version.replace(/ Copyright.*/, "")}${x.on_path ? "" : ` · ${t("sys_offPath")}`}${x.path ? `\n${x.path}` : ""}` : t("sys_missing")}
              >
                <span aria-hidden="true">{x.found ? "✓" : "–"}</span> {id}
                {!x.found && <span className="sr-only">{t("sys_missing")}</span>}
              </li>
            ))}
          </ul>
        </div>
      </div>
      {info.suggestions.length === 0 && <p className="small dim">{t("sys_nothing")}</p>}
    </div>
  );
}
