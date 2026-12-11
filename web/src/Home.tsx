// Home page (/), in the 开拍 v1 look: first a screening room of finished videos (Stage.tsx), below it the
// start box ("what are we cutting today?", a suggestion shown as "Tab → …" that Tab fills in, example
// requests), then the ideas (Ideas.tsx: kinds of video, "Make one like this" fills the box), then every project.
// Files upload as soon as they're added (into a draft project made with the first file), while the request
// is typed; analysing them starts on the server right away too. Start = wait for the rest of the uploads,
// then open the workspace (/?p=<id>), which sends the typed request as the first message. A draft that never
// starts is removed by the server after a day (projects.sweep_drafts).
import { useEffect, useMemo, useRef, useState, type DragEvent } from "react";
import Shell from "./Shell";
import Stage, { type Work } from "./Stage";
import { IdeaCards, ideaText, useIdeas, type Idea } from "./Ideas";
import Wall from "./Wall";
import { initialLang, translator, type Lang } from "./i18n";
import { CATEGORIES, PENDING_KEY, catLabel, fmtSize, fmtWhen, thumbUrl, uploadFile, type Project } from "./common";
import { updateGuide, useGuide } from "./guideState";

// a file added on the home page: waiting, uploading, uploaded (name = its name in media/) or failed.
// The guide's sample media are put on the server directly: done from the start, size given (file is just the name).
type Picked = { id: number; file: File; loaded: number; state: "wait" | "up" | "done" | "error"; name?: string; size?: number };
const SAMPLE_WAIT = 20; // seconds the server tries to download the sample media (lev/guide.py)

const TRIES: Record<Lang, string[]> = {
  zh: [
    "把这些素材剪成 30 秒的旅行 vlog，节奏轻快，结尾停在日落",
    "只留下我说话的部分，去掉停顿和口误",
    "剪一条 15 秒的竖屏短视频，挑最好看的镜头",
    "把视频压到 50MB 以内，方便发微信",
  ],
  en: [
    "Cut these clips into a 30-second travel vlog, upbeat, ending on the sunset",
    "Keep only the parts where I'm talking; remove pauses and flubs",
    "Make a 15-second vertical short from the best shots",
    "Compress the video under 50 MB so I can send it",
  ],
};

// wall: the video-wall demo (/?demo=wall) instead of the one-at-a-time showreel
export default function Home({ wall = false }: { wall?: boolean }) {
  const [lang, setLang] = useState<Lang>(initialLang);
  const t = useMemo(() => translator(lang), [lang]);
  const [text, setText] = useState("");
  const [picked, setPicked] = useState<Picked[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const [list, setList] = useState<Project[] | null>(null);
  const [works, setWorks] = useState<Work[] | null>(null);
  const [filter, setFilter] = useState<string>("all");
  const ideas = useIdeas();
  const [chosen, setChosen] = useState<Idea | null>(null); // "Make one like this": the project remembers the idea
  // the top bar's "Ideas" link (/#ideas): the cards come after the page has loaded, so scroll once they are there
  useEffect(() => {
    if (ideas?.length && location.hash === "#ideas") document.getElementById("ideas")?.scrollIntoView();
  }, [ideas]);
  const dragDepth = useRef(0);
  const fileInput = useRef<HTMLInputElement>(null);
  // uploads: the list (state mirrors it for drawing), the draft project they go into, one upload at a time
  const items = useRef<Picked[]>([]);
  const ids = useRef(0);
  const draft = useRef<Promise<string> | null>(null);
  const pumping = useRef(false);
  const aborts = useRef(new Map<number, AbortController>());
  const textRef = useRef<HTMLTextAreaElement>(null);
  // the suggestion in the empty box; Tab takes it (touch screens have no Tab, so they just see it)
  const [tip, setTip] = useState(() => Math.floor(Math.random() * 4));
  const touch = useMemo(() => matchMedia("(pointer: coarse)").matches, []);
  const suggestion = TRIES[lang][tip % TRIES[lang].length];
  // the first-run guide (Guide.tsx): at its media step it offers the sample media, then a request that fits them
  const guide = useGuide();
  const [sampling, setSampling] = useState(false);
  const [sampleWait, setSampleWait] = useState(SAMPLE_WAIT);

  useEffect(() => {
    fetch("/api/projects")
      .then((r) => r.json())
      .then((r) => setList(r.projects ?? []))
      .catch(() => setList([]));
    fetch("/api/works")
      .then((r) => r.json())
      .then((r) => setWorks(r.works ?? []))
      .catch(() => setWorks([]));
  }, []);

  const switchLang = (l: Lang) => {
    setLang(l);
    localStorage.setItem("lev.lang", l);
  };

  const draw = () => setPicked(items.current.map((x) => ({ ...x })));
  const newProject = (asDraft: boolean) =>
    fetch(`/api/projects${asDraft ? "?draft=1" : ""}`, { method: "POST" }).then(async (r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return ((await r.json()) as Project).id;
    });
  // the project the files go into, made with the first file
  const draftProject = () =>
    (draft.current ??= newProject(true).catch((e) => {
      draft.current = null;
      throw e;
    }));
  const removeOnServer = async (name: string) => {
    const pid = await (draft.current ?? Promise.resolve("")).catch(() => "");
    if (pid)
      await fetch(`/api/media?project=${encodeURIComponent(pid)}&name=${encodeURIComponent(name)}`, {
        method: "DELETE",
      }).catch(() => {});
  };

  const pump = async () => {
    if (pumping.current) return;
    pumping.current = true;
    try {
      let it: Picked | undefined;
      while ((it = items.current.find((x) => x.state === "wait"))) {
        const cur = it;
        cur.state = "up";
        draw();
        const ac = new AbortController();
        aborts.current.set(cur.id, ac);
        try {
          const pid = await draftProject();
          const name = await uploadFile(pid, cur.file, (loaded) => ((cur.loaded = loaded), draw()), ac.signal);
          Object.assign(cur, { state: "done", name, loaded: cur.file.size });
          if (!items.current.includes(cur)) void removeOnServer(name); // removed just as it finished
        } catch {
          if (!ac.signal.aborted) cur.state = "error";
        } finally {
          aborts.current.delete(cur.id);
          draw();
        }
      }
    } finally {
      pumping.current = false;
    }
  };

  const addFiles = (files: FileList | null) => {
    if (!files?.length) return;
    for (const file of Array.from(files)) items.current.push({ id: ++ids.current, file, loaded: 0, state: "wait" });
    draw();
    void pump();
  };

  // the guide's sample media into the draft project; if they don't come within 20 s the guide asks for your own
  const addSamples = async () => {
    if (sampling) return;
    setSampling(true);
    setSampleWait(SAMPLE_WAIT);
    updateGuide({ samples: "loading" });
    const began = Date.now();
    const tick = window.setInterval(() => setSampleWait(Math.max(0, SAMPLE_WAIT - Math.floor((Date.now() - began) / 1000))), 500);
    const ac = new AbortController();
    const giveUp = window.setTimeout(() => ac.abort(), (SAMPLE_WAIT + 5) * 1000); // in case the server never answers
    try {
      const pid = await draftProject();
      const r = await fetch(`/api/guide/samples?project=${encodeURIComponent(pid)}&lang=${lang}`, { method: "POST", signal: ac.signal });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const res = (await r.json()) as { files: { name: string; size: number }[] };
      for (const f of res.files)
        if (!items.current.some((x) => x.name === f.name))
          items.current.push({ id: ++ids.current, file: new File([], f.name), loaded: f.size, size: f.size, state: "done", name: f.name });
      draw();
      updateGuide({ samples: "ok" });
    } catch {
      updateGuide({ samples: "failed" });
    } finally {
      clearInterval(tick);
      clearTimeout(giveUp);
      setSampling(false);
    }
  };

  const removeFile = (id: number) => {
    const it = items.current.find((x) => x.id === id);
    if (!it) return;
    items.current = items.current.filter((x) => x !== it);
    draw();
    if (it.state === "up") aborts.current.get(id)?.abort();
    else if (it.state === "done" && it.name) void removeOnServer(it.name);
  };

  const start = async () => {
    const request = text.trim();
    if (busy || (!request && !items.current.length)) return;
    if (items.current.some((x) => x.state === "error")) {
      setError(t("uploadSomeFailed"));
      return;
    }
    setBusy(true);
    setError("");
    try {
      // the rest of the uploads first (leaving the page would stop them)
      while (items.current.some((x) => x.state === "wait" || x.state === "up"))
        await new Promise((r) => setTimeout(r, 200));
      if (items.current.some((x) => x.state === "error")) {
        setError(t("uploadSomeFailed"));
        setBusy(false);
        return;
      }
      const pid = draft.current ? await draftProject() : await newProject(false);
      if (chosen)
        await fetch(`/api/ideas/use?project=${encodeURIComponent(pid)}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ id: chosen.id }),
        }).catch(() => {});
      if (request) sessionStorage.setItem(PENDING_KEY, JSON.stringify({ project: pid, text: request }));
      location.href = `/?p=${encodeURIComponent(pid)}`;
    } catch {
      setError(t("startFailed"));
      setBusy(false);
    }
  };

  const drop = {
    onDragEnter: (e: DragEvent) => {
      if (!e.dataTransfer.types.includes("Files")) return;
      dragDepth.current++;
      setDragging(true);
    },
    onDragOver: (e: DragEvent) => {
      if (e.dataTransfer.types.includes("Files")) e.preventDefault();
    },
    onDragLeave: () => {
      dragDepth.current = Math.max(0, dragDepth.current - 1);
      if (!dragDepth.current) setDragging(false);
    },
    onDrop: (e: DragEvent) => {
      e.preventDefault();
      dragDepth.current = 0;
      setDragging(false);
      if (!busy) addFiles(e.dataTransfer.files);
    },
  };

  // category chips: only the categories that have projects
  const counts = new Map<string, number>();
  for (const p of list ?? []) if (p.category) counts.set(p.category, (counts.get(p.category) ?? 0) + 1);
  const shown = (list ?? []).filter((p) => filter === "all" || p.category === filter);

  // the start box: under the screening room (or over the video wall in the demo)
  const askBox = (
        <section className="hm-new" id="hm-new">
          <h1 className="display" id="hm-title">{t("homeTitle")}</h1>
          <p className="hm-lead">{t("homeLead")}</p>

          <form
            className="ask"
            data-guide="ask-form"
            data-files={picked.filter((p) => p.state === "done").length}
            onSubmit={(e) => {
              e.preventDefault();
              start();
            }}
          >
            <textarea
              ref={textRef}
              data-guide="ask-text"
              rows={2}
              aria-labelledby="hm-title"
              aria-describedby="hm-tab-hint"
              value={text}
              disabled={busy}
              placeholder={touch ? suggestion : `Tab → ${suggestion}`}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                // Tab in the empty box takes the suggestion; with text in it, Tab moves on as usual
                if (e.key === "Tab" && !e.shiftKey && !text && !e.nativeEvent.isComposing) {
                  e.preventDefault();
                  setText(suggestion);
                  setTip((x) => x + 1);
                  return;
                }
                if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                  e.preventDefault();
                  start();
                }
              }}
            />
            {picked.length > 0 && (
              <ul className="ask-files">
                {picked.map((p) => (
                  <li key={p.id} className={p.state === "error" ? "is-error" : undefined}>
                    <span className="fname">{p.file.name}</span>
                    <span className="dim small num" title={p.state === "error" ? t("uploadFailed") : undefined}>
                      {p.state === "up"
                        ? `${p.file.size ? Math.floor((p.loaded / p.file.size) * 100) : 100}%`
                        : p.state === "done"
                          ? `✓ ${fmtSize(p.size ?? p.file.size)}`
                          : p.state === "error"
                            ? t("uploadFailed")
                            : fmtSize(p.file.size)}
                    </span>
                    {!busy && (
                      <button type="button" className="x" aria-label={t("remove")} onClick={() => removeFile(p.id)}>
                        ×
                      </button>
                    )}
                  </li>
                ))}
              </ul>
            )}
            <div className="ask-bar">
              {guide?.step === "samples" && (
                <button type="button" className="chip-btn guide-samples" data-guide="samples" onClick={addSamples} disabled={busy || sampling}>
                  {sampling ? t("g_samplesWait", { n: sampleWait }) : t("g_samplesBtn")}
                </button>
              )}
              {chosen && (
                <span className="chip-btn ask-idea">
                  {t("id_chosen", { name: ideaText(chosen, lang).name })}
                  <button type="button" className="x" aria-label={t("id_clear")} title={t("id_clear")} onClick={() => setChosen(null)} disabled={busy}>
                    ×
                  </button>
                </span>
              )}
              <button type="button" className="chip-btn" data-guide="add-media" onClick={() => fileInput.current?.click()} disabled={busy}>
                + {t("addMedia")}
              </button>
              <input
                ref={fileInput}
                type="file"
                multiple
                hidden
                accept="video/*,audio/*,image/*"
                onChange={(e) => {
                  addFiles(e.target.files);
                  e.target.value = "";
                }}
              />
              <span className="sr-only" id="hm-tab-hint">
                {t("tabHint")}
              </span>
              <button className="btn btn-solid ask-go" data-guide="start" disabled={busy || (!text.trim() && !picked.length)}>
                {busy ? t("starting") : t("start")}
              </button>
            </div>
          </form>
          <div className="tries">
            <span className="dim">{t("tryThese")}</span>
            {guide?.samples === "ok" && (
              <button type="button" data-guide="try-guide" disabled={busy} onClick={() => (setText(t("g_try")), textRef.current?.focus())}>
                {t("g_try")}
              </button>
            )}
            {TRIES[lang].map((x, i) => (
              <button key={x} type="button" data-guide={i ? undefined : "try"} disabled={busy} onClick={() => (setText(x), textRef.current?.focus())}>
                {x}
              </button>
            ))}
          </div>
          {error && <p className="err-text">{error}</p>}
        </section>
  );
  const toNew = () => {
    document.getElementById("hm-new")?.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    textRef.current?.focus({ preventScroll: true });
  };

  return (
    <Shell t={t} lang={lang} onLang={switchLang} page="home">
      <main className="home-page" {...drop}>
        {dragging && (
          <div className="drop-overlay">
            <div>{t("dropToAdd")}</div>
          </div>
        )}

        {wall ? <Wall works={works} t={t}>{askBox}</Wall> : <Stage works={works} t={t} onNew={toNew} />}

        <div className="home">
        {!wall && askBox}
        <IdeaCards
          ideas={ideas}
          t={t}
          lang={lang}
          onPick={(i) => {
            setChosen(i);
            setText(ideaText(i, lang).request);
            toNew();
          }}
        />
        <section className="hm-projects" aria-labelledby="hm-projects-h">          <div className="sec-h">
            <h2 id="hm-projects-h" className="display">
              {t("projects")}
              {list && list.length > 0 && <b className="num">{list.length}</b>}
            </h2>
            {counts.size > 0 && (
              <div className="cats" role="group" aria-label={t("projects")}>
                <button className={filter === "all" ? "on" : ""} onClick={() => setFilter("all")}>
                  {t("cat_all")}
                </button>
                {CATEGORIES.filter((c) => counts.has(c)).map((c) => (
                  <button key={c} className={filter === c ? "on" : ""} onClick={() => setFilter(c)}>
                    {catLabel(t, c)} <span className="num">{counts.get(c)}</span>
                  </button>
                ))}
              </div>
            )}
          </div>
          {list === null ? (
            <p className="dim">{t("loading")}</p>
          ) : list.length === 0 ? (
            <p className="dim">{t("noProjectsYet")}</p>
          ) : (
            <ul className="cards">
              {shown.map((p) => (
                <li key={p.id}>
                  <a className="card" href={`/?p=${encodeURIComponent(p.id)}`}>
                    <div className="card-thumb">
                      {p.cover ? (
                        <img src={thumbUrl(p.id, p.cover)} alt="" loading="lazy" onError={(e) => e.currentTarget.remove()} />
                      ) : null}
                      <span className="card-ph" aria-hidden="true">
                        ▶
                      </span>
                      {(p.output ?? 0) > 0 && <span className="tag tag-done">{t("hasOutput")}</span>}
                      {p.draft && (
                        <span className="tag tag-draft" title={t("draftHint")}>
                          {t("draft")}
                        </span>
                      )}
                      {catLabel(t, p.category) && <span className="tag tag-cat">{catLabel(t, p.category)}</span>}
                    </div>
                    <div className="card-body">
                      <div className="card-name">{p.name}</div>
                      <div className="card-meta dim small">
                        <span>{t("counts", { media: p.media ?? 0, output: p.output ?? 0 })}</span>
                        <span className="num">{fmtWhen(p.opened || p.created)}</span>
                      </div>
                    </div>
                  </a>
                </li>
              ))}
            </ul>
          )}
        </section>
        </div>
      </main>
    </Shell>
  );
}
