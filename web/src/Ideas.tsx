// Ideas on the home page (#ideas): the kinds of video 开拍 can make (lev/ideas.py via /api/ideas). Each card: its
// example video (a finished video set as its sample), what it makes, what you bring, which plugins this computer
// still lacks, and "Make one like this": the request goes into the start box above (Home.tsx) and the project
// remembers the idea when it starts, so its finished videos are tagged with it. A saved workflow listed as an idea
// runs on the Workflows page instead.
import { useEffect, useState } from "react";
import { fileUrl, thumbUrl, type T } from "./common";
import "./ideas.css";

export type Idea = {
  id: string;
  i18n: Record<string, { name: string; about?: string; needs?: string; request: string }>;
  source: "builtin" | "plugin" | "workflow";
  plugin?: string | null;
  workflow?: string;
  missing: string[];
  sample?: { project: string; file: string } | null;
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
                {i.sample ? (
                  <video
                    src={fileUrl(i.sample.project, i.sample.file)}
                    poster={thumbUrl(i.sample.project, i.sample.file)}
                    muted
                    loop
                    playsInline
                    preload="none"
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
              </div>
              <div className="idea-body">
                <h3 className="idea-name">{x.name}</h3>
                {x.about && <p className="idea-about">{x.about}</p>}
                {x.needs && <p className="idea-needs dim small">{t("id_needs", { x: x.needs })}</p>}
                {i.missing.length > 0 && (
                  <p className="idea-missing small">
                    {t("id_missing", { x: i.missing.map(plugName).join(", ") })}{" "}
                    <a href="/?page=plugins#market">{t("id_getPlugins")}</a>
                  </p>
                )}
              </div>
              <div className="idea-acts">
                {i.workflow ? (
                  <a className="btn btn-line btn-small" href="/?page=workflows">
                    {t("id_run")}
                  </a>
                ) : (
                  <button type="button" className="btn btn-solid btn-small" onClick={() => onPick(i)}>
                    {t("id_same")}
                  </button>
                )}
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
