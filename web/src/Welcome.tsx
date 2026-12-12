// Setup (环境), from the top bar: this computer (/api/system), the model (/api/providers + the model panel), and
// the first-run guide (Guide.tsx), which a new install starts by itself.
import { useEffect, useRef, useState } from "react";
import type { Lang } from "./i18n";
import { GITHUB, type T } from "./common";
import ModelPanel from "./ModelPanel";

type Sys = {
  hardware: { cores: number; ram_mb: number };
  tools: Record<string, { found: boolean; missing?: string[] | null }>;
  accounts: { claude: { logged_in: boolean } };
  hosted?: boolean; // the web version: no computer to check; Claude needs a key
};
type Provider = { id: string; type: string; name: Record<Lang, string>; ready: boolean };
type Providers = { current: { provider: string; model: string }; providers: Provider[] };

function Step({ n, title, ok, children }: { n: number; title: string; ok: boolean | null; children: React.ReactNode }) {
  return (
    <section className={`wel-step ${ok === true ? "is-ok" : ok === false ? "is-warn" : ""}`}>
      <div className="wel-num num" aria-hidden="true">
        {ok === true ? "✓" : n}
      </div>
      <div className="wel-main">
        <h3>{title}</h3>
        {children}
      </div>
    </section>
  );
}

export default function Welcome({ t, lang, onClose, onGuide }: { t: T; lang: Lang; onClose: () => void; onGuide: () => void }) {
  const [sys, setSys] = useState<Sys | null>(null);
  const [prov, setProv] = useState<Providers | null>(null);
  const [modelOpen, setModelOpen] = useState(false);
  const [modelError, setModelError] = useState("");
  const box = useRef<HTMLDivElement>(null);

  const loadProv = () =>
    fetch("/api/providers")
      .then((r) => r.json())
      .then(setProv)
      .catch(() => {});

  useEffect(() => {
    fetch("/api/system")
      .then((r) => r.json())
      .then(setSys)
      .catch(() => {});
    loadProv();
  }, []);

  // Escape closes (not while the model panel is open: it has its own)
  const closeRef = useRef(onClose);
  closeRef.current = onClose;
  useEffect(() => {
    box.current?.querySelector<HTMLElement>("button")?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !modelOpen) closeRef.current();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [modelOpen]);

  const pickModel = async (provider: string, model: string) => {
    setModelError("");
    const r = await fetch("/api/providers/select", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ provider, model }),
    }).catch(() => null);
    if (!r?.ok) return setModelError(r ? String((await r.json().catch(() => ({})))?.detail ?? "") || t("wel_failed") : t("wel_failed"));
    setModelOpen(false);
    loadProv();
  };

  // step 1: ffmpeg is the one thing 开拍 can't work without
  const ff = sys?.tools.ffmpeg;
  const hosted = !!sys?.hosted;
  const ffOk = sys ? hosted || (!!ff?.found && !(ff.missing ?? []).length) : null;
  // step 2: the chosen provider can run (Claude: logged in on this computer; others: key + address)
  const cur = prov?.providers.find((p) => p.id === prov.current.provider);
  const modelOk = !prov || !sys ? null : cur ? (cur.type === "claude" && !hosted ? sys.accounts.claude.logged_in : cur.ready) : false;

  return (
    <div className="modal-bg" onClick={onClose}>
      <div
        className="modal wel"
        ref={box}
        role="dialog"
        aria-modal="true"
        aria-labelledby="wel-title"
        onClick={(e) => e.stopPropagation()}
      >
        <h2 className="display" id="wel-title">
          {t("wel_title")}
        </h2>
        <p className="dim small">{t("wel_intro")}</p>

        <div className="modal-body wel-steps">
          {!hosted && (
          <Step n={1} title={t("wel_computer")} ok={ffOk}>
            {!sys ? (
              <p className="dim small">{t("wel_checking")}</p>
            ) : (
              <p className="small">
                {!ff?.found
                  ? t("wel_noFfmpeg")
                  : (ff.missing ?? []).length
                    ? t("wel_ffmpegMissing", { what: (ff.missing ?? []).join(", ") })
                    : t("wel_ffmpegOk")}{" "}
                <span className="dim">{t("wel_hw", { cores: sys.hardware.cores, ram: (sys.hardware.ram_mb / 1024).toFixed(1) })}</span>{" "}
                <a href="/?page=plugins">{t("wel_details")} ›</a>
              </p>
            )}
          </Step>
          )}

          <Step n={hosted ? 1 : 2} title={t("wel_model")} ok={modelOk}>
            {cur && (
              <p className="small">
                {t("wel_using", { name: cur.name[lang] ?? cur.id, model: prov?.current.model || t("modelDefault") })}{" "}
                {modelOk === false && (
                  <span className="wel-warn">{cur.type === "claude" && !hosted ? t("wel_claudeLogin") : t("wel_needKey")}</span>
                )}
              </p>
            )}
            <button className="btn btn-line btn-small" onClick={() => setModelOpen(true)}>
              {modelOk ? t("wel_changeModel") : t("wel_setModel")}
            </button>
          </Step>

          <Step n={hosted ? 2 : 3} title={t("wel_guide")} ok={null}>
            <p className="small">{t("wel_guideAbout")}</p>
            <button className="btn btn-solid btn-small" onClick={onGuide}>
              {t("wel_guideStart")}
            </button>
          </Step>
        </div>

        {hosted && (
          <p className="dim small">
            {t("wel_selfHost")}{" "}
            <a href={GITHUB} target="_blank" rel="noreferrer">
              GitHub ↗
            </a>
          </p>
        )}
        <div className="wel-foot">
          <span className="dim small">{t("wel_later")}</span>
          <button className="btn btn-line btn-small" onClick={onClose}>
            {modelOk && ffOk ? t("wel_done") : t("wel_skip")}
          </button>
        </div>
      </div>
      {modelOpen && (
        <div onClick={(e) => e.stopPropagation()}>
          <ModelPanel
            t={t}
            lang={lang}
            using={{ provider: prov?.current.provider, model: prov?.current.model }}
            error={modelError}
            onUse={(p, m) => pickModel(p, m)}
            onClose={() => setModelOpen(false)}
          />
        </div>
      )}
    </div>
  );
}
