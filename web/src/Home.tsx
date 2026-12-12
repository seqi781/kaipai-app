// Home page (/): the start box in the middle of the page ("what are we cutting today?", a suggestion shown as
// "Tab → …" that Tab fills in), under it a row of settings for this video (aspect ratio, length, the model in use)
// and example requests, then the latest finished videos. The projects are in the sidebar (Side.tsx); ideas have
// their own page (Pages.tsx), and "/?idea=<id>" arrives here with that idea chosen and its request in the box.
// Files upload as soon as they're added (into a draft project made with the first file), while the request
// is typed; analysing them starts on the server right away too. Start = wait for the rest of the uploads,
// then open the workspace (/?p=<id>), which sends the typed request as the first message. A draft that never
// starts is removed by the server after a day (projects.sweep_drafts).
import { navigate } from "./nav";
import { useEffect, useMemo, useRef, useState, type DragEvent } from "react";
import Shell from "./Shell";
import type { Work } from "./Stage";
import { ideaText, useIdeas, type Idea } from "./Ideas";
import { WorkCards } from "./Pages";
import { initialLang, translator, type Lang } from "./i18n";
import { PENDING_KEY, fmtSize, uploadFile } from "./common";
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

const ASPECTS = ["9:16", "16:9", "1:1", "4:5"];
const LENGTHS = [15, 30, 60, 180]; // seconds

export default function Home() {
  const [lang, setLang] = useState<Lang>(initialLang);
  const t = useMemo(() => translator(lang), [lang]);
  const [text, setText] = useState("");
  const [picked, setPicked] = useState<Picked[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const [works, setWorks] = useState<Work[] | null>(null);
  // settings for this video, said to 开拍 with the request ("" = it decides)
  const [aspect, setAspect] = useState("");
  const [length, setLength] = useState(0);
  const [model, setModel] = useState("");
  const ideas = useIdeas();
  const [chosen, setChosen] = useState<Idea | null>(null); // "Make one like this": the project remembers the idea
  // "/?idea=<id>" (the ideas page's "Make one like this"): that idea is chosen and its request is in the box
  const wanted = useRef(new URLSearchParams(location.search).get("idea"));
  useEffect(() => {
    const idea = wanted.current && ideas?.find((i) => i.id === wanted.current);
    if (!idea) return;
    wanted.current = null;
    setChosen(idea);
    setText(ideaText(idea, lang).request);
    textRef.current?.focus();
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
    fetch("/api/providers")
      .then((r) => r.json())
      .then((r) => {
        const p = (r.providers ?? []).find((x: { id: string }) => x.id === r.current?.provider);
        if (p) setModel(`${p.name?.[lang] || p.id}${r.current?.model ? " · " + r.current.model : ""}`);
      })
      .catch(() => {});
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
      return ((await r.json()) as { id: string }).id;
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
    // the settings under the box go along as a line of the request
    const note = [aspect && t("hm_noteAspect", { x: aspect }), length && t("hm_noteLength", { x: lenLabel(length) })].filter(Boolean).join(t("hm_noteSep"));
    const request = [text.trim(), note && (text.trim() ? t("hm_noteWrap", { x: note }) : note)].filter(Boolean).join("\n");
    if (busy || (!text.trim() && !items.current.length)) return;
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
      navigate(`/?p=${encodeURIComponent(pid)}`);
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

  const lenLabel = (s: number) => (s < 120 ? t("hm_secs", { n: s }) : t("hm_mins", { n: s / 60 }));

  // the start box
  const askBox = (
        <section className="hm-new" id="hm-new">
          <h1 className="display" id="hm-title">{t("homeTitle")}</h1>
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
          <div className="ask-params">
            <label>
              <span className="dim">{t("hm_aspect")}</span>
              <select value={aspect} onChange={(e) => setAspect(e.target.value)} disabled={busy}>
                <option value="">{t("hm_auto")}</option>
                {ASPECTS.map((a) => (
                  <option key={a} value={a}>
                    {a}
                  </option>
                ))}
              </select>
            </label>
            <label>
              <span className="dim">{t("hm_length")}</span>
              <select value={length} onChange={(e) => setLength(Number(e.target.value))} disabled={busy}>
                <option value={0}>{t("hm_auto")}</option>
                {LENGTHS.map((s) => (
                  <option key={s} value={s}>
                    {lenLabel(s)}
                  </option>
                ))}
              </select>
            </label>
            <button type="button" className="ask-model" title={t("side_env")} onClick={() => window.dispatchEvent(new Event("lev:env"))}>
              {model || t("side_env")}
            </button>
          </div>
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
  return (
    <Shell t={t} lang={lang} onLang={switchLang} page="home">
      <main className="home-page" {...drop}>
        {dragging && (
          <div className="drop-overlay">
            <div>{t("dropToAdd")}</div>
          </div>
        )}

        <div className="home hm-mid">
          {askBox}
          {works && works.length > 0 && (
            <section className="hm-works" aria-labelledby="hm-works-h">
              <div className="hm-works-h">
                <h2 id="hm-works-h">{t("hm_recentWorks")}</h2>
                <a href="/?page=works">{t("hm_seeAll")}</a>
              </div>
              <WorkCards works={works.slice(0, 3)} />
            </section>
          )}
        </div>
      </main>
    </Shell>
  );
}
