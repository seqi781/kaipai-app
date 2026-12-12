// Home first screen: a screening room of every finished video (lev/works.py via /api/works, newest first; a
// project's group — episodes, versions for other platforms — sits together), like the 开拍 v1 works page
// (2026-12-08, the user's screenshot). The start box is below it, then the projects.
// - plays one after another, muted, at most CAP seconds each; two <video>s take turns so the new one
//   slides in while the old one slides out; the picture keeps its shape, a blurred poster fills the sides
// - caption bottom-left (number, title, meta, progress, buttons); a strip of posters drifts along the bottom
// - scrolling down: the room falls back and darkens; off screen it pauses
// - reduced motion / data saver: nothing plays or drifts until the user presses Play
// Keyboard: ← / → switch videos while focus is in the room.
import { useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import { catLabel, fileUrl, thumbUrl, type T } from "./common";

export type Work = {
  project: string;
  project_name: string;
  category?: string | null;
  id: string;
  title: string;
  file: string; // output/…mp4
  aspect?: string | null;
  duration?: number | null;
  cover?: number | null; // the second whose frame is its cover
  group?: string | null;
  idea?: string | null;
  copy?: string | null; // its publishing copy (.md)
  version?: string | null; // the cut version it was exported from (v5)
  created?: string;
};

/** A finished video's cover frame. */
export const coverUrl = (w: { project: string; file: string; cover?: number | null }) =>
  thumbUrl(w.project, w.file, "", w.cover ?? undefined);

const CAP = 20; // seconds per video at most
const PIECE = 140; // strip item width (16:9 at the strip height) + gap, to work out how many copies fill the screen

const Chevron = ({ left }: { left?: boolean }) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={left ? "M15 5l-7 7 7 7" : "M9 5l7 7-7 7"} />
  </svg>
);

// works === null: still loading (a dark room of full height, so the page doesn't jump); [] → nothing
export default function Stage({ works: loaded, t, onNew }: { works: Work[] | null; t: T; onNew: () => void }) {
  const works = useMemo(() => loaded ?? [], [loaded]);
  const still = useMemo(
    () =>
      matchMedia("(prefers-reduced-motion: reduce)").matches ||
      (navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData === true,
    [],
  );
  const root = useRef<HTMLElement>(null);
  const vids = [useRef<HTMLVideoElement>(null), useRef<HTMLVideoElement>(null)];
  const backs = [useRef<HTMLDivElement>(null), useRef<HTMLDivElement>(null)];
  const prog = useRef<HTMLElement>(null);
  const slot = useRef(0); // which <video> is showing
  const [i, setI] = useState(-1);
  const iRef = useRef(-1);
  const [playing, setPlaying] = useState(!still);
  const [muted, setMuted] = useState(true);
  const [secs, setSecs] = useState<Record<string, number>>({});
  const [capKey, setCapKey] = useState(0); // restarts the caption fade-in
  const [announce, setAnnounce] = useState(false); // screen readers hear the title only after the user changes it
  const inView = useRef(true);
  const playingRef = useRef(playing);
  playingRef.current = playing;
  const mutedRef = useRef(muted);
  mutedRef.current = muted;
  const n = works.length;

  const cur = () => vids[slot.current].current;
  const run = () => {
    const v = cur();
    if (!v) return;
    if (playingRef.current && inView.current) v.play().catch(() => {});
    else v.pause();
  };

  const show = (to: number, dir = 1) => {
    if (!n) return;
    const next = ((to % n) + n) % n;
    const w = works[next];
    const old = cur();
    slot.current = 1 - slot.current;
    const v = cur(), b = backs[slot.current].current;
    if (!v || !b) return;
    if (root.current) root.current.dataset.dir = String(dir);
    // put the new one at its entry side instantly, then let it slide in; the old one leaves the other way
    v.classList.add("is-prep");
    v.classList.remove("is-on", "is-off");
    v.poster = coverUrl(w);
    v.src = fileUrl(w.project, w.file);
    v.muted = mutedRef.current;
    void v.offsetWidth;
    v.classList.remove("is-prep");
    v.classList.add("is-on");
    if (old && old !== v) {
      old.classList.remove("is-on");
      old.classList.add("is-off");
      setTimeout(() => {
        if (!old.classList.contains("is-on")) {
          old.pause();
          old.removeAttribute("src");
          old.load();
        }
      }, 1200);
    }
    b.style.backgroundImage = `url("${coverUrl(w)}")`;
    b.classList.add("is-on");
    backs[1 - slot.current].current?.classList.remove("is-on");
    if (prog.current) prog.current.style.transform = "scaleX(0)";
    iRef.current = next;
    setI(next);
    setCapKey((k) => k + 1);
    run();
  };
  const go = (d: number) => (n > 1 ? show(iRef.current + d, d) : ((cur()!.currentTime = 0), run()));
  const userGo = (d: number) => {
    setAnnounce(true);
    go(d);
  };

  // first video; the works list only changes when the page loads
  useEffect(() => {
    if (n) show(0, 1);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [n]);
  useEffect(run, [playing]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    vids.forEach((r) => r.current && (r.current.muted = muted));
  }, [muted]); // eslint-disable-line react-hooks/exhaustive-deps

  // off screen: pause; scrolling down: the room falls back and darkens
  useEffect(() => {
    const el = root.current;
    if (!el || !n) return;
    const io = new IntersectionObserver(
      ([en]) => {
        inView.current = en.intersectionRatio > 0.25;
        run();
      },
      { threshold: [0, 0.25, 0.5] },
    );
    io.observe(el);
    let raf = 0;
    const onScroll = () => {
      if (raf || still) return;
      raf = requestAnimationFrame(() => {
        raf = 0;
        el.style.setProperty("--p", Math.min(1, Math.max(0, scrollY / el.offsetHeight)).toFixed(3));
      });
    };
    addEventListener("scroll", onScroll, { passive: true });
    return () => {
      io.disconnect();
      removeEventListener("scroll", onScroll);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [n]);

  const onTime = (k: number) => {
    const v = vids[k].current;
    if (!v || k !== slot.current) return;
    const len = Math.min(CAP, v.duration || CAP);
    if (prog.current) prog.current.style.transform = `scaleX(${Math.min(1, v.currentTime / len)})`;
    if (v.currentTime >= CAP && n > 1) go(1);
  };
  const skipT = useRef(0);
  const onError = (k: number) => {
    const v = vids[k].current;
    if (!v || k !== slot.current || !v.getAttribute("src")) return;
    // a video that won't open: skip it, but only while auto-playing
    clearTimeout(skipT.current);
    skipT.current = window.setTimeout(() => {
      if (k === slot.current && playingRef.current) go(1);
    }, 1500);
  };
  const onMeta = (k: number) => {
    const v = vids[k].current;
    const w = works[iRef.current];
    if (v && w && k === slot.current && isFinite(v.duration)) setSecs((s) => ({ ...s, [`${w.project}/${w.file}`]: Math.round(v.duration) }));
  };

  // the strip: repeat until wider than the screen, then double it so drifting by half loops seamlessly
  const drift = !still && n > 1;
  const strip = useMemo(() => {
    if (!drift) return works.map((w, k) => ({ w, k, copy: false }));
    const reps = Math.max(1, Math.ceil((innerWidth + 200) / (n * PIECE)));
    const one = Array.from({ length: reps }, () => works).flat();
    return [...one, ...one].map((w, j) => ({ w, k: j % n, copy: j >= n }));
  }, [works, n, drift]);

  if (loaded === null) return <section className="stage is-loading" aria-hidden="true" />;
  if (!n) return null;

  const w = works[Math.max(0, i)];
  const sec = w.duration ? Math.round(w.duration) : secs[`${w.project}/${w.file}`];
  const meta = [
    w.title !== w.project_name && w.project_name,
    w.group,
    catLabel(t, w.category),
    sec && t("reelSec", { n: sec }),
    (w.created ?? "").slice(0, 10),
  ]
    .filter(Boolean)
    .join(" · ");
  const pad = (x: number) => String(x).padStart(2, "0");
  const href = `/?p=${encodeURIComponent(w.project)}`;

  return (
    <section
      ref={root}
      className={"stage" + (drift ? "" : " is-still") + (playing ? "" : " is-paused")}
      aria-label={t("reelLabel")}
      onKeyDown={(e) => {
        if ((e.target as HTMLElement).closest("input, textarea") || n < 2) return;
        if (e.key === "ArrowRight") (e.preventDefault(), userGo(1));
        if (e.key === "ArrowLeft") (e.preventDefault(), userGo(-1));
      }}
    >
      <div className="stage-bg" aria-hidden="true">
        <div className="stage-back" ref={backs[0]} />
        <div className="stage-back" ref={backs[1]} />
        <div className="stage-screen">
          {[0, 1].map((k) => (
            <video
              key={k}
              ref={vids[k]}
              className="stage-v"
              muted
              playsInline
              preload="none"
              onTimeUpdate={() => onTime(k)}
              onEnded={() => k === slot.current && go(1)}
              onError={() => onError(k)}
              onLoadedMetadata={() => onMeta(k)}
            />
          ))}
        </div>
        <div className="stage-shade" />
      </div>

      <div className="stage-show">
        <p className="sr-only" aria-live="polite">
          {announce ? w.title : ""}
        </p>
        <div className="stage-foot">
          <div className="stage-cap" key={capKey}>
            <p className="stage-n num" aria-hidden="true">
              {pad(i + 1)} / {pad(n)}
            </p>
            <p className="stage-title display">
              <a href={href}>{w.title}</a>
            </p>
            <p className="stage-meta num">{meta}</p>
          </div>
          <span className="stage-prog" aria-hidden="true">
            <i ref={prog} />
          </span>
          <div className="stage-acts">
            <a className="btn btn-solid btn-small" href={href}>
              {t("reelOpen")}
            </a>
            <button type="button" className="btn btn-line btn-small" onClick={() => setPlaying((p) => !p)}>
              {playing ? t("reelPause") : t("reelPlay")}
            </button>
            <button
              type="button"
              className="btn btn-line btn-small"
              onClick={() => {
                setMuted((m) => !m);
                if (muted && !playing) setPlaying(true);
              }}
            >
              {muted ? t("reelSoundOn") : t("reelSoundOff")}
            </button>
            {n > 1 && (
              <>
                <button type="button" className="btn btn-line btn-small stage-arrow" aria-label={t("reelPrev")} title={t("reelPrev")} onClick={() => userGo(-1)}>
                  <Chevron left />
                </button>
                <button type="button" className="btn btn-line btn-small stage-arrow" aria-label={t("reelNext")} title={t("reelNext")} onClick={() => userGo(1)}>
                  <Chevron />
                </button>
              </>
            )}
            <button type="button" className="stage-down" onClick={onNew}>
              {t("reelNew")}
            </button>
          </div>
        </div>
        <div className="stage-reel">
          <div className="stage-strip" style={{ "--dur": `${Math.max(40, (strip.length / 2) * 6)}s` } as CSSProperties}>
            {strip.map(({ w: x, k, copy }, j) => (
              <button
                key={j}
                type="button"
                className={"stage-pc" + (k === i ? " is-cur" : "")}
                tabIndex={copy ? -1 : undefined}
                aria-hidden={copy || undefined}
                aria-label={t("reelPlayThis", { title: x.title })}
                onClick={() => {
                  if (k === i) return;
                  setAnnounce(true);
                  show(k, k > i ? 1 : -1);
                }}
              >
                <img src={coverUrl(x)} alt="" loading="lazy" decoding="async" />
              </button>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
