// Two simple pages from the sidebar (Side.tsx):
// "/?page=works": every finished video of every project (lev/works.py via /api/works), newest first; a card opens
// its project. "/?page=ideas": the ideas (Ideas.tsx); "Make one like this" goes to the home page with the idea chosen.
import { navigate } from "./nav";
import { useEffect, useMemo, useState } from "react";
import Shell from "./Shell";
import { coverUrl, type Work } from "./Stage";
import { IdeaCards, useIdeas } from "./Ideas";
import { initialLang, translator, type Lang } from "./i18n";
import { fileUrl, fmtWhen } from "./common";

/** Finished videos as cards: the cover, playing muted under the pointer; a click opens the project. */
export function WorkCards({ works }: { works: Work[] }) {
  return (
    <ul className="work-cards">
      {works.map((w) => (
        <li key={`${w.project}/${w.file}`}>
          <a className="work-card" href={`/?p=${encodeURIComponent(w.project)}&work=${encodeURIComponent(w.id)}`} title={`${w.title} · ${w.project_name}`}>
            <div className="work-card-pic">
              <video
                src={fileUrl(w.project, w.file)}
                poster={coverUrl(w)}
                muted
                loop
                playsInline
                preload="none"
                onMouseEnter={(e) => void e.currentTarget.play().catch(() => {})}
                onMouseLeave={(e) => e.currentTarget.pause()}
              />
            </div>
            <div className="work-card-body">
              <span className="work-card-name">{w.title || w.project_name}</span>
              <span className="dim small num">{fmtWhen(w.created)}</span>
            </div>
          </a>
        </li>
      ))}
    </ul>
  );
}

function usePage() {
  const [lang, setLang] = useState<Lang>(initialLang);
  const t = useMemo(() => translator(lang), [lang]);
  const onLang = (l: Lang) => {
    setLang(l);
    localStorage.setItem("lev.lang", l);
  };
  return { lang, t, onLang };
}

export function WorksPage() {
  const { lang, t, onLang } = usePage();
  const [works, setWorks] = useState<Work[] | null>(null);
  useEffect(() => {
    fetch("/api/works")
      .then((r) => r.json())
      .then((r) => setWorks(r.works ?? []))
      .catch(() => setWorks([]));
  }, []);
  return (
    <Shell t={t} lang={lang} onLang={onLang} page="home">
      <main className="home pl-page">
        <header className="pl-head">
          <h1 className="display">{t("side_works")}</h1>
          <p className="pl-lead">{t("wkp_lead")}</p>
        </header>
        {works === null ? <p className="dim">{t("loading")}</p> : works.length === 0 ? <p className="dim">{t("wkp_none")}</p> : <WorkCards works={works} />}
      </main>
    </Shell>
  );
}

export function IdeasPage() {
  const { lang, t, onLang } = usePage();
  const ideas = useIdeas();
  return (
    <Shell t={t} lang={lang} onLang={onLang} page="home">
      <main className="home pl-page">
        {ideas === null && <p className="dim">{t("loading")}</p>}
        <IdeaCards ideas={ideas} t={t} lang={lang} onPick={(i) => navigate(`/?idea=${encodeURIComponent(i.id)}`)} />
      </main>
    </Shell>
  );
}
