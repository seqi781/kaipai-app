// A project's finished videos (lev/works.py via /api/works?project=…), apart from the cut versions (the drafts):
// the monitor switches between "Cut versions" and "Finished · n" (no longer shown anywhere; the shelf, Shelf.tsx, lists them now). Cards in groups (episodes, versions
// for other platforms; the agent sets them), newest first; a card plays the video in the monitor with its
// publishing copy. "⋯" on a card: show it as an idea's example (the home page plays it) or say it isn't one.
import { useEffect, useState, type CSSProperties } from "react";
import { coverUrl, type Work } from "./Stage";
import { fileUrl, fmtDur, type T } from "./common";
import "./works.css";

export type ProjectWork = Omit<Work, "project" | "project_name"> & { sample_of?: string | null };
type Idea = { id: string; i18n: Record<string, { name: string }>; missing: string[] };

/** The project's finished videos; asks again when `key` changes (the output folder changed). */
export function useWorks(project: string, key: string) {
  const [works, setWorks] = useState<ProjectWork[]>([]);
  const [loaded, setLoaded] = useState(false);
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!project) return;
    let off = false;
    fetch(`/api/works?project=${encodeURIComponent(project)}`)
      .then((r) => (r.ok ? r.json() : { works: [] }))
      .then((r) => !off && (setWorks(r.works ?? []), setLoaded(true)))
      .catch(() => !off && setLoaded(true));
    return () => {
      off = true;
    };
  }, [project, key, n]);
  return { works, loaded, reload: () => setN((x) => x + 1) };
}

const ratio = (aspect?: string | null) => {
  const m = /^(\d+):(\d+)$/.exec(aspect ?? "");
  return m ? `${m[1]} / ${m[2]}` : "16 / 9";
};

export function WorksShelf({
  project,
  works,
  t,
  lang,
  onOpen,
  onChanged,
}: {
  project: string;
  works: ProjectWork[];
  t: T;
  lang: string;
  onOpen: (w: ProjectWork) => void;
  onChanged: () => void;
}) {
  const [ideas, setIdeas] = useState<Idea[] | null>(null);
  const [menu, setMenu] = useState<string | null>(null);
  const [err, setErr] = useState("");
  useEffect(() => {
    if (menu && ideas === null)
      fetch("/api/ideas")
        .then((r) => r.json())
        .then((r) => setIdeas(r.ideas ?? []))
        .catch(() => setIdeas([]));
  }, [menu, ideas]);
  const ideaName = (id?: string | null) => {
    const i = ideas?.find((x) => x.id === id);
    return i ? (i.i18n[lang] ?? i.i18n.en)?.name ?? id : id;
  };
  useEffect(() => {
    if (!ideas && works.some((w) => w.sample_of))
      fetch("/api/ideas")
        .then((r) => r.json())
        .then((r) => setIdeas(r.ideas ?? []))
        .catch(() => {});
  }, [works, ideas]);

  const change = async (w: ProjectWork, body: Record<string, unknown>) => {
    setErr("");
    const r = await fetch(`/api/works?project=${encodeURIComponent(project)}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ video: w.id, ...body }),
    }).catch(() => null);
    if (!r?.ok) setErr(t("wk_failed", { e: r ? ((await r.json().catch(() => ({}))).detail ?? r.status) : "—" }));
    setMenu(null);
    onChanged();
  };

  // groups in the order of their newest video; the ungrouped ones last
  const groups: [string | null, ProjectWork[]][] = [];
  for (const w of works) {
    const g = w.group ?? null;
    const at = groups.find(([k]) => k === g);
    if (at) at[1].push(w);
    else groups.push([g, [w]]);
  }
  groups.sort((a, b) => (a[0] === null ? 1 : 0) - (b[0] === null ? 1 : 0));
  const named = groups.some(([g]) => g !== null);

  return (
    <div className="wk" role="region" aria-label={t("wk_label")}>
      {err && <p className="wk-err" role="alert">{err}</p>}
      {groups.map(([g, list]) => (
        <section key={g ?? "-"} className="wk-group">
          {named && <h3 className="wk-gh">{g ?? t("wk_ungrouped")}</h3>}
          <ul className="wk-grid">
            {list.map((w) => (
              <li key={w.id} className="wk-card">
                <button
                  type="button"
                  className="wk-pic"
                  style={{ "--ar": ratio(w.aspect) } as CSSProperties}
                  onClick={() => onOpen(w)}
                  aria-label={t("reelPlayThis", { title: w.title })}
                >
                  <img src={coverUrl({ project, file: w.file, cover: w.cover })} alt="" loading="lazy" decoding="async" />
                  {w.duration ? <span className="wk-dur num">{fmtDur(w.duration)}</span> : null}
                </button>
                <div className="wk-text">
                  <p className="wk-title" title={w.file}>
                    {w.title}
                  </p>
                  <p className="wk-meta num">
                    {[w.aspect, w.copy && t("wk_hasCopy")].filter(Boolean).join(" · ")}
                    {w.sample_of && <span className="wk-badge">{t("wk_sampleOf", { idea: ideaName(w.sample_of) ?? "" })}</span>}
                  </p>
                </div>
                <div className="wk-acts">
                  <a className="wk-act" href={fileUrl(project, w.file, true)} title={t("download")} aria-label={t("download")}>
                    ↓
                  </a>
                  <button
                    type="button"
                    className="wk-act"
                    aria-expanded={menu === w.id}
                    aria-label={t("wk_more")}
                    title={t("wk_more")}
                    onClick={() => setMenu(menu === w.id ? null : w.id)}
                  >
                    ⋯
                  </button>
                </div>
                {menu === w.id && (
                  <div className="wk-menu">
                    <label>
                      {t("wk_setSample")}
                      <select
                        value=""
                        onChange={(e) => e.target.value && change(w, { sample: e.target.value, idea: e.target.value })}
                      >
                        <option value="">{ideas === null ? "…" : t("wk_pickIdea")}</option>
                        {(ideas ?? []).map((i) => (
                          <option key={i.id} value={i.id}>
                            {(i.i18n[lang] ?? i.i18n.en)?.name ?? i.id}
                          </option>
                        ))}
                      </select>
                    </label>
                    {w.sample_of && (
                      <button type="button" className="btn btn-line btn-small" onClick={() => change(w, { sample: false })}>
                        {t("wk_unsample")}
                      </button>
                    )}
                    <button type="button" className="btn btn-line btn-small" onClick={() => change(w, { final: false })}>
                      {t("wk_notFinal")}
                    </button>
                  </div>
                )}
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
