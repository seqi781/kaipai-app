// Knowledge page (/?page=knowledge[&note=<id>]): the video craft knowledge base as a map like Obsidian's graph view.
// Every note is a dot coloured by its topic, lines join notes that link to each other, rings are the open-source
// repos the notes draw on. Click a dot to read the note on the right and follow its links; search finds notes and
// the downloaded sources. The kernel is lev/knowledge.py; this page only calls /api/knowledge/*; the map itself is
// knowledgeMap.ts.
import { useCallback, useEffect, useMemo, useRef, useState, type MouseEvent } from "react";
import Shell from "./Shell";
import Markdown from "./Markdown";
import "./knowledge.css";
import { initialLang, translator, type Lang } from "./i18n";
import type { T } from "./common";
import { KnowledgeMap, type MapColors } from "./knowledgeMap";

type GNode = {
  id: string;
  label: string;
  topic: string;
  kind: "note" | "source";
  degree: number;
  origin?: string;
  tags?: string[];
  license?: string | null;
  about?: string;
  url?: string;
  fetched?: boolean;
};
type GLink = { source: string; target: string; kind: "link" | "source" };
type Topic = { id: string; name: string; color: string; notes: number };
type Graph = {
  nodes: GNode[];
  links: GLink[];
  topics: Topic[];
  notes: number;
  sources: { listed: number; fetched: number };
};
type Ref = { id: string; title: string; topic: string };
type NoteDoc = {
  kind: "note";
  id: string;
  title: string;
  topic: string;
  topic_name: string;
  tags: string[];
  sources: string[];
  origin: string;
  text: string;
  links: Ref[];
  backlinks: Ref[];
};
type SourceDoc = { kind: "source"; id: string; title: string; repo: string; license?: string | null; text: string };
type Hit = { kind: "note" | "source"; ref: string; title: string; topic: string; snippet: string };

const LINK = /\[\[([^\]|#\n]+)(?:#[^\]|\n]*)?(?:\|([^\]\n]*))?\]\]/g;

// [[id]] / [[id|text]] -> a link the panel catches (#kb:id); unknown ids stay plain text
function linkify(text: string, titles: Map<string, string>) {
  return text.replace(LINK, (_m, id: string, label?: string) => {
    const k = id.trim().toLowerCase();
    const shown = ((label ?? "").trim() || titles.get(k) || id).replace(/[[\]]/g, "");
    return titles.has(k) ? `[${shown}](#kb:${k})` : shown;
  });
}

// the topic colours are made for dark backgrounds: on light themes take them darker
function shade(hex: string, f: number) {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex.trim());
  if (!m) return hex;
  const v = parseInt(m[1], 16);
  const ch = [(v >> 16) & 255, (v >> 8) & 255, v & 255].map((c) => Math.round(c * (1 - f)));
  return `rgb(${ch[0]} ${ch[1]} ${ch[2]})`;
}

function lightness(color: string) {
  const el = document.createElement("span");
  el.style.color = color;
  document.body.appendChild(el);
  const rgb = getComputedStyle(el).color.match(/[\d.]+/g)?.map(Number) ?? [0, 0, 0];
  el.remove();
  return (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;
}

function readColors(topics: Topic[]): MapColors {
  const cs = getComputedStyle(document.documentElement);
  const v = (name: string, fallback: string) => cs.getPropertyValue(name).trim() || fallback;
  const bg = v("--night", "#070a16");
  const light = lightness(bg) > 0.5;
  return {
    bg,
    ink: v("--night-prose", "#dfe4fb"),
    faint: v("--night-faint", "#8b94bb"),
    line: v("--night-faint", "#8b94bb"),
    accent: light ? v("--blue", "#1534d1") : v("--blue-ink", "#cfd8ff"),
    source: v("--night-faint", "#8b94bb"),
    topics: Object.fromEntries(topics.map((tp) => [tp.id, light ? shade(tp.color, 0.32) : tp.color])),
    font: getComputedStyle(document.body).fontFamily || "sans-serif",
  };
}

function useThemeTick() {
  const [tick, setTick] = useState(0);
  useEffect(() => {
    const mo = new MutationObserver(() => setTick((x) => x + 1));
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme", "class", "style"] });
    return () => mo.disconnect();
  }, []);
  return tick;
}

export default function Knowledge() {
  const [lang, setLang] = useState<Lang>(initialLang);
  const t = useMemo(() => translator(lang), [lang]);
  const [graph, setGraph] = useState<Graph | null>(null);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState(() => new URLSearchParams(location.search).get("note") ?? "");
  const [doc, setDoc] = useState<NoteDoc | SourceDoc | null>(null);
  const [docError, setDocError] = useState("");
  const [hidden, setHidden] = useState<Set<string>>(() => new Set());
  const [showSources, setShowSources] = useState(true);
  const [query, setQuery] = useState("");
  const [hits, setHits] = useState<Hit[] | null>(null);
  const [searching, setSearching] = useState(false);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const mapRef = useRef<KnowledgeMap | null>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const themeTick = useThemeTick();

  const load = useCallback(async () => {
    try {
      const r = await fetch(`/api/knowledge/graph?lang=${lang}`);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      setGraph(await r.json());
      setError("");
    } catch (e) {
      setError(String((e as Error).message || e));
    }
  }, [lang]);
  useEffect(() => {
    load();
    const onShow = () => document.visibilityState === "visible" && load();
    document.addEventListener("visibilitychange", onShow);
    return () => document.removeEventListener("visibilitychange", onShow);
  }, [load]);

  const byId = useMemo(() => new Map((graph?.nodes ?? []).map((n) => [n.id, n])), [graph]);
  const titles = useMemo(
    () => new Map((graph?.nodes ?? []).filter((n) => n.kind === "note").map((n) => [n.id, n.label])),
    [graph],
  );
  const topicOf = useMemo(() => new Map((graph?.topics ?? []).map((tp) => [tp.id, tp])), [graph]);

  // the map: made once, fed the data, the state and the theme's colours
  useEffect(() => {
    if (!canvasRef.current || !graph) return;
    if (!mapRef.current) mapRef.current = new KnowledgeMap(canvasRef.current, readColors(graph.topics));
    mapRef.current.setData(graph.nodes, graph.links, graph.topics.map((tp) => tp.id));
  }, [graph]);
  useEffect(() => () => mapRef.current?.destroy(), []);
  useEffect(() => {
    if (graph) mapRef.current?.setColors(readColors(graph.topics));
  }, [themeTick, graph]);

  const select = useCallback((id: string) => {
    setSelected(id);
    const u = new URL(location.href);
    if (id) u.searchParams.set("note", id);
    else u.searchParams.delete("note");
    history.replaceState(null, "", u);
    panelRef.current?.scrollTo({ top: 0 });
  }, []);
  useEffect(() => {
    if (mapRef.current) mapRef.current.onSelect = select;
  }, [select, graph]);

  // the map's dot for what is open: a note, a repo (src:owner/repo) or a repo's file (owner/repo/path)
  const mapId = selected.startsWith("src:") || byId.has(selected)
    ? selected
    : selected.split("/").length > 2
      ? `src:${selected.split("/").slice(0, 2).join("/")}`
      : "";

  // matches of the search among the dots (titles, ids, tags), lit on the map while typing
  const matches = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q || !graph) return null;
    return new Set(
      graph.nodes
        .filter((n) => n.label.toLowerCase().includes(q) || n.id.includes(q) || (n.tags ?? []).some((x) => x.toLowerCase().includes(q)))
        .map((n) => n.id),
    );
  }, [query, graph]);

  useEffect(() => {
    mapRef.current?.setState({ selected: mapId, hidden, showSources, matches });
  }, [mapId, hidden, showSources, matches, graph]);
  useEffect(() => {
    if (mapId) mapRef.current?.reveal(mapId);
  }, [mapId]);

  // full-text search (notes and the downloaded sources), a moment after typing stops
  useEffect(() => {
    const q = query.trim();
    if (q.length < 2) {
      setHits(null);
      return;
    }
    setSearching(true);
    const ctl = new AbortController();
    const id = window.setTimeout(() => {
      fetch(`/api/knowledge/search?q=${encodeURIComponent(q)}&lang=${lang}`, { signal: ctl.signal })
        .then((r) => r.json())
        .then((x) => setHits(x.results ?? []))
        .catch(() => {})
        .finally(() => setSearching(false));
    }, 260);
    return () => {
      clearTimeout(id);
      ctl.abort();
    };
  }, [query, lang]);

  // what the panel shows
  useEffect(() => {
    setDocError("");
    if (!selected || selected.startsWith("src:")) {
      setDoc(null);
      return;
    }
    const ctl = new AbortController();
    fetch(`/api/knowledge/note?ref=${encodeURIComponent(selected)}&lang=${lang}`, { signal: ctl.signal })
      .then(async (r) => {
        if (!r.ok) throw new Error((await r.json().catch(() => ({})))?.detail || `HTTP ${r.status}`);
        return r.json();
      })
      .then(setDoc)
      .catch((e) => {
        if ((e as Error).name !== "AbortError") {
          setDoc(null);
          setDocError(String((e as Error).message || e));
        }
      });
    return () => ctl.abort();
  }, [selected, lang]);

  const switchLang = (l: Lang) => {
    setLang(l);
    localStorage.setItem("lev.lang", l);
  };

  const onBodyClick = (e: MouseEvent) => {
    const a = (e.target as HTMLElement).closest("a");
    if (!a) return;
    const href = a.getAttribute("href") ?? "";
    if (href.startsWith("#kb:")) {
      e.preventDefault();
      select(href.slice(4));
    } else if (/^https?:\/\//.test(href)) {
      e.preventDefault();
      window.open(href, "_blank", "noopener,noreferrer");
    } else {
      e.preventDefault(); // relative links of a downloaded file lead nowhere here
    }
  };

  const toggleTopic = (id: string) =>
    setHidden((h) => {
      const n = new Set(h);
      if (n.has(id)) n.delete(id);
      else n.add(id);
      return n;
    });

  const srcNode = selected.startsWith("src:") ? byId.get(selected) : undefined;

  return (
    <Shell t={t} lang={lang} onLang={switchLang} page="home">
      <main className="kb">
        <div className="kb-map">
          <canvas ref={canvasRef} className="kb-canvas" role="img" aria-label={t("kb_mapLabel")} />
          <div className="kb-tools">
            <div className="kb-search">
              <input
                type="search"
                value={query}
                placeholder={t("kb_search")}
                aria-label={t("kb_search")}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Escape" && setQuery("")}
              />
              {hits && (
                <ul className="kb-hits" aria-live="polite">
                  {hits.length === 0 && !searching && <li className="dim kb-hit-none">{t("kb_nothing")}</li>}
                  {hits.map((h) => (
                    <li key={`${h.kind}:${h.ref}`}>
                      <button
                        className="kb-hit"
                        onClick={() => {
                          select(h.ref);
                          if (window.matchMedia("(max-width: 860px)").matches) setQuery("");
                        }}
                      >
                        <span className="kb-hit-h">
                          {h.kind === "note" ? (
                            <i className="kb-dot" style={{ background: topicOf.get(h.topic)?.color }} />
                          ) : (
                            <i className="kb-ring" />
                          )}
                          <b>{h.kind === "note" ? h.title : h.ref}</b>
                          {h.kind === "source" && <span className="kb-tag">{t("kb_source")}</span>}
                        </span>
                        <span className="kb-hit-s">{h.snippet}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <div className="kb-zoom" role="group" aria-label={t("kb_view")}>
              <button className="btn btn-line btn-small" onClick={() => mapRef.current?.zoomBy(1.4)} aria-label={t("kb_zoomIn")}>
                +
              </button>
              <button className="btn btn-line btn-small" onClick={() => mapRef.current?.zoomBy(1 / 1.4)} aria-label={t("kb_zoomOut")}>
                −
              </button>
              <button className="btn btn-line btn-small" onClick={() => mapRef.current?.fit()}>
                {t("kb_fit")}
              </button>
            </div>
          </div>
          {graph && (
            <div className="kb-legend" role="group" aria-label={t("kb_topics")}>
              {graph.topics
                .filter((tp) => tp.notes > 0)
                .map((tp) => (
                  <button
                    key={tp.id}
                    className="kb-chip"
                    aria-pressed={!hidden.has(tp.id)}
                    onClick={() => toggleTopic(tp.id)}
                    title={t("kb_toggle")}
                  >
                    <i className="kb-dot" style={{ background: tp.color }} />
                    {tp.name}
                    <span className="num dim">{tp.notes}</span>
                  </button>
                ))}
              {graph.nodes.some((n) => n.kind === "source") && (
                <button className="kb-chip" aria-pressed={showSources} onClick={() => setShowSources((x) => !x)}>
                  <i className="kb-ring" />
                  {t("kb_sources")}
                  <span className="num dim">{graph.nodes.filter((n) => n.kind === "source").length}</span>
                </button>
              )}
            </div>
          )}
          {!graph && !error && <p className="kb-status dim">{t("loading")}</p>}
          {error && (
            <p className="kb-status err-text" role="alert">
              {error}
            </p>
          )}
          {graph && graph.notes === 0 && <p className="kb-status dim">{t("kb_empty")}</p>}
        </div>

        <aside className="kb-panel" ref={panelRef} aria-live="polite" onClick={onBodyClick}>
          {selected && (
            <button className="link kb-back" onClick={() => select("")}>
              ← {t("kb_index")}
            </button>
          )}
          {!selected && graph && <Index t={t} graph={graph} onOpen={select} />}
          {docError && <p className="err-text">{docError}</p>}
          {srcNode && <RepoView t={t} node={srcNode} graph={graph} byId={byId} onOpen={select} />}
          {doc?.kind === "note" && (
            <article className="kb-note">
              <header>
                <p className="kb-meta">
                  <i className="kb-dot" style={{ background: topicOf.get(doc.topic)?.color }} />
                  {doc.topic_name}
                  {doc.origin === "user" && <span className="kb-tag">{t("kb_yours")}</span>}
                </p>
                <h1 className="display">{doc.title}</h1>
                {doc.tags.length > 0 && (
                  <p className="kb-tags">
                    {doc.tags.map((x) => (
                      <span key={x}>#{x}</span>
                    ))}
                  </p>
                )}
              </header>
              <Markdown text={linkify(doc.text, titles)} />
              <RefList t={t} title={t("kb_links")} refs={doc.links} topicOf={topicOf} onOpen={select} />
              <RefList t={t} title={t("kb_backlinks")} refs={doc.backlinks} topicOf={topicOf} onOpen={select} />
              {doc.sources.length > 0 && (
                <section className="kb-refs">
                  <h2>{t("kb_from")}</h2>
                  <ul>
                    {doc.sources.map((s) => {
                      const repo = s.split("/").slice(0, 2).join("/");
                      return (
                        <li key={s}>
                          <button className="kb-ref" onClick={() => select(s.split("/").length > 2 ? s : `src:${repo}`)}>
                            <i className="kb-ring" />
                            {s}
                          </button>
                        </li>
                      );
                    })}
                  </ul>
                </section>
              )}
            </article>
          )}
          {doc?.kind === "source" && (
            <article className="kb-note kb-file">
              <header>
                <p className="kb-meta">
                  <i className="kb-ring" />
                  {t("kb_sourceFile")}
                  {doc.license && <span className="kb-tag">{doc.license}</span>}
                </p>
                <h1 className="kb-file-h">{doc.id}</h1>
                <p className="dim small">{t("kb_learnOnly")}</p>
                <p className="small">
                  <a href={`https://github.com/${doc.repo}`} target="_blank" rel="noreferrer">
                    {t("kb_github")} ↗
                  </a>
                </p>
              </header>
              <Markdown text={doc.text.replace(/!\[[^\]]*\]\([^)]*\)/g, "")} />
            </article>
          )}
        </aside>
      </main>
    </Shell>
  );
}

function Index({ t, graph, onOpen }: { t: T; graph: Graph; onOpen: (id: string) => void }) {
  const notes = graph.nodes.filter((n) => n.kind === "note");
  return (
    <div className="kb-index">
      <h1 className="display">{t("kb_title")}</h1>
      <p className="kb-lead">{t("kb_lead", { sources: graph.sources.listed })}</p>
      <p className="dim small">
        {t("kb_counts", { notes: graph.notes, fetched: graph.sources.fetched, listed: graph.sources.listed })}
      </p>
      <p className="dim small">{t("kb_how")}</p>
      {graph.topics
        .filter((tp) => tp.notes > 0)
        .map((tp) => {
          const items = notes
            .filter((n) => n.topic === tp.id)
            .sort((a, b) => (b.id.endsWith("-overview") ? 1 : 0) - (a.id.endsWith("-overview") ? 1 : 0) || a.label.localeCompare(b.label));
          return (
            <section key={tp.id} className="kb-topic">
              <h2>
                <i className="kb-dot" style={{ background: tp.color }} />
                {tp.name}
                <span className="num dim">{tp.notes}</span>
              </h2>
              <ul>
                {items.map((n) => (
                  <li key={n.id}>
                    <button className={`kb-ref${n.id.endsWith("-overview") ? " kb-hub" : ""}`} onClick={() => onOpen(n.id)}>
                      {n.label}
                      {n.origin === "user" && <span className="kb-tag">{t("kb_yours")}</span>}
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          );
        })}
    </div>
  );
}

function RepoView({
  t,
  node,
  graph,
  byId,
  onOpen,
}: {
  t: T;
  node: GNode;
  graph: Graph | null;
  byId: Map<string, GNode>;
  onOpen: (id: string) => void;
}) {
  const citing = (graph?.links ?? [])
    .filter((l) => l.kind === "source" && l.target === node.id)
    .map((l) => byId.get(l.source))
    .filter((n): n is GNode => !!n);
  return (
    <article className="kb-note">
      <header>
        <p className="kb-meta">
          <i className="kb-ring" />
          {t("kb_repo")}
          {node.license && <span className="kb-tag">{node.license}</span>}
        </p>
        <h1 className="kb-file-h">{node.label}</h1>
      </header>
      {node.about && <p>{node.about}</p>}
      <p className="small">
        <a href={node.url} target="_blank" rel="noreferrer">
          {t("kb_github")} ↗
        </a>
      </p>
      <p className="dim small">{node.fetched ? t("kb_fetched") : t("kb_notFetched")}</p>
      <section className="kb-refs">
        <h2>{t("kb_citedBy")}</h2>
        <ul>
          {citing.map((n) => (
            <li key={n.id}>
              <button className="kb-ref" onClick={() => onOpen(n.id)}>
                {n.label}
              </button>
            </li>
          ))}
        </ul>
      </section>
    </article>
  );
}

function RefList({
  t,
  title,
  refs,
  topicOf,
  onOpen,
}: {
  t: T;
  title: string;
  refs: Ref[];
  topicOf: Map<string, Topic>;
  onOpen: (id: string) => void;
}) {
  if (!refs.length) return null;
  return (
    <section className="kb-refs" aria-label={title}>
      <h2>
        {title} <span className="num dim">{refs.length}</span>
      </h2>
      <ul>
        {refs.map((r) => (
          <li key={r.id}>
            <button className="kb-ref" onClick={() => onOpen(r.id)} title={t("kb_open")}>
              <i className="kb-dot" style={{ background: topicOf.get(r.topic)?.color }} />
              {r.title}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
