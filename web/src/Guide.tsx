// First-run guide (新手引导): a pointer moves to the next thing to click, a spotlight lights it up, and a subtitle at
// the bottom says what the step is for. You click; the guide moves on. One whole creation, start to finish:
// (connect a model) → the sample media, 7 photos and a song (lev/guide.py; if it can't download within 20 s, your
// own media instead) → a request → Start → the agent works → play the preview → ask for a change → Export →
// Download. Then the rest of 开拍, once each: the shelf (the project's finished videos) → "remember …" and Memory
// in the settings → plugins load when needed and ask once (saving the method as a workflow needs the workflow
// plugin) → ideas (try once, keep). The state lives in localStorage (guideState.ts), so it carries from the home
// page into the project. It starts by itself on a new install (Shell.tsx, /api/onboarding) and again from
// Settings → Setup and models at the bottom left.
import { useEffect, useRef, useState } from "react";
import type { Key, Lang } from "./i18n";
import type { T } from "./common";
import { readGuide, useGuide, writeGuide, type GuideState } from "./guideState";
import "./guide.css";

type Where = "home" | "work" | "other";

const q = (name: string) => document.querySelector<HTMLElement>(`[data-guide="${name}"]`);
const lastOf = (name: string) => {
  const all = document.querySelectorAll<HTMLElement>(`[data-guide="${name}"]`);
  return all.length ? all[all.length - 1] : null;
};
const modalOpen = () => !!document.querySelector(".modal-bg");
const deskOff = () => q("view-desk")?.getAttribute("aria-pressed") === "false";
const shelfOn = () => q("view-shelf")?.getAttribute("aria-pressed") === "true";
const onIdeas = () => new URLSearchParams(location.search).get("page") === "ideas";
const count = (url: string, key: string) =>
  fetch(url)
    .then((r) => r.json())
    .then((r) => (r[key] ?? []).length as number);
// more of something than when the step began (memories, workflows): the step to go to
const grew = (url: string, key: string, next: string) => async (base: { n?: number }) => {
  const n = await count(url, key);
  if (base.n === undefined) base.n = n;
  return n > base.n ? next : null;
};
// put a sentence in the chat box (a controlled textarea: set it the way typing does)
const fillComposer = (text: string) => {
  const ta = q("composer");
  if (!(ta instanceof HTMLTextAreaElement)) return;
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value")?.set?.call(ta, text);
  ta.dispatchEvent(new Event("input", { bubbles: true }));
  ta.focus();
};

type Step = {
  id: string;
  page: "home" | "work" | "any";
  text: (g: GuideState) => Key;
  target?: (g: GuideState) => HTMLElement | null;
  button?: [Key, string]; // a button in the subtitle bar: its label and the step it goes to ("" = the end)
  click?: [string, string]; // clicking data-guide=<name> goes to this step
  done?: (g: GuideState) => string | null; // checked a few times a second: the step to go to now
  poll?: (base: { n?: number }) => Promise<string | null>; // asked of the server every 3 s: the step to go to now
  fill?: Key; // a "Fill it in" button: this sentence goes into the chat box
};

const STEPS: Step[] = [
  { id: "intro", page: "home", text: () => "g_intro", button: ["g_start", "env"] },
  // skipped when the model already works (checked as it starts)
  { id: "env", page: "any", text: () => (modalOpen() ? "g_envOpen" : "g_env"), target: () => q("menu-env") ?? q("nav-env"), button: ["g_skipStep", "samples"] },
  {
    id: "samples",
    page: "home",
    text: (g) => (g.samples === "loading" ? "g_samplesLoading" : "g_samples"),
    target: () => q("samples"),
    done: (g) => (g.samples === "ok" ? "ask" : g.samples === "failed" ? "upload" : null),
  },
  {
    id: "upload",
    page: "home",
    text: () => "g_upload",
    target: () => q("add-media"),
    done: () => (Number(q("ask-form")?.dataset.files ?? 0) > 0 ? "ask" : null),
  },
  {
    id: "ask",
    page: "home",
    text: () => "g_ask",
    target: () => q("try-guide") ?? q("try"),
    done: () => ((q("ask-text") as HTMLTextAreaElement | null)?.value.trim() ? "go" : null),
  },
  { id: "go", page: "home", text: () => "g_go", target: () => q("start") }, // arriving in the project moves on
  {
    id: "work",
    page: "work",
    text: () => (deskOff() ? "g_toDesk" : "g_work"),
    target: () => (deskOff() ? q("view-desk") : q("chat")),
    done: () => (q("export") ? "play" : null),
  },
  {
    id: "play",
    page: "work",
    text: () => (deskOff() ? "g_toDesk" : "g_play"),
    target: () => (deskOff() ? q("view-desk") : q("preview")),
    button: ["g_next", "tweak"],
    done: () => ((q("preview") as HTMLVideoElement | null)?.paused === false ? "tweak" : null),
  },
  { id: "tweak", page: "work", text: () => "g_tweak", target: () => q("composer"), button: ["g_next", "export"] },
  {
    id: "export",
    page: "work",
    text: () => (deskOff() ? "g_toDesk" : "g_export"),
    target: () => (deskOff() ? q("view-desk") : q("export")),
    click: ["export", "exporting"],
    done: () => (lastOf("output") ? "download" : null),
  },
  { id: "exporting", page: "work", text: () => "g_exporting", target: () => q("chat"), done: () => (lastOf("output") ? "download" : null) },
  { id: "download", page: "work", text: () => "g_download", target: () => lastOf("output"), button: ["g_next", "shelf"], click: ["output", "shelf"] },
  // the rest of 开拍, once each
  { id: "shelf", page: "work", text: () => (shelfOn() ? "g_shelfOpen" : "g_shelf"), target: () => (shelfOn() ? null : q("view-shelf")), button: ["g_next", "remember"] },
  {
    id: "remember",
    page: "work",
    text: () => "g_remember",
    target: () => q("composer"),
    fill: "g_rememberText",
    button: ["g_next", "memory"],
    poll: grew("/api/memory", "memories", "memory"),
  },
  {
    id: "memory",
    page: "any",
    text: () => (document.querySelector(".mem") ? "g_memoryOpen" : "g_memory"),
    target: () => q("menu-memory") ?? q("nav-env"),
    button: ["g_next", "plugin"],
  },
  {
    id: "plugin",
    page: "work",
    text: () => (q("plugin-yes") ? "g_pluginYes" : "g_plugin"),
    target: () => q("plugin-yes") ?? q("wf-save") ?? q("composer"),
    button: ["g_next", "ideas"],
    click: ["plugin-yes", "saving"],
    poll: grew("/api/workflows", "workflows", "ideas"),
  },
  { id: "saving", page: "work", text: () => "g_saving", target: () => q("composer"), button: ["g_next", "ideas"], poll: grew("/api/workflows", "workflows", "ideas") },
  { id: "ideas", page: "any", text: () => (onIdeas() ? "g_ideasOpen" : "g_ideas"), target: () => (onIdeas() ? null : q("nav-ideas")), button: ["g_next", "end"] },
  { id: "end", page: "any", text: () => "g_end", button: ["g_finish", ""] },
];

// the model works: the chosen provider is Claude and it's logged in here, or another provider with its key
async function modelReady(): Promise<boolean> {
  try {
    const [prov, sys] = await Promise.all([fetch("/api/providers").then((r) => r.json()), fetch("/api/system").then((r) => r.json())]);
    const cur = (prov.providers ?? []).find((p: { id: string }) => p.id === prov.current?.provider);
    return !!cur && (cur.type === "claude" ? !!sys.accounts?.claude?.logged_in : !!cur.ready);
  } catch {
    return false;
  }
}

const go = (step: string) => {
  const g = readGuide();
  if (g) writeGuide(step ? { ...g, step } : null);
};

export default function Guide({ t, lang, onLang, page }: { t: T; lang: Lang; onLang: (l: Lang) => void; page: "home" | "work" }) {
  const g = useGuide();
  const [rect, setRect] = useState<{ x: number; y: number; w: number; h: number } | null>(null);
  const [, redraw] = useState(0);
  const scrolled = useRef("");
  const step = g ? (STEPS.find((s) => s.id === g.step) ?? null) : null;
  const params = new URLSearchParams(location.search);
  const where: Where = page === "work" ? "work" : params.get("page") ? "other" : "home";
  const pid = params.get("p") ?? "";

  // arriving in a project from the home page means Start was pressed: carry on there
  useEffect(() => {
    if (g && where === "work" && ["ask", "go"].includes(g.step)) writeGuide({ ...g, step: "work", project: pid });
  }, [g?.step, where, pid]);

  // the model step: skip it when the model already works; while it's showing, move on once it does
  useEffect(() => {
    if (g?.step !== "env") return;
    let off = false;
    const check = async () => {
      if ((await modelReady()) && !off) go("samples");
    };
    void check();
    const id = window.setInterval(check, 3000);
    return () => {
      off = true;
      clearInterval(id);
    };
  }, [g?.step]);

  // steps that wait for something on the server (a memory saved, a workflow saved)
  useEffect(() => {
    if (!step?.poll) return;
    const base: { n?: number } = {};
    let off = false;
    const check = () =>
      step.poll!(base)
        .then((next) => next && !off && readGuide()?.step === step.id && go(next))
        .catch(() => {});
    void check();
    const id = window.setInterval(check, 3000);
    return () => {
      off = true;
      clearInterval(id);
    };
  }, [step?.id]);

  const elsewhere =
    !!step &&
    ((step.page === "home" && where !== "home") ||
      (step.page === "work" && (where !== "work" || (!!g?.project && pid !== g.project))));

  // where the pointer goes; whether the step is done
  useEffect(() => {
    if (!g || !step) return;
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const update = () => {
      redraw((n) => (n + 1) % 1000); // texts that depend on the page (a window open, the desk shown)
      const cur = readGuide();
      if (!cur || cur.step !== step.id) return;
      if (!elsewhere && step.done) {
        const next = step.done(cur);
        if (next) return go(next);
      }
      const el = !elsewhere && !modalOpen() ? (step.target?.(cur) ?? null) : null;
      const r = el?.isConnected ? el.getBoundingClientRect() : null;
      if (!el || !r || (!r.width && !r.height)) return setRect(null);
      if (scrolled.current !== step.id) {
        scrolled.current = step.id;
        if (r.top < 64 || r.bottom > innerHeight - 170) el.scrollIntoView({ block: "center", behavior: reduce ? "auto" : "smooth" });
      }
      setRect((old) =>
        old && old.x === r.left && old.y === r.top && old.w === r.width && old.h === r.height
          ? old
          : { x: r.left, y: r.top, w: r.width, h: r.height },
      );
    };
    update();
    const id = window.setInterval(update, 250);
    addEventListener("resize", update);
    addEventListener("scroll", update, true);
    return () => {
      clearInterval(id);
      removeEventListener("resize", update);
      removeEventListener("scroll", update, true);
    };
  }, [g?.step, g?.samples, elsewhere]);

  // steps that move on when their button is clicked (Start, Export, Download)
  useEffect(() => {
    if (!step?.click) return;
    const [name, next] = step.click;
    const onClick = (e: MouseEvent) => {
      const el = e.target instanceof Element ? e.target.closest("[data-guide]") : null;
      if (el?.getAttribute("data-guide") === name) go(next);
    };
    document.addEventListener("click", onClick, true);
    return () => document.removeEventListener("click", onClick, true);
  }, [step?.id]);

  if (!g || !step) return null;
  const pad = 6;
  const back = step.page === "work" && g.project ? `/?p=${encodeURIComponent(g.project)}` : "/";
  return (
    <>
      {rect && (
        <div
          className="guide-spot"
          aria-hidden="true"
          style={{ left: rect.x - pad, top: rect.y - pad, width: rect.w + 2 * pad, height: rect.h + 2 * pad }}
        />
      )}
      <div
        className={`guide-pointer${rect ? "" : " is-off"}`}
        aria-hidden="true"
        style={rect ? { transform: `translate(${rect.x + rect.w / 2}px, ${rect.y + rect.h / 2}px)` } : undefined}
      >
        <span className="guide-ripple" />
        <svg viewBox="0 0 24 24" width="30" height="30">
          <path d="M4 2.5l15.5 10.6-6.9 1.2 4 7.5-2.8 1.5-4-7.5-4.9 4.9z" />
        </svg>
      </div>
      <div className="guide-sub" role="status" aria-live="polite" aria-label={t("g_label")}>
        <p className="guide-text">{elsewhere ? t("g_elsewhere") : t(step.text(g))}</p>
        {step.id === "download" && g.samples === "ok" && <p className="guide-credit">{t("g_credit")}</p>}
        <div className="guide-acts">
          {elsewhere ? (
            <a className="btn btn-solid btn-small" href={back}>
              {t("g_back")}
            </a>
          ) : (
            <>
              {step.fill && (
                <button className="btn btn-solid btn-small" onClick={() => fillComposer(t(step.fill!))}>
                  {t("g_fill")}
                </button>
              )}
              {step.button && (
                <button className={step.fill ? "btn btn-line btn-small" : "btn btn-solid btn-small"} onClick={() => go(step.button![1])}>
                  {t(step.button[0])}
                </button>
              )}
            </>
          )}
          {step.id !== "end" && (
            <button className="guide-skip" onClick={() => writeGuide(null)}>
              {t("g_skip")}
            </button>
          )}
          <div className="guide-lang" role="group" aria-label="Language">
            <button className={lang === "zh" ? "on" : ""} aria-pressed={lang === "zh"} onClick={() => onLang("zh")}>
              中文
            </button>
            <button className={lang === "en" ? "on" : ""} aria-pressed={lang === "en"} onClick={() => onLang("en")}>
              EN
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
