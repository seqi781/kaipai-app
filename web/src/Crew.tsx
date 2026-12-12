// The crew: the background agents of this project (lev/tasks.py), live. Shared by the canvas and the cutting desk.
// - useCrew(project): one server-sent events stream (GET /api/agents/live): a snapshot first, then every change of
//   a task's record ("task": status, results, the parts it has made so far) and every step its agent takes ("ev"),
//   the moment it happens (the background process writes them; the agent doesn't)
// - every agent has a colour (--a1 … --a6, set per theme in crew.css) and a letter (A, B, C … in the order they
//   were started); the agent you talk to is 开拍, colour --a0
// - pieces: Badge (letter in a status ring), Beads (one per step, the running one pulses, hover for what it did),
//   nowOf (what it is doing right now), MultiCam (several videos playing in sync: canvas "side by side", desk wall)
import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from "react";
import type { T } from "./common";
import type { Key } from "./i18n";

export type Step = {
  t: number;
  k: "call" | "result" | "say" | "saying" | "phase" | "end" | string;
  id?: string;
  name?: string;
  call?: string;
  lines?: string[];
  error?: boolean;
  media?: string[]; // material this call made ("media/b.png")
  text?: string;
  phase?: string;
  cost?: number;
};
export type TaskStatus = "queued" | "running" | "done" | "failed" | "stopped";
export type Task = {
  id: string;
  title: string;
  brief?: string;
  status: TaskStatus | string;
  where?: "here" | "new";
  deliver?: "video" | "part";
  parts_dir?: string;
  by?: { kind?: string; project?: string };
  queued?: string;
  started?: string;
  finished?: string;
  queued_t?: number;
  started_t?: number;
  finished_t?: number;
  seconds?: number;
  cost_usd?: number;
  max_cost_usd?: number;
  notes?: string;
  error?: string;
  project: { id: string; name: string };
  outputs: string[];
  files: { path: string; mtime: number }[];
};
export type Agent = { task: Task; steps: Step[]; n: number; letter: string; color: string };
export type Crew = {
  agents: Agent[];
  byTask: Map<string, Agent>;
  /** parts folder (media/parts/…) -> the agent making it */
  byParts: Map<string, Agent>;
  live: boolean;
  /** how many agents work at once on this computer (the rest wait); 0 until the server said */
  slots: number;
  stop: (id: string) => Promise<string>;
};

const MAX_STEPS = 600;
export const OPEN = (s: string) => s === "queued" || s === "running";
export const LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
export const agentColor = (n: number) => `var(--a${((n - 1) % 6) + 1})`;
export const shortTool = (name = "") => name.split("__").pop() ?? name;

/** The background agents of a project, live. onStep / onTask are told about changes (refresh the desk, files). */
export function useCrew(
  project: string,
  on?: { step?: (task: string, s: Step) => void; task?: (task: Task, before?: string) => void },
): Crew {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [steps, setSteps] = useState<Record<string, Step[]>>({});
  const [live, setLive] = useState(false);
  const [slots, setSlots] = useState(0);
  const onRef = useRef(on);
  onRef.current = on;

  useEffect(() => {
    setTasks([]);
    setSteps({});
    setLive(false);
    if (!project) return;
    let pendingTasks: Task[] = [];
    let pendingSteps: { task: string; ev: Step }[] = [];
    let timer = 0;
    const known = new Map<string, string>(); // task id -> status last seen
    const flush = () => {
      timer = 0;
      const ts = pendingTasks;
      const ss = pendingSteps;
      pendingTasks = [];
      pendingSteps = [];
      if (ts.length)
        setTasks((xs) => {
          const m = new Map(xs.map((x) => [x.id, x]));
          for (const x of ts) m.set(x.id, x);
          return [...m.values()].sort((a, b) => (a.id < b.id ? -1 : 1));
        });
      if (ss.length)
        setSteps((cur) => {
          const next = { ...cur };
          for (const { task, ev } of ss) {
            const list = (next[task] = [...(next[task] ?? [])]);
            // a newer snapshot of what it is writing replaces the older one
            if (list.length && list[list.length - 1].k === "saying" && (ev.k === "saying" || ev.k === "say")) list.pop();
            list.push(ev);
            if (list.length > MAX_STEPS) list.splice(0, list.length - MAX_STEPS);
          }
          return next;
        });
    };
    const later = () => {
      if (!timer) timer = window.setTimeout(flush, 80);
    };
    const es = new EventSource(`/api/agents/live?project=${encodeURIComponent(project)}`);
    es.addEventListener("snapshot", (e) => {
      const d = JSON.parse((e as MessageEvent).data);
      const list: Task[] = d.tasks ?? [];
      for (const x of list) known.set(x.id, x.status);
      pendingTasks = [];
      pendingSteps = [];
      setTasks(list);
      setSteps(d.events ?? {});
      setSlots(Number(d.slots) || 0);
      setLive(true);
    });
    es.addEventListener("task", (e) => {
      const x: Task = JSON.parse((e as MessageEvent).data);
      const before = known.get(x.id);
      known.set(x.id, x.status);
      pendingTasks.push(x);
      later();
      if (before !== x.status) onRef.current?.task?.(x, before);
    });
    es.addEventListener("ev", (e) => {
      const d = JSON.parse((e as MessageEvent).data);
      pendingSteps.push(d);
      later();
      onRef.current?.step?.(d.task, d.ev);
    });
    es.onerror = () => setLive(false); // the browser reconnects by itself; a new snapshot follows
    return () => {
      es.close();
      clearTimeout(timer);
    };
  }, [project]);

  const stop = useCallback(async (id: string) => {
    const r = await fetch(`/api/agents/${encodeURIComponent(id)}/stop`, { method: "POST" }).catch(() => null);
    if (!r) return "offline";
    if (!r.ok) return String((await r.json().catch(() => ({})))?.detail ?? r.status);
    return "";
  }, []);

  return useMemo(() => {
    const agents: Agent[] = tasks.map((task, i) => ({
      task,
      steps: steps[task.id] ?? [],
      n: i + 1,
      letter: LETTERS[i % 26],
      color: agentColor(i + 1),
    }));
    return {
      agents,
      byTask: new Map(agents.map((a) => [a.task.id, a])),
      byParts: new Map(agents.filter((a) => a.task.parts_dir).map((a) => [a.task.parts_dir!, a])),
      live,
      slots,
      stop,
    };
  }, [tasks, steps, live, slots, stop]);
}

/** The agent whose parts folder holds this file (media/parts/<folder>/…). */
export function partOwner(crew: Crew | undefined, src?: string) {
  if (!crew || !src || !src.startsWith("media/parts/")) return undefined;
  const dir = src.split("/").slice(0, 3).join("/");
  return crew.byParts.get(dir);
}

/** Seconds, ticking once a second while `on`. */
export function useNow(on: boolean) {
  const [now, setNow] = useState(() => Date.now() / 1000);
  useEffect(() => {
    if (!on) return;
    const id = window.setInterval(() => setNow(Date.now() / 1000), 1000);
    return () => clearInterval(id);
  }, [on]);
  return now;
}

export const fmtClock = (s: number) => {
  const n = Math.max(0, Math.round(s));
  return n >= 3600
    ? `${Math.floor(n / 3600)}:${String(Math.floor((n % 3600) / 60)).padStart(2, "0")}:${String(n % 60).padStart(2, "0")}`
    : `${Math.floor(n / 60)}:${String(n % 60).padStart(2, "0")}`;
};

export function elapsed(task: Task, now: number) {
  if (task.status === "running" && task.started_t) return now - task.started_t;
  return task.seconds ?? 0;
}

export const statusKey = (s: string): Key =>
  s === "queued" ? "crewQueued" : s === "running" ? "crewRunning" : s === "done" ? "crewDone" : s === "failed" ? "crewFailed" : "crewStopped";

/** A glyph for the kind of step (cutting, looking, making, delivering …). */
export function toolGlyph(name = "") {
  const s = shortTool(name);
  if (s === "workflow_done") return "★";
  if (s === "workflow_fail") return "✕";
  if (/export/.test(s)) return "⇩";
  if (/^cut_/.test(s)) return "✂";
  if (/^task_/.test(s)) return "⑂";
  if (/probe|describe|look|frame|transcri|media|scene|find|search|list|status|read$/i.test(s)) return "◉";
  if (/image|video|music|audio|speech|tts|voice|generat|render|motion|title|cover|html|draw|paint/i.test(s)) return "✦";
  if (s === "Bash") return "$";
  if (s === "Read" || s === "Glob" || s === "Grep") return "⌕";
  if (s === "Write" || s === "Edit" || s === "MultiEdit") return "✎";
  return "•";
}

export type Bead = { id: string; name: string; call: string; lines: string[]; error: boolean; done: boolean; t: number };

/** The steps as beads: each tool call, with its result once it came. */
export function beadsOf(steps: Step[]): Bead[] {
  const out: Bead[] = [];
  const at = new Map<string, Bead>();
  for (const s of steps) {
    if (s.k === "call") {
      const b = { id: s.id ?? String(out.length), name: s.name ?? "", call: s.call ?? "", lines: [], error: false, done: false, t: s.t };
      out.push(b);
      at.set(b.id, b);
    } else if (s.k === "result") {
      const b = at.get(s.id ?? "") ?? [...out].reverse().find((x) => !x.done && x.name === s.name);
      if (b) {
        b.done = true;
        b.error = !!s.error;
        b.lines = s.lines ?? [];
      }
    }
  }
  return out;
}

export type Now = { kind: "wait" | "media" | "tool" | "say" | "think"; text: string };

/** What the agent is doing this moment (null once it ended). */
export function nowOf(a: Agent, t: T): Now | null {
  const s = a.task.status;
  if (s === "queued") return { kind: "wait", text: t("crewNowWait") };
  if (s !== "running") return null;
  for (let i = a.steps.length - 1; i >= 0; i--) {
    const x = a.steps[i];
    if (x.k === "call") {
      const done = a.steps.slice(i + 1).some((y) => y.k === "result" && y.id === x.id);
      return done ? { kind: "think", text: t("crewNowThink") } : { kind: "tool", text: x.call || shortTool(x.name) };
    }
    if (x.k === "result") return { kind: "think", text: t("crewNowThink") };
    if (x.k === "say" || x.k === "saying") return { kind: "say", text: x.text ?? "" };
    if (x.k === "phase") return x.phase === "media" ? { kind: "media", text: t("crewNowMedia") } : { kind: "think", text: t("crewNowThink") };
  }
  return { kind: "think", text: t("crewNowThink") };
}

export const said = (a: Agent) => [...a.steps].reverse().find((x) => x.k === "say")?.text ?? "";

// ---- pieces ----

/** The agent's letter inside a ring that shows how it stands (spinning while it works). */
export function Badge({ letter, color, status, size = 34, title }: { letter: string; color: string; status: string; size?: number; title?: string }) {
  const r = 15;
  const c = 2 * Math.PI * r;
  return (
    <span className={`crew-badge is-${status}`} style={{ "--agent": color, width: size, height: size, fontSize: size } as CSSProperties} title={title}>
      <svg viewBox="0 0 36 36" aria-hidden="true">
        <circle className="crew-ring-bg" cx="18" cy="18" r={r} />
        <circle
          className="crew-ring"
          cx="18"
          cy="18"
          r={r}
          strokeDasharray={status === "running" ? `${c * 0.28} ${c}` : status === "queued" ? "3 4" : `${c} 0`}
        />
      </svg>
      <b>{status === "done" ? "✓" : status === "failed" ? "!" : letter}</b>
    </span>
  );
}

export function Beads({ steps, t, max = 60 }: { steps: Step[]; t: T; max?: number }) {
  const all = beadsOf(steps);
  const shown = all.slice(-max);
  const hidden = all.length - shown.length;
  if (!all.length) return null;
  return (
    <div className="crew-beads" role="list" aria-label={t("crewSteps", { n: all.length })}>
      {hidden > 0 && <span className="crew-more num">+{hidden}</span>}
      {shown.map((b, i) => (
        <span
          key={b.id + i}
          role="listitem"
          tabIndex={0}
          className={`crew-bead${b.done ? "" : " is-now"}${b.error ? " is-bad" : ""}${shortTool(b.name) === "workflow_done" ? " is-star" : ""}`}
          aria-label={b.call}
        >
          <i aria-hidden="true">{toolGlyph(b.name)}</i>
          <span className="crew-tip" role="tooltip">
            <code>{b.call || shortTool(b.name)}</code>
            {b.lines.map((l, j) => (
              <span key={j} className={b.error ? "err-text" : "dim"}>
                {j === 0 ? "⎿ " : "   "}
                {l}
              </span>
            ))}
          </span>
        </span>
      ))}
    </div>
  );
}

/** One line: what it is doing now (typing dots while it thinks, a caret while it writes). */
export function NowLine({ now }: { now: Now | null }) {
  if (!now) return null;
  return (
    <div className={`crew-now is-${now.kind}`} aria-live="polite">
      <span className="crew-now-dot" aria-hidden="true" />
      <span className="crew-now-text">{now.text}</span>
      {now.kind === "think" && <span className="crew-dots" aria-hidden="true"><i /><i /><i /></span>}
      {now.kind === "say" && <span className="crew-caret" aria-hidden="true" />}
    </div>
  );
}

export type Cam = { key: string; label: ReactNode; color: string; src: string; poster?: string; onOpen?: () => void };

/** Several videos playing together: one plays sound (pick another with its speaker), the others follow its time. */
export function MultiCam({ cams, t }: { cams: Cam[]; t: T }) {
  const refs = useRef(new Map<string, HTMLVideoElement>());
  const [sound, setSound] = useState(cams[0]?.key ?? "");
  const [playing, setPlaying] = useState(false);
  const master = () => refs.current.get(sound) ?? [...refs.current.values()][0];
  const all = () => [...refs.current.values()];
  const play = () => {
    const m = master();
    for (const v of all()) {
      if (m && v !== m && Math.abs(v.currentTime - m.currentTime) > 0.25 && m.currentTime < v.duration) v.currentTime = m.currentTime;
      void v.play().catch(() => {
        v.muted = true;
        void v.play().catch(() => {});
      });
    }
    setPlaying(true);
  };
  const pause = () => {
    for (const v of all()) v.pause();
    setPlaying(false);
  };
  const restart = () => {
    for (const v of all()) v.currentTime = 0;
    play();
  };
  // keep the others with the one you hear
  useEffect(() => {
    if (!playing) return;
    const id = window.setInterval(() => {
      const m = master();
      if (!m) return;
      for (const v of all())
        if (v !== m && !v.paused && m.currentTime < v.duration && Math.abs(v.currentTime - m.currentTime) > 0.3) v.currentTime = m.currentTime;
    }, 500);
    return () => clearInterval(id);
  });
  const n = cams.length;
  return (
    <div className="mcam">
      <div className={`mcam-grid n${Math.min(n, 6)}`}>
        {cams.map((c) => (
          <figure key={c.key} className={`mcam-tile${sound === c.key ? " is-sound" : ""}`} style={{ "--agent": c.color } as CSSProperties}>
            <video
              ref={(el) => {
                if (el) refs.current.set(c.key, el);
                else refs.current.delete(c.key);
              }}
              src={c.src}
              poster={c.poster}
              muted={sound !== c.key}
              playsInline
              preload="auto"
              loop
            />
            <figcaption>
              <span className="mcam-label">{c.label}</span>
              <button
                type="button"
                className="mcam-btn"
                aria-pressed={sound === c.key}
                title={t("crewSound")}
                aria-label={t("crewSound")}
                onClick={() => setSound(c.key)}
              >
                {sound === c.key ? "🔊" : "🔈"}
              </button>
              {c.onOpen && (
                <button type="button" className="mcam-btn" onClick={c.onOpen}>
                  {t("cvOpenDesk")}
                </button>
              )}
            </figcaption>
          </figure>
        ))}
      </div>
      <div className="mcam-bar">
        <button type="button" className="btn btn-solid btn-small" onClick={playing ? pause : play}>
          {playing ? t("crewPauseAll") : t("crewPlayAll")}
        </button>
        <button type="button" className="btn btn-line btn-small" onClick={restart}>
          {t("crewRestart")}
        </button>
        <span className="dim small">{t("crewSyncHint")}</span>
      </div>
    </div>
  );
}

/** A finished video's publishing copy (output/<name>.md, written by the agent you talk to), with a copy button. */
export function PublishCopy({ project, video, t, compact = false }: { project: string; video: string; t: T; compact?: boolean }) {
  const md = video.replace(/\.[^./]+$/, ".md");
  const [text, setText] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  useEffect(() => {
    let off = false;
    setText(null);
    fetch(`/api/file?project=${encodeURIComponent(project)}&path=${encodeURIComponent(md)}`)
      .then((r) => (r.ok ? r.text() : null))
      .then((x) => !off && setText(x && x.trim() ? x.trim() : null))
      .catch(() => {});
    return () => {
      off = true;
    };
  }, [project, md]);
  if (!text) return null;
  const copy = () =>
    navigator.clipboard
      ?.writeText(text)
      .then(() => {
        setCopied(true);
        setTimeout(() => setCopied(false), 1500);
      })
      .catch(() => {});
  return (
    <div className={`pub${compact ? " is-compact" : ""}`}>
      <div className="pub-head">
        <b>{t("crewPublish")}</b>
        <button type="button" className="btn btn-line btn-small" onClick={copy}>
          {copied ? t("crewCopied") : t("crewCopy")}
        </button>
      </div>
      <pre className="pub-text">{text}</pre>
    </div>
  );
}
