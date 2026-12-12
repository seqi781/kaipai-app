// Ideas (their page is in Pages.tsx): the kinds of video 开拍 can make (lev/ideas.py via /api/ideas). Each card: its
// example video, what it makes, what you bring, which plugins this computer still lacks, and two buttons.
// "Try it once": the request goes into the start box (Home.tsx) and the project remembers the idea when it starts,
// so its finished videos are tagged with it. "Keep": the idea becomes a workflow of the user's own (/api/ideas/keep),
// to change and run again; the card then says which workflow. An idea is shared, a workflow is yours.
import { useEffect, useState } from "react";
import { fileUrl, thumbUrl, type T } from "./common";
import { useLimited } from "./SelfHost";
import "./ideas.css";

export type Idea = {
  id: string;
  i18n: Record<string, { name: string; about?: string; needs?: string; request: string }>;
  source: "site" | "builtin" | "plugin" | "shared" | "workflow";
  plugin?: string | null;
  workflow?: string;
  missing: string[];
  sample?: { project: string; file: string } | null;
  sample_file?: string | null; // a shared idea brings its own example (/api/ideas/sample)
  kept?: string[]; // the user's workflows kept from it
};

export const ideaText = (i: Idea, lang: string) => i.i18n[lang] ?? i.i18n.en ?? Object.values(i.i18n)[0];

export function useIdeas() {
  const [ideas, setIdeas] = useState<Idea[] | null>(null);
  useEffect(() => {
    fetch("/api/ideas")
      .then((r) => r.json())
      .then((r) => setIdeas(r.ideas ?? []))
      .catch(() => setIdeas([]));
  }, []);
  return ideas;
}

// "remotion (not installed; it is in the plugin market)" -> "remotion"
const plugName = (s: string) => s.replace(/\s*\(.*$/, "");

export function IdeaCards({ ideas, t, lang, onPick }: { ideas: Idea[] | null; t: T; lang: string; onPick: (i: Idea) => void }) {
  const limited = useLimited(); // hosted, not an admin: no workflows or plugins (SelfHost.tsx)
  // kept just now, or why it couldn't be: idea id -> workflow name / the error
  const [kept, setKept] = useState<Record<string, string>>({});
  const [failed, setFailed] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState("");
  const keep = async (i: Idea) => {
    setBusy(i.id);
    setFailed((x) => ({ ...x, [i.id]: "" }));
    const r = await fetch("/api/ideas/keep", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id: i.id, lang }),
    }).catch(() => null);
    setBusy("");
    const body = r ? await r.json().catch(() => ({})) : {};
    if (r?.ok) setKept((x) => ({ ...x, [i.id]: body.workflow }));
    else setFailed((x) => ({ ...x, [i.id]: body.detail || t("id_keepFailed") }));
  };
  if (!ideas?.length) return null;
  return (
    <section className="ideas" id="ideas" aria-labelledby="ideas-h">
      <div className="sec-h">
        <h2 id="ideas-h" className="display">
          {t("id_title")}
        </h2>
        <p className="dim">{t("id_lead")}</p>
      </div>
      <ul className="idea-grid">
        {ideas.map((i) => {
          const x = ideaText(i, lang);
          return (
            <li key={i.id} className="idea">
              <div className="idea-pic">
                {i.sample || i.sample_file ? (
                  <video
                    src={i.sample ? fileUrl(i.sample.project, i.sample.file) : `/api/ideas/sample?id=${encodeURIComponent(i.id)}`}
                    poster={i.sample ? thumbUrl(i.sample.project, i.sample.file) : undefined}
                    muted
                    loop
                    playsInline
                    preload={i.sample ? "none" : "metadata"}
                    onMouseEnter={(e) => void e.currentTarget.play().catch(() => {})}
                    onMouseLeave={(e) => e.currentTarget.pause()}
                    onFocus={(e) => void e.currentTarget.play().catch(() => {})}
                    onBlur={(e) => e.currentTarget.pause()}
                    tabIndex={0}
                    aria-label={x.name}
                  />
                ) : (
                  <span className="idea-ph display" aria-hidden="true">
                    {x.name}
                  </span>
                )}
                {i.source === "workflow" && <span className="tag idea-tag">{t("id_workflow")}</span>}
                {i.source === "shared" && <span className="tag idea-tag">{t("id_shared")}</span>}
              </div>
              <div className="idea-body">
                <h3 className="idea-name">{x.name}</h3>
                {x.about && <p className="idea-about">{x.about}</p>}
                {x.needs && <p className="idea-needs dim small">{t("id_needs", { x: x.needs })}</p>}
                {i.missing.length > 0 && (
                  <p className="idea-missing small">
                    {t("id_missing", { x: i.missing.map(plugName).join(", ") })}{" "}
                    {!limited && <a href="/?page=plugins#market">{t("id_getPlugins")}</a>}
                  </p>
                )}
              </div>
              <div className="idea-acts">
                <button type="button" className="btn btn-solid btn-small" onClick={() => onPick(i)}>
                  {t("id_same")}
                </button>
                {limited ? null : i.workflow ? (
                  <a className="btn btn-line btn-small" href="/?page=workflows">
                    {t("id_run")}
                  </a>
                ) : (
                  <button type="button" className="btn btn-line btn-small" disabled={busy === i.id} onClick={() => keep(i)}>
                    {busy === i.id ? t("id_keeping") : t("id_keep")}
                  </button>
                )}
                {!limited && (kept[i.id] || (i.kept ?? []).length > 0) && (
                  <p className="idea-kept dim small">
                    {t("id_kept", { x: [...new Set([...(i.kept ?? []), ...(kept[i.id] ? [kept[i.id]] : [])])].join(", ") })}{" "}
                    <a href="/?page=workflows">{t("id_toWorkflows")}</a>
                  </p>
                )}
                {failed[i.id] && <p className="idea-kept err-text small">{failed[i.id]}</p>}
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
