// Video wall demo (/?demo=wall, 2026-12-07): the page starts pure black with only the white controls;
// small preview clips (GET /api/preview: 480 px, 6 s, silent) are downloaded whole, and each one slides
// in from the right edge as soon as it is in — the first downloaded is the first shown, the rest follow
// in the order they arrive, until the wall fills the screen. Then a random cell swaps to another clip
// every few seconds, so the wall keeps moving.
// No stalls: a clip only goes on screen once it is fully downloaded (a blob), and at most LOADS
// downloads run at once so the first ones aren't slowed down by the rest.
import { useEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from "react";
import type { T } from "./common";
import "./wall.css";

type Clip = { url: string; n: number };
type Layer = { id: number; clip: Clip; from: string; out?: boolean; seek?: boolean };

const SWAP_MS = 2600; // one cell changes this often once the wall is full
const REVEAL_MS = 150;
const STALL_MS = 1200; // no new clip this long while filling: reuse the ones we have // at most one new cell this often while filling (a stream, not a jump)

const Icon = ({ d }: { d: string }) => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={d} />
  </svg>
);

function layout() {
  const w = innerWidth, h = innerHeight;
  const cols = Math.max(2, Math.round(w / (w < 640 ? 190 : 360)));
  const rowH = (w / cols) * 9 / 16;
  return { cols, rows: Math.ceil(h / rowH) };
}

export default function Wall({ t, children }: { t: T; children: ReactNode; works?: unknown }) {
  const still = useMemo(() => matchMedia("(prefers-reduced-motion: reduce)").matches, []);
  const [{ cols, rows }] = useState(layout);
  const slots = Math.min(cols * rows, 30);
  const [cells, setCells] = useState<Layer[][]>(() => Array.from({ length: slots }, () => []));
  const [paused, setPaused] = useState(still);
  const cellsRef = useRef(cells);
  cellsRef.current = cells;
  const pausedRef = useRef(paused);
  pausedRef.current = paused;
  const ready = useRef<Clip[]>([]);
  const done = useRef(false);
  const root = useRef<HTMLElement>(null);

  // pure black page while this demo is open
  useEffect(() => {
    document.documentElement.classList.add("wall-mode");
    return () => document.documentElement.classList.remove("wall-mode");
  }, []);

  // download clips: segment 0 of every video first (newest first), then other parts of the same videos
  useEffect(() => {
    const ac = new AbortController();
    const urls: string[] = [];
    const fmt = document.createElement("video").canPlayType('video/mp4; codecs="avc1.42E01E"') ? "mp4" : "webm";
    const LOADS = matchMedia("(pointer: coarse)").matches ? 2 : 3;
    (async () => {
      let list: { project: string; path: string }[] = [], segs = 1;
      try {
        const r = await (await fetch("/api/wall", { signal: ac.signal })).json();
        list = r.videos ?? [];
        segs = r.segments ?? 1;
      } catch {
        return;
      }
      const jobs: string[] = [];
      for (let s = 0; s < segs; s++)
        for (const v of list)
          jobs.push(`/api/preview?project=${encodeURIComponent(v.project)}&path=${encodeURIComponent(v.path)}&seg=${s}&fmt=${fmt}`);
      let next = 0;
      const worker = async () => {
        while (next < jobs.length && ready.current.length < slots && !ac.signal.aborted) {
          const url = jobs[next++];
          try {
            const r = await fetch(url, { signal: ac.signal });
            if (!r.ok) continue;
            const u = URL.createObjectURL(await r.blob());
            urls.push(u);
            ready.current.push({ url: u, n: ready.current.length });
          } catch {
            /* skip this one */
          }
        }
      };
      await Promise.all(Array.from({ length: LOADS }, worker));
      done.current = true;
    })();
    return () => {
      ac.abort();
      urls.forEach((u) => URL.revokeObjectURL(u));
    };
  }, [slots]);

  // fill the wall, one cell per REVEAL_MS, in the order the clips arrived; then keep swapping
  useEffect(() => {
    let shown = 0, rot = 0, id = 0, lastSwap = 0, count = 0, grew = Date.now();
    const tick = setInterval(() => {
      const have = ready.current;
      if (have.length !== count) {
        count = have.length;
        grew = Date.now();
      }
      if (shown < slots) {
        let clip: Clip | undefined, seek = false;
        if (shown < have.length) clip = have[shown];
        // nothing new for a while (slow server / network): fill the rest with what we have; clips that
        // arrive later come in through the swaps
        else if (have.length && (done.current || Date.now() - grew > STALL_MS)) {
          clip = have[shown % have.length]; // fewer clips than cells: reuse, starting at another moment
          seek = true;
        }
        if (!clip) return;
        const slot = shown++;
        const col = slot % cols;
        setCells((cs) => cs.map((c, k) => (k === slot ? [{ id: ++id, clip: clip!, seek, from: `${(cols - col) * 100}%` }] : c)));
        return;
      }
      const now = Date.now();
      if (pausedRef.current || still || !have.length || now - lastSwap < SWAP_MS) return;
      lastSwap = now;
      const slot = Math.floor(Math.random() * slots);
      const curN = cellsRef.current[slot]?.find((l) => !l.out)?.clip.n;
      let clip = have[rot++ % have.length];
      if (have.length > 1 && clip.n === curN) clip = have[rot++ % have.length];
      const layer: Layer = { id: ++id, clip, from: "100%", seek: clip.n === curN };
      setCells((cs) => cs.map((c, k) => (k === slot ? [...c.map((l) => ({ ...l, out: true })), layer] : c)));
      setTimeout(() => setCells((cs) => cs.map((c, k) => (k === slot ? c.filter((l) => !l.out) : c))), 1100);
    }, REVEAL_MS);
    return () => clearInterval(tick);
  }, [slots, cols, still]);

  useEffect(() => {
    root.current?.querySelectorAll("video").forEach((v) => (paused ? v.pause() : v.play().catch(() => {})));
  }, [paused]);

  return (
    <section ref={root} className="stage wall" style={{ "--cols": cols, "--p": 0 } as CSSProperties}>
      <div className="wall-grid" aria-hidden="true">
        {cells.map((layers, k) => (
          <div key={k} className={"wall-cell" + (layers.length > 1 ? " is-swap" : "")}>
            {layers.map((l) => (
              <video
                key={l.id}
                className={"wall-v" + (l.out ? " out" : " in")}
                style={{ "--from": l.from } as CSSProperties}
                src={l.clip.url}
                muted
                loop
                playsInline
                ref={(v) => {
                  if (v && !v.dataset.on) {
                    v.dataset.on = "1";
                    v.muted = true;
                    if (!pausedRef.current) v.play().catch(() => {});
                  }
                }}
                onLoadedMetadata={(e) => {
                  const v = e.currentTarget;
                  if (l.seek && v.duration) v.currentTime = Math.random() * v.duration;
                  else if (still) v.currentTime = 0.5;
                }}
              />
            ))}
          </div>
        ))}
      </div>

      <div className="stage-main">{children}</div>

      <div className="stage-ctl" role="group" aria-label={t("reelLabel")}>
        <button
          type="button"
          className="stage-icon stage-down"
          aria-label={t("allProjects")}
          title={t("allProjects")}
          onClick={() => document.getElementById("hm-projects-h")?.scrollIntoView({ behavior: still ? "auto" : "smooth" })}
        >
          <Icon d="M6 9l6 6 6-6" />
        </button>
        <button
          type="button"
          className="stage-icon stage-play"
          aria-label={paused ? t("reelPlay") : t("reelPause")}
          title={paused ? t("reelPlay") : t("reelPause")}
          onClick={() => setPaused((p) => !p)}
        >
          <Icon d={paused ? "M8 5l11 7-11 7z" : "M9 5v14M15 5v14"} />
        </button>
      </div>
    </section>
  );
}
