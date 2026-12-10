// Canvas (画布): the making of the video, laid out on a plane you can pan and zoom, with a wide input box
// floating at the bottom — the other view of the workspace besides the cutting desk (2026-12-08).
// Learned from the 开拍 v1 canvas (工作台/src/scripts/create/canvas.js) and its user test:
// - one column per turn, left to right in time: what you asked, what 开拍 said (its steps folded into one
//   line), then what the turn made below it — cut versions, finished videos, new media
// - a cut version is linked to the version it was made from, so a branch (v4 from v2) is visible at a glance
// - the camera follows the running turn's card, never a new card below it (the AI's question stays in view);
//   once you move the camera yourself it stays put until you press "Latest"
// - zoomed far out, cards show only the request and the pictures in big type (v1's "see all" was unreadable)
// Data: saved turns from .lev/sessions/ (GET /api/sessions) plus the running turn from the live chat.
// Several agents (2026-12-08): the background agents a turn started (Crew.tsx, live) branch off that turn like lines
// on a metro map — one lane each, in its colour: its card (status ring, what it is doing this second, a bead per
// step), then what it made (parts as they appear, its cut versions, its videos). When one ends, a line runs back
// into the turn that used its work (the cards the turn made after starting them, moved right of the lanes) or into
// the next turn. Their own conversations are not columns: they are the lanes. The dock on top lists every agent.
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from "react";
import Markdown from "./Markdown";
import Compare from "./Compare";
import type { Version } from "./Desk";
import { fileKind, fileUrl, fmtWhen, thumbUrl, type T } from "./common";
import {
  Badge,
  Beads,
  MultiCam,
  NowLine,
  OPEN,
  PublishCopy,
  elapsed,
  fmtClock,
  nowOf,
  said,
  statusKey,
  useNow,
  type Agent,
  type Cam,
  type Crew,
} from "./Crew";

export type SavedItem =
  | { kind: "text"; text: string }
  | { kind: "user"; text: string } // said mid-turn
  | {
      kind: "tool";
      name: string;
      call: string;
      result: string[];
      error: boolean;
    };
export type SavedTurn = {
  n: number;
  started: string;
  ended: string;
  request: string;
  items: SavedItem[];
  made: { cuts: string[]; outputs: string[]; media: string[] };
  status: "done" | "stopped" | "error" | string;
  error?: string;
  cost_usd?: number;
};
export type Session = {
  id: string;
  created: string | null;
  lang: string | null;
  turns: SavedTurn[];
  task?: string; // a background agent's conversation (shown as its lane, not as columns)
  title?: string; // …and its task's title
};
/** The turn running now (from the chat): the request, its items already rendered, versions it made so far. */
export type LiveTurn = { request: string; body: ReactNode; cuts: string[] };

type Col = {
  key: string;
  session?: { created: string | null; first: boolean };
  turn?: SavedTurn;
  live?: LiveTurn;
  earlier?: boolean;
  cuts: string[];
  outputs: string[];
  media: string[];
  t0?: number; // the turn's start and end (seconds)
  t1?: number;
  fork?: Agent[]; // lanes of the agents a turn started (origin: that turn's key; none: started elsewhere)
  origin?: string;
  merge?: boolean; // what the origin turn made after starting them
  tail?: SavedTurn; // ...and what it did then (its steps after task_start: waiting, cutting, the last words)
};
type Box = { x: number; y: number; w: number; h: number };
type View = { x: number; y: number; k: number };

const FAR = 0.55; // below this zoom the cards show only the request and the pictures
const MAPW = 200;
const MAPH = 128;
const vnum = (id: string) => Number(id.replace(/^v/, "")) || 0;
const previewPath = (v: string) => `.lev/cache/previews/${v}.mp4`;
const reducedMotion = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const baseName = (p: string) => p.split("/").pop() ?? p;

const secs = (iso?: string) => (iso ? Date.parse(iso) / 1000 || 0 : 0);

/** Build the columns: older versions no turn claims, every saved turn, then the running one; after a turn that
 *  started background agents, their lanes, then what that turn made afterwards. */
function columns(sessions: Session[], versions: Version[], live: LiveTurn | null, agents: Agent[], project: string): Col[] {
  const main = sessions.filter((s) => !s.task);
  const mine = (id: string) => !versions.find((v) => v.id === id)?.task; // versions of background agents go in their lanes
  const theirs = new Set(agents.filter((a) => a.task.project.id === project).flatMap((a) => a.task.outputs));
  // a video's publishing copy (output/<name>.md) is shown under the video, not as a card of its own
  const stem = (p: string) => p.replace(/\.[^./]+$/, "");
  const videos = new Set(
    [...main.flatMap((s) => s.turns.flatMap((tr) => tr.made?.outputs ?? [])), ...agents.flatMap((a) => a.task.outputs)]
      .filter((o) => fileKind(o) === "video")
      .map(stem),
  );
  const shown = (o: string) => !theirs.has(o) && !(/\.md$/i.test(o) && videos.has(stem(o)));
  const claimed = new Set<string>();
  for (const s of main) for (const tr of s.turns) for (const v of tr.made?.cuts ?? []) claimed.add(v);
  const liveCuts = new Set(live?.cuts ?? []);
  const known = new Set(versions.map((v) => v.id));
  const cols: Col[] = [];
  const earlier = versions.filter((v) => !claimed.has(v.id) && !liveCuts.has(v.id) && !v.task).map((v) => v.id);
  if (earlier.length)
    cols.push({
      key: "earlier",
      earlier: true,
      cuts: earlier,
      outputs: [],
      media: [],
    });
  const turns: Col[] = [];
  for (const s of main)
    s.turns.forEach((tr, i) =>
      turns.push({
        key: `${s.id}#${tr.n ?? i + 1}`,
        session: { created: s.created, first: i === 0 },
        turn: tr,
        cuts: (tr.made?.cuts ?? []).filter((v) => known.has(v) && mine(v)),
        outputs: (tr.made?.outputs ?? []).filter(shown),
        media: tr.made?.media ?? [],
        t0: secs(tr.started),
        t1: secs(tr.ended),
      }),
    );
  if (live)
    turns.push({
      key: "live",
      live,
      cuts: live.cuts.filter((v) => known.has(v) && mine(v)),
      outputs: [],
      media: [],
      t0: Math.max(0, ...turns.map((c) => c.t1 ?? 0)),
      t1: Infinity,
    });
  // which turn started each agent: the one running when it was queued
  const forks = new Map<string, Agent[]>();
  const other: Agent[] = [];
  for (const a of agents) {
    const q = a.task.queued_t ?? 0;
    const host = turns.find((c) => q >= (c.t0 ?? 0) - 2 && q <= (c.t1 ?? 0) + 2);
    if (host && a.task.by?.kind === "agent" && a.task.by.project === project) forks.set(host.key, [...(forks.get(host.key) ?? []), a]);
    else other.push(a);
  }
  for (const c of turns) {
    const fork = forks.get(c.key);
    if (!fork) {
      cols.push(c);
      continue;
    }
    // the turn splits where it started them: before on the left, what it did once they were on their way on the right
    const items = c.turn?.items ?? [];
    let at = -1;
    items.forEach((it, i) => {
      if (it.kind === "tool" && /task_start/.test(it.name)) at = i;
    });
    const rest = c.turn && at >= 0 ? items.slice(at + 1) : [];
    // how the turn ended is told on its right half
    const head = c.turn && at >= 0 ? { ...c.turn, items: items.slice(0, at + 1), ...(rest.length ? { status: "done", error: undefined } : {}) } : c.turn;
    const tail = rest.length ? { ...c.turn!, request: "", items: rest } : undefined;
    cols.push({ ...c, turn: head, cuts: [], outputs: [], media: [] });
    cols.push({ key: `fork:${c.key}`, fork, origin: c.key, cuts: [], outputs: [], media: [] });
    if (tail || c.cuts.length || c.outputs.length || c.media.length)
      cols.push({ key: `merge:${c.key}`, merge: true, origin: c.key, tail, cuts: c.cuts, outputs: c.outputs, media: c.media, t1: c.t1 });
  }
  if (other.length) cols.push({ key: "fork:other", fork: other, cuts: [], outputs: [], media: [] });
  return cols;
}

/** The data-card key of a column's first card. */
function firstCard(c: Col) {
  if (c.turn || c.live) return `t:${c.key}`;
  if (c.tail) return `r:${c.key}`;
  if (c.cuts.length) return `c:${c.cuts[0]}`;
  if (c.outputs.length) return `o:${c.outputs[0]}`;
  if (c.media.length) return `m:${c.key}`;
  return "";
}

/** The cards in an agent's lane after its own card, in order. */
function laneCards(a: Agent, versions: Version[], project: string) {
  const vs = versions.filter((v) => v.task === a.task.id).map((v) => v.id);
  const outs = a.task.deliver === "part" ? [] : a.task.outputs;
  const here = a.task.project.id === project;
  return {
    versions: here ? vs : [],
    outputs: outs,
    parts: a.task.files.map((f) => f.path).filter((p) => !outs.includes(p)),
    keys: [
      ...a.task.files.filter((f) => !outs.includes(f.path)).map((f) => `p:${a.task.id}:${f.path}`),
      ...(here ? vs.map((v) => `c:${v}`) : []),
      ...outs.map((o) => `o:${a.task.id}:${o}`),
    ],
  };
}

export default function Canvas({
  t,
  project,
  sessions,
  versions,
  live,
  working,
  composer,
  crew,
  onOpenVersion,
}: {
  t: T;
  project: string;
  sessions: Session[] | null;
  versions: Version[] | null;
  live: LiveTurn | null;
  working: boolean;
  composer: ReactNode;
  crew: Crew;
  onOpenVersion: (id: string) => void;
}) {
  const cols = useMemo(
    () => columns(sessions ?? [], versions ?? [], live, crew.agents, project),
    [sessions, versions, live, crew.agents, project],
  );
  const now = useNow(crew.agents.some((a) => a.task.status === "running"));
  const [cams, setCams] = useState<Cam[] | null>(null); // several videos side by side
  const byId = useMemo(() => new Map((versions ?? []).map((v) => [v.id, v])), [versions]);
  const boxRef = useRef<HTMLDivElement>(null);
  const worldRef = useRef<HTMLDivElement>(null);
  const zoomRef = useRef<HTMLSpanElement>(null);
  const vpRef = useRef<SVGRectElement>(null);
  const composerRef = useRef<HTMLDivElement>(null);
  const view = useRef<View>({ x: 40, y: 40, k: 1 });
  const fly = useRef(0);
  const follow = useRef(true);
  const placed = useRef(false); // the camera found the latest card once
  const [boxes, setBoxes] = useState<Map<string, Box>>(new Map());
  const [pick, setPick] = useState<string | null>(null); // first version chosen for comparing
  const [pair, setPair] = useState<[string, string] | null>(null); // two versions side by side
  const compare = (id: string) => {
    if (!pick) setPick(id);
    else if (pick === id) setPick(null);
    else {
      setPair(vnum(pick) < vnum(id) ? [pick, id] : [id, pick]);
      setPick(null);
    }
  };
  const [mapOn, setMapOn] = useState(() => localStorage.getItem("lev.canvasMap") !== "0");
  const mapK = useRef<{ k: number; x: number; y: number } | null>(null);

  // ---- camera ----

  const frameOnMap = useCallback(() => {
    const r = vpRef.current;
    const m = mapK.current;
    const box = boxRef.current;
    if (!r || !m || !box) return;
    const v = view.current;
    const lim = (a: number, max: number) => Math.max(1, Math.min(max - 1, a));
    const x0 = lim(m.x + (-v.x / v.k) * m.k, MAPW);
    const y0 = lim(m.y + (-v.y / v.k) * m.k, MAPH);
    const x1 = lim(m.x + ((box.clientWidth - v.x) / v.k) * m.k, MAPW);
    const y1 = lim(m.y + ((box.clientHeight - v.y) / v.k) * m.k, MAPH);
    r.setAttribute("x", String(x0));
    r.setAttribute("y", String(y0));
    r.setAttribute("width", String(Math.max(3, x1 - x0)));
    r.setAttribute("height", String(Math.max(3, y1 - y0)));
  }, []);

  const apply = useCallback(() => {
    const w = worldRef.current;
    const v = view.current;
    if (w) {
      w.style.transform = `translate(${v.x}px, ${v.y}px) scale(${v.k})`;
      w.classList.toggle("far", v.k < FAR);
    }
    boxRef.current?.style.setProperty("--gk", `${24 * v.k}px`);
    boxRef.current?.style.setProperty("--gx", `${v.x}px`);
    boxRef.current?.style.setProperty("--gy", `${v.y}px`);
    if (zoomRef.current) zoomRef.current.textContent = `${Math.round(v.k * 100)}%`;
    frameOnMap();
  }, [frameOnMap]);

  const halt = () => {
    cancelAnimationFrame(fly.current);
    fly.current = 0;
  };

  const glide = useCallback(
    (to: View) => {
      halt();
      const box = boxRef.current;
      if (!box || reducedMotion()) {
        view.current = to;
        return apply();
      }
      const a = { ...view.current };
      const cx = box.clientWidth / 2;
      const cy = box.clientHeight / 2;
      const mid = (v: View) => ({ x: (cx - v.x) / v.k, y: (cy - v.y) / v.k });
      const p = mid(a);
      const q = mid(to);
      const far = Math.hypot(p.x - q.x, p.y - q.y) * Math.min(a.k, to.k);
      const ms = Math.min(700, 300 + far * 0.18 + Math.abs(Math.log(to.k / a.k)) * 220);
      const t0 = performance.now();
      const step = (now: number) => {
        const s = Math.min(1, (now - t0) / ms);
        const e = s < 0.5 ? 4 * s ** 3 : 1 - (-2 * s + 2) ** 3 / 2;
        const k = a.k * (to.k / a.k) ** e;
        view.current =
          a.k === to.k
            ? { k: to.k, x: a.x + (to.x - a.x) * e, y: a.y + (to.y - a.y) * e }
            : {
                k,
                x: cx - (p.x + (q.x - p.x) * e) * k,
                y: cy - (p.y + (q.y - p.y) * e) * k,
              };
        apply();
        fly.current = s < 1 ? requestAnimationFrame(step) : 0;
        if (s >= 1) {
          view.current = to;
          apply();
        }
      };
      fly.current = requestAnimationFrame(step);
    },
    [apply],
  );

  /** The free area between the top of the canvas and the floating input box. */
  const free = () => {
    const box = boxRef.current!;
    const c = composerRef.current;
    const bottom = c ? c.getBoundingClientRect().top - box.getBoundingClientRect().top - 16 : box.clientHeight - 16;
    const top = 66; // below the zoom bar and the minimap
    return { top, bottom, h: bottom - top };
  };

  /** Bring a card into view: centered if it fits, else its end (the newest words) just above the input box. */
  const focusCard = useCallback(
    (key: string, still = false) => {
      const box = boxRef.current;
      const el = box?.querySelector<HTMLElement>(`[data-card="${CSS.escape(key)}"]`);
      const b = el && boxOf(el);
      if (!box || !b) return;
      const v = view.current;
      const k = Math.min(v.k < 0.6 || v.k > 1.4 ? 1 : v.k, (box.clientWidth - 40) / b.w);
      const f = free();
      const x = (box.clientWidth - b.w * k) / 2 - b.x * k;
      const y = b.h * k <= f.h ? f.top + Math.min(40, (f.h - b.h * k) / 2) - b.y * k : f.bottom - (b.y + b.h) * k;
      const to = { k, x, y };
      if (still) {
        halt();
        view.current = to;
        apply();
      } else glide(to);
    },
    [apply, glide],
  );

  /** A card's box in world coordinates. */
  const boxOf = (el: HTMLElement): Box | null => {
    const w = worldRef.current;
    if (!w) return null;
    const a = w.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    const k = view.current.k;
    return {
      x: (r.left - a.left) / k,
      y: (r.top - a.top) / k,
      w: r.width / k,
      h: r.height / k,
    };
  };

  const fit = useCallback(() => {
    const box = boxRef.current;
    const w = worldRef.current;
    if (!box || !w || !w.scrollWidth) return;
    follow.current = false;
    const ww = w.scrollWidth;
    const wh = w.scrollHeight;
    const f = free();
    const k = Math.max(0.05, Math.min(1, (box.clientWidth - 60) / ww, (f.h - 20) / wh));
    // far cards are shorter: measure again once the zoom has made them compact
    glide({
      k,
      x: (box.clientWidth - ww * k) / 2,
      y: f.top + Math.max(8, (f.h - wh * k) / 2),
    });
  }, [glide]);

  const zoom = useCallback(
    (f: number, cx?: number, cy?: number, smooth = false) => {
      const box = boxRef.current;
      if (!box) return;
      const v = view.current;
      const x = cx ?? box.clientWidth / 2;
      const y = cy ?? box.clientHeight / 2;
      const k = Math.max(0.05, Math.min(2, v.k * f));
      const to = {
        k,
        x: x - (x - v.x) * (k / v.k),
        y: y - (y - v.y) * (k / v.k),
      };
      follow.current = false;
      if (smooth) glide(to);
      else {
        halt();
        view.current = to;
        apply();
      }
    },
    [apply, glide],
  );

  const lastCol = cols[cols.length - 1];
  const latestKey = !lastCol
    ? ""
    : live
      ? "t:live"
      : lastCol.turn
        ? `t:${lastCol.key}`
        : lastCol.fork
          ? `f:${lastCol.key}`
          : lastCol.cuts.length
            ? `c:${lastCol.cuts.at(-1)}`
            : firstCard(lastCol);
  const latest = useCallback(() => {
    follow.current = true;
    if (latestKey) focusCard(latestKey);
  }, [focusCard, latestKey]);

  // ---- measure the cards (lines, minimap) whenever anything changes size ----

  const measure = useCallback(() => {
    const w = worldRef.current;
    if (!w) return;
    const next = new Map<string, Box>();
    for (const el of w.querySelectorAll<HTMLElement>("[data-card]")) {
      const b = boxOf(el);
      if (b) next.set(el.dataset.card!, b);
    }
    setBoxes(next);
  }, []);

  useLayoutEffect(() => {
    const w = worldRef.current;
    if (!w) return;
    const ro = new ResizeObserver(() => {
      measure();
      if (follow.current && placed.current && working && latestKey) focusCard(latestKey);
    });
    ro.observe(w);
    for (const el of w.querySelectorAll("[data-card]")) ro.observe(el);
    return () => ro.disconnect();
  }, [cols, measure, focusCard, latestKey, working]);

  // first time there is something: show the latest card; a new turn: follow it again
  useEffect(() => {
    if (!latestKey) return;
    if (!placed.current) {
      placed.current = true;
      requestAnimationFrame(() => focusCard(latestKey, true));
    } else if (follow.current) focusCard(latestKey);
  }, [latestKey, focusCard]);
  const hasLive = !!live;
  useEffect(() => {
    if (hasLive) follow.current = true; // you just asked for something: watch it
  }, [hasLive]);
  useEffect(() => apply(), [apply]);

  // ---- mouse, touch, wheel, keys ----

  useEffect(() => {
    const box = boxRef.current;
    if (!box) return;
    const pts = new Map<number, { x: number; y: number }>();
    let moved = false;
    let pinch = 0;
    const skip = (e: Event, mouse: boolean) =>
      !!(e.target as Element).closest(
        mouse
          ? "button, a, video, audio, input, textarea, select, summary, .cv-text, .cv-composer, .cv-tools, .cv-map"
          : "button, a, video, audio, input, textarea, select, summary, .cv-composer, .cv-tools, .cv-map",
      );
    const down = (e: PointerEvent) => {
      if ((e.button && e.button !== 1) || skip(e, e.pointerType === "mouse")) return;
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      moved = false;
      if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        pinch = Math.hypot(a.x - b.x, a.y - b.y);
      }
    };
    const move = (e: PointerEvent) => {
      const p = pts.get(e.pointerId);
      if (!p) return;
      const dx = e.clientX - p.x;
      const dy = e.clientY - p.y;
      if (!moved && Math.hypot(dx, dy) < 5 && pts.size === 1) return;
      if (!moved) {
        moved = true;
        follow.current = false;
        halt();
        box.classList.add("is-drag");
        try {
          box.setPointerCapture(e.pointerId);
        } catch {
          /* already up */
        }
      }
      p.x = e.clientX;
      p.y = e.clientY;
      if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        const r = box.getBoundingClientRect();
        const now = Math.hypot(a.x - b.x, a.y - b.y);
        if (pinch) zoom(now / pinch, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top);
        pinch = now;
      } else {
        view.current = {
          ...view.current,
          x: view.current.x + dx,
          y: view.current.y + dy,
        };
        apply();
      }
    };
    const up = (e: PointerEvent) => {
      if (!pts.delete(e.pointerId)) return;
      pinch = 0;
      box.classList.remove("is-drag");
    };
    const wheel = (e: WheelEvent) => {
      const el = e.target as Element;
      if (el.closest(".cv-composer, .cv-tools, .cv-map")) return;
      // a scrolling part of a card scrolls itself (and doesn't drag the canvas along at its end)
      if (!e.ctrlKey && !e.metaKey && Math.abs(e.deltaY) >= Math.abs(e.deltaX))
        for (let x: Element | null = el; x && x !== box; x = x.parentElement)
          if (x.scrollHeight > x.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(x).overflowY)) return;
      e.preventDefault();
      follow.current = false;
      halt();
      const r = box.getBoundingClientRect();
      if (e.ctrlKey || e.metaKey)
        zoom(Math.exp(-e.deltaY * (e.deltaMode ? 0.05 : 0.006)), e.clientX - r.left, e.clientY - r.top);
      else {
        view.current = {
          ...view.current,
          x: view.current.x - e.deltaX,
          y: view.current.y - e.deltaY,
        };
        apply();
      }
    };
    box.addEventListener("pointerdown", down);
    box.addEventListener("pointermove", move);
    box.addEventListener("pointerup", up);
    box.addEventListener("pointercancel", up);
    box.addEventListener("wheel", wheel, { passive: false });
    return () => {
      box.removeEventListener("pointerdown", down);
      box.removeEventListener("pointermove", move);
      box.removeEventListener("pointerup", up);
      box.removeEventListener("pointercancel", up);
      box.removeEventListener("wheel", wheel);
    };
  }, [apply, zoom]);

  const onKey = (e: React.KeyboardEvent) => {
    if (e.key === "Escape" && pick) return setPick(null);
    if ((e.target as Element).closest("input, textarea, select, video, audio")) return;
    if (e.key === "0") return fit();
    if (e.key === "+" || e.key === "=") return zoom(1.2, undefined, undefined, true);
    if (e.key === "-") return zoom(1 / 1.2, undefined, undefined, true);
    const dir = (
      {
        ArrowLeft: [-1, 0],
        ArrowRight: [1, 0],
        ArrowUp: [0, -1],
        ArrowDown: [0, 1],
      } as Record<string, number[]>
    )[e.key];
    const el = (e.target as Element).closest<HTMLElement>("[data-card]");
    const p = el && boxes.get(el.dataset.card!);
    if (!dir || !p || e.target !== el) return;
    e.preventDefault();
    let best = "";
    let min = 1e9;
    for (const [id, q] of boxes) {
      const dx = q.x - p.x;
      const dy = q.y - p.y;
      const f = dx * dir[0] + dy * dir[1];
      const side = Math.abs(dx * dir[1]) + Math.abs(dy * dir[0]);
      if (f > 0 && f + side * 2 < min) {
        min = f + side * 2;
        best = id;
      }
    }
    if (!best) return;
    follow.current = false;
    boxRef.current?.querySelector<HTMLElement>(`[data-card="${CSS.escape(best)}"]`)?.focus({ preventScroll: true });
    focusCard(best);
  };

  // ---- minimap ----

  const all = [...boxes.entries()];
  let map: ReactNode = null;
  if (mapOn && all.length) {
    const w = Math.max(...all.map(([, b]) => b.x + b.w));
    const h = Math.max(...all.map(([, b]) => b.y + b.h));
    const k = Math.min((MAPW - 16) / w, (MAPH - 16) / h);
    mapK.current = { k, x: (MAPW - w * k) / 2, y: (MAPH - h * k) / 2 };
    const m = mapK.current;
    const toMap = (e: React.PointerEvent<SVGSVGElement>, smooth: boolean) => {
      const box = boxRef.current;
      if (!box) return;
      const r = e.currentTarget.getBoundingClientRect();
      const x = (((e.clientX - r.left) * MAPW) / r.width - m.x) / m.k;
      const y = (((e.clientY - r.top) * MAPH) / r.height - m.y) / m.k;
      const v = view.current;
      const to = {
        k: v.k,
        x: box.clientWidth / 2 - x * v.k,
        y: box.clientHeight / 2 - y * v.k,
      };
      follow.current = false;
      if (smooth) glide(to);
      else {
        halt();
        view.current = to;
        apply();
      }
    };
    map = (
      <div className="cv-map" aria-label={t("cvMapLabel")}>
        <svg
          viewBox={`0 0 ${MAPW} ${MAPH}`}
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            toMap(e, true);
          }}
          onPointerMove={(e) => {
            if (e.buttons) toMap(e, false);
          }}
        >
          {all.map(([id, b]) => (
            <rect
              key={id}
              x={m.x + b.x * k}
              y={m.y + b.y * k}
              width={Math.max(2, b.w * k)}
              height={Math.max(2, b.h * k)}
              rx="1"
              className={id.startsWith("t:") ? "turn" : id.startsWith("a:") ? "agent" : "made"}
            />
          ))}
          <rect ref={vpRef} className="vp" rx="2" />
        </svg>
      </div>
    );
  } else mapK.current = null;
  useEffect(() => frameOnMap());

  // ---- lines: turn to turn in a conversation, version to the version it was made from ----

  const lines: ReactNode[] = [];
  cols.forEach((c, i) => {
    const prev = cols[i - 1];
    if (c.turn && prev?.turn && !c.session?.first) {
      const a = boxes.get(`t:${prev.key}`);
      const b = boxes.get(`t:${c.key}`);
      if (a && b) {
        const x1 = a.x + a.w;
        const y1 = a.y + 36;
        const x2 = b.x;
        const y2 = b.y + 36;
        lines.push(
          <path key={`f${c.key}`} className="flow" d={`M${x1} ${y1}C${x1 + 40} ${y1} ${x2 - 40} ${y2} ${x2} ${y2}`} />,
        );
      }
    }
  });
  // ---- lines of the agents: out of the turn that started them, along their lane, back into the turn that used it ----
  const curve = (x1: number, y1: number, x2: number, y2: number) => {
    const bend = Math.max(36, Math.abs(x2 - x1) / 2);
    return `M${x1} ${y1}C${x1 + bend} ${y1} ${x2 - bend} ${y2} ${x2} ${y2}`;
  };
  cols.forEach((c, ci) => {
    if (!c.fork) return;
    const from = c.origin ? boxes.get(`t:${c.origin}`) : undefined;
    const merge = cols.find((x) => x.merge && x.origin === c.origin && c.origin);
    for (const a of c.fork) {
      const card = boxes.get(`a:${a.task.id}`);
      if (!card) continue;
      const st = a.task.status;
      const style = { "--agent": a.color } as CSSProperties;
      const cls = `crew-line is-${st}`;
      if (from)
        lines.push(
          <path key={`fk${a.task.id}`} className={cls} style={style}
                d={curve(from.x + from.w, from.y + Math.min(from.h / 2, 48), card.x, card.y + 34)} />,
        );
      let prev = card;
      for (const k of laneCards(a, versions ?? [], project).keys) {
        const b = boxes.get(k);
        if (!b) continue;
        lines.push(
          <path key={`ln${a.task.id}${k}`} className={cls} style={style}
                d={curve(prev.x + prev.w, prev.y + Math.min(prev.h / 2, 34), b.x, b.y + Math.min(b.h / 2, 34))} />,
        );
        prev = b;
      }
      // back into the turn that used its work
      const f = a.task.finished_t;
      if (OPEN(st) || !f) continue;
      let target = "";
      const origin = cols.find((x) => x.key === c.origin);
      if (merge && origin && (origin.live || f <= (origin.t1 ?? 0) + 2)) target = firstCard(merge);
      else target = cols.slice(ci + 1).find((x) => (x.turn || x.live) && (x.t1 ?? 0) >= f - 2)?.key ?? "";
      if (target && !target.includes(":")) target = `t:${target}`;
      const b = target ? boxes.get(target) : undefined;
      if (b && b.x > prev.x)
        lines.push(
          <path key={`mg${a.task.id}`} className={`${cls} is-merge`} style={style}
                d={curve(prev.x + prev.w, prev.y + Math.min(prev.h / 2, 34), b.x, b.y + Math.min(b.h / 2, 48))} />,
        );
    }
  });
  for (const v of versions ?? []) {
    if (!v.parent) continue;
    const a = boxes.get(`c:${v.parent}`);
    const b = boxes.get(`c:${v.id}`);
    if (!a || !b) continue;
    let d: string;
    if (Math.abs(a.x - b.x) < 4) {
      const x = a.x;
      const y1 = a.y + a.h / 2;
      const y2 = b.y + b.h / 2;
      d = `M${x} ${y1}C${x - 56} ${y1} ${x - 56} ${y2} ${x} ${y2}`;
    } else {
      const x1 = a.x + a.w;
      const y1 = a.y + a.h / 2;
      const x2 = b.x;
      const y2 = b.y + Math.min(b.h / 2, 60);
      const bend = Math.max(40, (x2 - x1) / 2);
      d = `M${x1} ${y1}C${x1 + bend} ${y1} ${x2 - bend} ${y2} ${x2} ${y2}`;
    }
    lines.push(<path key={`v${v.id}`} className="from" d={d} />);
  }

  // ---- cards ----

  const empty = !cols.length && sessions !== null;

  return (
    <div className="cv" ref={boxRef} onKeyDown={onKey} aria-label={t("cvLabel")}>
      {empty && <p className="cv-empty">{t("cvEmpty")}</p>}
      <div className="cv-world" ref={worldRef}>
        <svg className="cv-lines" aria-hidden="true">
          {lines}
        </svg>
        {cols.map((c) =>
          c.fork ? (
            <section key={c.key} className="cv-col cv-fork">
              <ForkHead
                id={`f:${c.key}`}
                agents={c.fork}
                started={!!c.origin}
                t={t}
                onWatch={(list) => setCams(list)}
                project={project}
                versions={versions ?? []}
                onOpenVersion={onOpenVersion}
              />
              {c.fork.map((a) => {
                const lane = laneCards(a, versions ?? [], project);
                return (
                  <div key={a.task.id} className={`crew-lane is-${a.task.status}`} style={{ "--agent": a.color } as CSSProperties}>
                    <AgentCard a={a} t={t} now={now} project={project} onStop={crew.stop} />
                    {a.task.files
                      .filter((f) => lane.parts.includes(f.path))
                      .map((f) => (
                        <PartCard key={f.path} id={`p:${a.task.id}:${f.path}`} path={f.path} mtime={f.mtime}
                                  project={a.task.project.id} t={t} />
                      ))}
                    {lane.versions.map((v) =>
                      byId.get(v) ? (
                        <VersionCard
                          key={v}
                          v={byId.get(v)!}
                          t={t}
                          project={project}
                          pick={pick}
                          onCompare={() => compare(v)}
                          onOpen={() => onOpenVersion(v)}
                        />
                      ) : null,
                    )}
                    {lane.outputs.map((o) => (
                      <OutputCard key={o} id={`o:${a.task.id}:${o}`} path={o} t={t} project={a.task.project.id} />
                    ))}
                  </div>
                );
              })}
            </section>
          ) : (
          <section key={c.key} className={`cv-col${c.session?.first && c !== cols[0] ? " new-session" : ""}${c.merge ? " cv-merge" : ""}`}>
            {c.session?.first && (
              <div className="cv-session num">
                {t("cvSession", {
                  when: fmtWhen(c.session.created ?? undefined),
                })}
              </div>
            )}
            {c.earlier && <div className="cv-session">{t("cvEarlier")}</div>}
            {c.turn && <TurnCard id={`t:${c.key}`} turn={c.turn} t={t} />}
            {c.tail && <TurnCard id={`r:${c.key}`} turn={c.tail} t={t} back />}
            {c.live && <LiveCard id={`t:${c.key}`} live={c.live} t={t} working={working} />}
            {c.cuts.map((v) =>
              byId.get(v) ? (
                <VersionCard
                  key={v}
                  v={byId.get(v)!}
                  t={t}
                  project={project}
                  pick={pick}
                  onCompare={() => compare(v)}
                  onOpen={() => onOpenVersion(v)}
                />
              ) : null,
            )}
            {c.outputs.map((o) => (
              <OutputCard key={o} path={o} t={t} project={project} />
            ))}
            {c.media.length > 0 && <MediaCard id={`m:${c.key}`} paths={c.media} t={t} project={project} />}
          </section>
          ),
        )}
      </div>
      {crew.agents.length > 0 && (
        <Dock
          crew={crew}
          t={t}
          working={working}
          onMe={latest}
          onAgent={(id) => {
            follow.current = false;
            focusCard(`a:${id}`);
          }}
        />
      )}
      {cams && (
        <div className="modal-bg" onClick={() => setCams(null)}>
          <div className="modal mcam-modal" role="dialog" aria-modal="true" aria-label={t("crewWall")} onClick={(e) => e.stopPropagation()}>
            <div className="mcam-top">
              <h2 className="display">{t("crewWall")}</h2>
              <button type="button" className="btn btn-line btn-small" onClick={() => setCams(null)}>
                {t("close")}
              </button>
            </div>
            <MultiCam cams={cams} t={t} />
          </div>
        </div>
      )}
      <div className="cv-tools" role="group" aria-label={t("cvLabel")}>
        <button
          type="button"
          onClick={() => zoom(1 / 1.25, undefined, undefined, true)}
          aria-label={t("cvZoomOut")}
          title={t("cvZoomOut")}
        >
          −
        </button>
        <span className="num" ref={zoomRef}>
          100%
        </span>
        <button
          type="button"
          onClick={() => zoom(1.25, undefined, undefined, true)}
          aria-label={t("cvZoomIn")}
          title={t("cvZoomIn")}
        >
          +
        </button>
        <button type="button" onClick={fit}>
          {t("cvFit")}
        </button>
        <button type="button" onClick={latest}>
          {t("cvLatest")}
        </button>
        <button
          type="button"
          className="cv-mapbtn"
          aria-pressed={mapOn}
          onClick={() => {
            localStorage.setItem("lev.canvasMap", mapOn ? "0" : "1");
            setMapOn(!mapOn);
          }}
        >
          {t("cvMap")}
        </button>
      </div>
      {map}
      {pick && (
        <div className="cv-pickhint" role="status">
          {t("cvComparePick", { v: pick })}
          <button type="button" className="link" onClick={() => setPick(null)}>
            {t("cvCompareCancel")}
          </button>
        </div>
      )}
      {pair && byId.get(pair[0]) && byId.get(pair[1]) && (
        <Compare
          t={t}
          project={project}
          a={byId.get(pair[0])!}
          b={byId.get(pair[1])!}
          onOpen={(id) => {
            setPair(null);
            onOpenVersion(id);
          }}
          onClose={() => setPair(null)}
        />
      )}
      <div className="cv-composer" ref={composerRef}>
        {composer}
      </div>
    </div>
  );
}

// ---- cards ----

function Steps({ items, t }: { items: Extract<SavedItem, { kind: "tool" }>[]; t: T }) {
  const bad = items.filter((i) => i.error).length;
  return (
    <details className="cv-steps cv-detail">
      <summary>
        <span className="tool-dot" aria-hidden="true" />{" "}
        {items.length === 1 ? t("cvStep1") : t("cvSteps", { n: items.length })}
        {bad > 0 && <span className="err-text"> · {t("cvStepsBad", { n: bad })}</span>}
      </summary>
      <div className="cv-steps-list">
        {items.map((i, k) => (
          <div key={k} className={i.error ? "tool err" : "tool"}>
            <code>{i.call}</code>
            {i.result.slice(0, 3).map((l, j) => (
              <div key={j} className="tool-result">
                <span className="dim">{j === 0 ? "⎿ " : "   "}</span>
                {l}
              </div>
            ))}
          </div>
        ))}
      </div>
    </details>
  );
}

function TurnCard({ id, turn, t, back = false }: { id: string; turn: SavedTurn; t: T; back?: boolean }) {
  // text and runs of tool calls, in order
  const parts: ReactNode[] = [];
  let run: Extract<SavedItem, { kind: "tool" }>[] = [];
  const flush = () => {
    if (run.length) parts.push(<Steps key={`s${parts.length}`} items={run} t={t} />);
    run = [];
  };
  for (const it of turn.items ?? []) {
    if (it.kind === "tool") run.push(it);
    else if (it.kind === "text") {
      flush();
      parts.push(
        <div key={`x${parts.length}`} className="cv-text cv-detail">
          <Markdown text={it.text} />
        </div>,
      );
    }
  }
  flush();
  return (
    <article className={`cv-card cv-turn${back ? " cv-back" : ""}`} data-card={id} tabIndex={0}>
      {back ? (
        <div className="cv-backhead">
          <span className="crew-forkglyph" aria-hidden="true">
            ⑂
          </span>{" "}
          {t("crewBack")}
        </div>
      ) : (
        <div className="cv-req cv-text">
          <span className="pre">{turn.request}</span>
        </div>
      )}
      <div className="cv-body cv-detail">{parts}</div>
      {turn.status !== "done" && (
        <div className={`cv-state ${turn.status}`}>
          {turn.status === "stopped" ? t("cvStopped") : t("cvFailed")}
          {turn.error ? ` · ${turn.error.slice(0, 160)}` : ""}
        </div>
      )}
      <div className="cv-when dim small num cv-detail">{fmtWhen(back ? turn.ended : turn.started)}</div>
    </article>
  );
}

function LiveCard({ id, live, t, working }: { id: string; live: LiveTurn; t: T; working: boolean }) {
  return (
    <article className="cv-card cv-turn live" data-card={id} tabIndex={0}>
      <div className="cv-req cv-text">
        <span className="pre">{live.request}</span>
      </div>
      <div className="cv-body cv-detail cv-live">{live.body}</div>
      {!working && <div className="cv-when dim small">{t("cvSaving")}</div>}
    </article>
  );
}

function VersionCard({
  v,
  t,
  project,
  pick,
  onCompare,
  onOpen,
}: {
  v: Version;
  t: T;
  project: string;
  pick: string | null;
  onCompare: () => void;
  onOpen: () => void;
}) {
  const [play, setPlay] = useState(false);
  const src = previewPath(v.id);
  return (
    <article
      className={`cv-card cv-made cv-version${pick === v.id ? " picked" : ""}`}
      data-card={`c:${v.id}`}
      tabIndex={0}
    >
      <div className="cv-pic">
        {v.preview ? (
          play ? (
            <video src={fileUrl(project, src)} controls autoPlay playsInline />
          ) : (
            <button
              type="button"
              className="cv-play"
              onClick={() => setPlay(true)}
              aria-label={t("cvPlay", { v: v.id })}
            >
              <img
                src={thumbUrl(project, src, v.created ?? "1")}
                alt=""
                loading="lazy"
                onError={(e) => e.currentTarget.remove()}
              />
              <span aria-hidden="true">▶</span>
            </button>
          )
        ) : (
          <div className="cv-nopic dim small">{v.rendering ? t("deskRendering", { v: v.id }) : t("deskNoPreview")}</div>
        )}
      </div>
      <div className="cv-made-info">
        <div className="cv-made-title">
          <b className="num">{v.id}</b> {v.title ? t("deskTitle", { title: v.title }) : ""}
        </div>
        <div className="dim small num cv-detail">
          {[
            v.by === "user" ? t("deskByUser") : t("deskByAgent"),
            t("deskSecs", { n: Math.round(v.duration * 10) / 10 }),
            v.segs === 1 ? t("deskSeg1") : t("deskSegs", { n: v.segs }),
            v.parent ? t("cvFrom", { v: v.parent }) : "",
          ]
            .filter(Boolean)
            .join(" · ")}
        </div>
        {v.note && <p className="cv-note cv-detail cv-text">{v.note}</p>}
        <div className="cv-actions cv-detail">
          <button type="button" className="btn btn-line btn-small" onClick={onOpen}>
            {t("cvOpenDesk")}
          </button>
          <button
            type="button"
            className={pick && pick !== v.id ? "btn btn-solid btn-small" : "btn btn-line btn-small"}
            aria-pressed={pick === v.id}
            onClick={onCompare}
          >
            {!pick ? t("cvCompare") : pick === v.id ? t("cvCompareCancel") : t("cvCompareWith", { v: pick })}
          </button>
        </div>
      </div>
    </article>
  );
}

function OutputCard({ path, t, project, id }: { path: string; t: T; project: string; id?: string }) {
  const kind = fileKind(path);
  return (
    <article className="cv-card cv-made cv-output" data-card={id ?? `o:${path}`} tabIndex={0}>
      <div className="cv-pic">
        {kind === "video" ? (
          <video src={fileUrl(project, path)} poster={thumbUrl(project, path)} controls preload="none" playsInline />
        ) : kind === "image" ? (
          <img src={thumbUrl(project, path)} alt="" loading="lazy" />
        ) : kind === "audio" ? (
          <audio src={fileUrl(project, path)} controls preload="none" />
        ) : null}
      </div>
      <div className="cv-made-info">
        <div className="cv-made-title">
          <span className="rec" aria-hidden="true" /> {t("cvOutput")} · <b>{baseName(path)}</b>
        </div>
        <div className="cv-actions cv-detail">
          <a className="btn btn-line btn-small" href={fileUrl(project, path, true)}>
            {t("download")}
          </a>
        </div>
        {kind === "video" && (
          <div className="cv-detail">
            <PublishCopy project={project} video={path} t={t} compact />
          </div>
        )}
      </div>
    </article>
  );
}

function MediaCard({ id, paths, t, project }: { id: string; paths: string[]; t: T; project: string }) {
  return (
    <article className="cv-card cv-made cv-media" data-card={id} tabIndex={0}>
      <div className="cv-made-title">{t("cvNewMedia", { n: paths.length })}</div>
      <ul className="cv-media-grid">
        {paths.slice(0, 12).map((p) => {
          const kind = fileKind(p);
          return (
            <li key={p} title={baseName(p)}>
              {kind === "video" || kind === "image" ? (
                <img src={thumbUrl(project, p)} alt="" loading="lazy" onError={(e) => e.currentTarget.remove()} />
              ) : (
                <span aria-hidden="true">{kind === "audio" ? "♪" : "·"}</span>
              )}
              <small className="cv-detail">{baseName(p)}</small>
            </li>
          );
        })}
      </ul>
    </article>
  );
}

// ---- the agents ----

/** Above a turn's lanes: how many it started, how they stand, and "side by side" once two have videos. */
function ForkHead({
  id,
  agents,
  started,
  t,
  project,
  versions,
  onWatch,
  onOpenVersion,
}: {
  id: string;
  agents: Agent[];
  started: boolean;
  t: T;
  project: string;
  versions: Version[];
  onWatch: (cams: Cam[]) => void;
  onOpenVersion: (id: string) => void;
}) {
  const count = (s: string) => agents.filter((a) => a.task.status === s).length;
  // one video per agent: its finished video, else the preview of its latest version
  const cams: Cam[] = [];
  for (const a of agents) {
    const out = a.task.outputs.find((o) => fileKind(o) === "video");
    const label = (
      <>
        <b className="num">{a.letter}</b> {a.task.title}
      </>
    );
    if (out) {
      cams.push({ key: a.task.id, label, color: a.color, src: fileUrl(a.task.project.id, out), poster: thumbUrl(a.task.project.id, out) });
      continue;
    }
    const v = [...versions].reverse().find((x) => x.task === a.task.id && x.preview);
    if (v && a.task.project.id === project)
      cams.push({
        key: a.task.id,
        label,
        color: a.color,
        src: fileUrl(project, previewPath(v.id)),
        poster: thumbUrl(project, previewPath(v.id), v.created ?? "1"),
        onOpen: () => onOpenVersion(v.id),
      });
  }
  return (
    <div className="crew-forkhead" data-card={id}>
      <span className="crew-forkglyph" aria-hidden="true">
        ⑂
      </span>
      <b>{started ? t("crewForked", { n: agents.length }) : t("crewOther")}</b>
      <span className="dim small">
        {t("crewSummary", { run: count("running"), wait: count("queued"), done: count("done") })}
      </span>
      {cams.length >= 2 && (
        <button type="button" className="btn btn-solid btn-small" onClick={() => onWatch(cams)}>
          {t("crewSideBySide", { n: cams.length })}
        </button>
      )}
    </div>
  );
}

/** One agent: its ring, what it is doing this second, a bead per step, time and money, its brief and notes. */
function AgentCard({ a, t, now, project, onStop }: { a: Agent; t: T; now: number; project: string; onStop: (id: string) => Promise<string> }) {
  const task = a.task;
  const st = task.status;
  const [stopping, setStopping] = useState(false);
  const [stopErr, setStopErr] = useState("");
  const n = nowOf(a, t);
  const last = said(a);
  const kind = task.deliver === "part" ? t("crewPart") : t("crewVideo");
  const where = task.where === "new" ? t("crewNewProject") : t("crewHere");
  const cost =
    st === "running" || st === "queued"
      ? t("crewLimit", { max: (task.max_cost_usd ?? 0).toFixed(2) })
      : t("crewCost", { cost: (task.cost_usd ?? 0).toFixed(2), max: (task.max_cost_usd ?? 0).toFixed(2) });
  return (
    <article className={`cv-card crew-card is-${st}`} data-card={`a:${task.id}`} tabIndex={0}>
      <header className="crew-head">
        <Badge letter={a.letter} color={a.color} status={st} size={40} />
        <div className="crew-name">
          <b>{task.title}</b>
          <span className="dim small cv-detail">
            {kind} · {where}
          </span>
        </div>
        <span className={`crew-pill is-${st}`}>{t(statusKey(st))}</span>
      </header>
      <NowLine now={n} />
      {last && n?.kind !== "say" && (
        <div className="crew-said cv-text cv-detail">
          <Markdown text={last.length > 600 ? last.slice(0, 600) + "…" : last} />
        </div>
      )}
      <Beads steps={a.steps} t={t} />
      <div className="crew-meta num cv-detail">
        <span>⏱ {fmtClock(elapsed(task, now))}</span>
        <span>{cost}</span>
        {task.where === "new" && task.project.id !== project && (
          <a href={`/?p=${encodeURIComponent(task.project.id)}`}>{t("crewOpenProject")} ›</a>
        )}
        {OPEN(st) && (
          <button
            type="button"
            className="link"
            disabled={stopping}
            onClick={async () => {
              setStopping(true);
              const e = await onStop(task.id);
              setStopErr(e);
              setStopping(false);
            }}
          >
            {stopping ? t("crewStopping") : t("crewStop")}
          </button>
        )}
      </div>
      {stopErr && <div className="cv-state failed">{stopErr}</div>}
      {task.error && st !== "done" && <div className={`cv-state ${st === "stopped" ? "stopped" : "failed"}`}>{task.error.slice(0, 300)}</div>}
      {task.notes && (
        <details className="crew-fold cv-detail">
          <summary>{t("crewNotes")}</summary>
          <div className="cv-text">
            <Markdown text={task.notes} />
          </div>
        </details>
      )}
      {task.brief && (
        <details className="crew-fold cv-detail">
          <summary>{t("crewBrief")}</summary>
          <p className="pre cv-text">{task.brief}</p>
        </details>
      )}
    </article>
  );
}

/** A part a helper made, the moment it appears: pictures, videos (play on hover), sounds, notes as text. */
function PartCard({ id, path, mtime, project, t }: { id: string; path: string; mtime: number; project: string; t: T }) {
  const kind = fileKind(path);
  const text = /\.(md|txt|json|srt|csv)$/i.test(path);
  const [body, setBody] = useState<string | null>(null);
  useEffect(() => {
    if (!text) return;
    let off = false;
    fetch(`${fileUrl(project, path)}&v=${mtime}`)
      .then((r) => (r.ok ? r.text() : ""))
      .then((x) => !off && setBody(x))
      .catch(() => {});
    return () => {
      off = true;
    };
  }, [project, path, mtime, text]);
  return (
    <article className="cv-card cv-made crew-part" data-card={id} tabIndex={0}>
      {kind === "video" ? (
        <div className="cv-pic">
          <video
            src={fileUrl(project, path)}
            poster={thumbUrl(project, path, mtime)}
            muted
            loop
            playsInline
            preload="none"
            onMouseEnter={(e) => void e.currentTarget.play().catch(() => {})}
            onMouseLeave={(e) => e.currentTarget.pause()}
            controls
          />
        </div>
      ) : kind === "image" ? (
        <div className="cv-pic">
          <img src={thumbUrl(project, path, mtime)} alt="" loading="lazy" />
        </div>
      ) : kind === "audio" ? (
        <div className="crew-audio">
          <span className="crew-eq" aria-hidden="true">
            <i /><i /><i /><i /><i /><i /><i />
          </span>
          <audio src={fileUrl(project, path)} controls preload="none" />
        </div>
      ) : text && body !== null ? (
        <div className="crew-doc cv-text">
          {/\.md$/i.test(path) ? <Markdown text={body.slice(0, 6000)} /> : <pre>{body.slice(0, 4000)}</pre>}
        </div>
      ) : null}
      <div className="cv-made-info">
        <div className="cv-made-title">
          <span className="crew-part-glyph" aria-hidden="true">
            ✦
          </span>{" "}
          {t("crewPart")} · <b>{baseName(path)}</b>
        </div>
      </div>
    </article>
  );
}

/** On top of the canvas: every agent (you talk to 开拍; the others work in the background); click to go there. */
function Dock({
  crew,
  t,
  working,
  onMe,
  onAgent,
}: {
  crew: Crew;
  t: T;
  working: boolean;
  onMe: () => void;
  onAgent: (id: string) => void;
}) {
  const count = (s: string) => crew.agents.filter((a) => a.task.status === s).length;
  return (
    <div className="crew-dock" role="group" aria-label={t("crewAgentsLabel")}>
      <button type="button" className="crew-dock-item" onClick={onMe} title={t("crewMe")}>
        <Badge letter={t("crewMeLetter")} color="var(--a0)" status={working ? "running" : "idle"} size={28} />
        <span>{t("crewMe")}</span>
      </button>
      {crew.agents.map((a) => (
        <button
          type="button"
          key={a.task.id}
          className={`crew-dock-item is-${a.task.status}`}
          onClick={() => onAgent(a.task.id)}
          title={`${a.letter} · ${a.task.title} · ${t(statusKey(a.task.status))}`}
        >
          <Badge letter={a.letter} color={a.color} status={a.task.status} size={28} />
          <span className="crew-dock-name">{a.task.title}</span>
        </button>
      ))}
      <span className="crew-dock-sum num">
        {!crew.live && <span className="crew-off" title={t("crewOffline")} aria-label={t("crewOffline")} />}
        {t("crewSummary", { run: count("running"), wait: count("queued"), done: count("done") })}
        {crew.slots > 0 && (
          <span className="crew-slots" title={t("crewSlotsHint")}>
            {t("crewSlots", { n: crew.slots })}
          </span>
        )}
      </span>
    </div>
  );
}
