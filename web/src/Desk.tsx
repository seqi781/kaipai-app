// Cutting desk (剪辑台): the monitor with the version track, and the timeline, for the versions of the cut in
// .lev/timelines/ (lev/cut.py; the agent makes them with the cut plugin, every version gets a quick preview).
// Watching the AI cut:
// - while a cut_propose / cut_edit call runs, the monitor says "Cutting v4…" and the page asks for the version list
//   every second; as soon as v4 is saved its new segments fly into the timeline from the media bin, removed ones
//   fade out, changed ones flash and the rest slide into place; so do the other rows: new overlays, sounds and the
//   music fly in from the bin (the music then spreads along its row), new subtitle lines and text drop in from the
//   picture, changed ones flash; when its preview is ready it starts playing
// - after every turn (and when the tab gets focus) the list is fetched again, so cuts made in the CLI show up
// - clicking an older version shows that one (to look at; changes go through the chat)
// - reduced motion: no flying, just the switch
// Several agents (2026-12-08, Crew.tsx): above the screen a strip with every agent (its ring, what it is doing this
// second); the version track gets a row per agent in its colour (versions made by background agents never take
// over the monitor by themselves); "wall" plays every agent's latest preview side by side in sync; the parts
// helpers made sit on a shelf under the track; segments and bars using a part wear its maker's colour; a finished
// video shows its publishing copy.
import { Fragment, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type CSSProperties, type SyntheticEvent } from "react";
import { fileKind, fileUrl, fmtWhen, thumbUrl, type T } from "./common";
import type { Key } from "./i18n";
import Markdown from "./Markdown";
import { Badge, MultiCam, NowLine, PublishCopy, nowOf, partOwner, statusKey, type Agent, type Cam, type Crew } from "./Crew";
import { WorksShelf, useWorks } from "./Works";

export type Seg = {
  id: string;
  src: string;
  in: number;
  dur: number;
  speed: number;
  fit: string;
  move: string;
  text: string;
  text_style: string;
  trans: string;
  trans_dur: number;
  why: string;
  look?: string; // overrides the cut's look for this segment
  focus?: { t: number; x: number; y: number }[]; // what "cover" keeps when it crops (moves when several)
};
/** lev.cut@2 extras (all optional): things on top of the picture, more sounds, subtitles. */
export type Overlay = {
  id: string;
  kind: string; // image | video | text
  start: number;
  dur: number;
  src?: string;
  text?: string;
  volume?: number;
  why?: string;
};
export type Sound = { id: string; src: string; start: number; in?: number; dur: number; volume?: number; why?: string };
export type Caption = { start: number; end: number; text: string };
export type Cut = {
  format: string;
  id: string;
  parent?: string | null;
  by?: string;
  created?: string;
  title: string;
  note?: string;
  aspect: string;
  segs: Seg[];
  music?: { src: string; start: number; volume: number; duck?: boolean } | null;
  keep_audio?: number;
  look?: string;
  overlays?: Overlay[];
  sounds?: Sound[];
  captions?: Caption[]; // the server works out "auto" captions from the transcripts (then captions_auto)
  caption_style?: string;
  captions_auto?: boolean;
};
export type Version = {
  id: string;
  parent?: string | null;
  by?: string;
  created?: string;
  title: string;
  note: string;
  aspect?: string;
  segs: number;
  duration: number;
  preview: boolean;
  rendering?: boolean; // its preview is being made (e.g. a version just proposed in the CLI)
  readonly?: boolean;
  task?: string | null; // made by this background agent (lev/tasks.py); none: by the agent you talk to, or you
};
/** A media/ file as the bin knows it (kind and mtime pick the right thumbnail). */
export type MediaInfo = { name: string; mtime?: number; kind?: string | null };
export type Source = { folder: "media" | "output"; name: string };
type Removed = { seg: Seg; left: number; width: number };
type Anim = { key: number; added: string[]; changed: string[]; removed: Removed[]; bars: { added: string[]; changed: string[] } };

const MIN_PPS = 14; // px per second at least (narrower hides the labels); longer cuts scroll sideways
const SAME: (keyof Seg)[] = ["src", "in", "dur", "speed", "fit", "move", "text", "text_style", "trans", "trans_dur", "look", "focus"];
const enc = encodeURIComponent;
const vnum = (id: string) => Number(id.replace(/^v/, "")) || 0;
const previewPath = (v: string) => `.lev/cache/previews/${v}.mp4`;
const lengthOf = (c: Cut | null) => (c ? c.segs.reduce((a, s) => a + (Number(s.dur) || 0), 0) : 0);
const fmtS = (x: number) => (Math.round(x * 10) / 10).toFixed(1);
const fmtTick = (x: number) =>
  x < 60 ? `${Math.round(x * 10) / 10}s` : `${Math.floor(x / 60)}:${String(Math.round(x % 60)).padStart(2, "0")}`;
const reducedMotion = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const baseName = (p: string) => p.split("/").pop() ?? p;
const segsLabel = (t: T, n: number) => (n === 1 ? t("deskSeg1") : t("deskSegs", { n }));
const LOOKS: Record<string, Key> = {
  none: "lookNone", warm: "lookWarm", cool: "lookCool", vivid: "lookVivid", film: "lookFilm", bw: "lookBw", vintage: "lookVintage",
};
const CAPTION_STYLES: Record<string, Key> = { plain: "capPlain", box: "capBox", karaoke: "capKaraoke", typewriter: "capTypewriter" };
const LANE = 20; // px per line of the overlay / subtitle / sound rows

/** A line for each bar so overlapping ones don't cover each other (at most `max`; beyond that they share). */
function lanes(bars: { start: number; end: number }[], max: number): number[] {
  const ends: number[] = [];
  const out: number[] = [];
  for (const i of bars.map((_, i) => i).sort((a, b) => bars[a].start - bars[b].start)) {
    let l = ends.findIndex((e) => e <= bars[i].start + 0.01);
    if (l < 0) l = ends.length < max ? ends.length : ends.indexOf(Math.min(...ends));
    ends[l] = Math.max(ends[l] ?? 0, bars[i].end);
    out[i] = l;
  }
  return out;
}
type Bar = { key: string; start: number; end: number; label: string; cls: string; title: string; sub: string; button?: boolean; src?: string };

/** What changed on the rows besides the picture (keys as the bars have them): overlays and sounds by id, subtitle
 * lines by their words (same words elsewhere: changed), the music (a new song: added; volume, start …: changed). */
function barChanges(prev: Cut | null, next: Cut) {
  const added: string[] = [];
  const changed: string[] = [];
  for (const [key, pre] of [["overlays", "ov:"], ["sounds", "snd:"]] as const) {
    const old = new Map<string, string>((prev?.[key] ?? []).map((x) => [x.id, JSON.stringify(x)]));
    for (const x of next[key] ?? []) {
      const was = old.get(x.id);
      if (was === undefined) added.push(pre + x.id);
      else if (was !== JSON.stringify(x)) changed.push(pre + x.id);
    }
  }
  const caps = (c: Cut | null) => (Array.isArray(c?.captions) ? c.captions : []);
  const same = new Set(caps(prev).map((c) => `${c.text}|${c.start}|${c.end}`));
  const words = new Set(caps(prev).map((c) => c.text));
  caps(next).forEach((c, i) => {
    if (!same.has(`${c.text}|${c.start}|${c.end}`)) (words.has(c.text) ? changed : added).push(`cap-${i}`);
  });
  const [m0, m1] = [prev?.music ?? null, next.music ?? null];
  if (m1 && m0?.src !== m1.src) added.push("music");
  else if (JSON.stringify(m0) !== JSON.stringify(m1) || (prev?.keep_audio ?? 1) !== (next.keep_audio ?? 1)) changed.push("music");
  return { added, changed };
}

/** How long a version's flights take (ms), as Timeline plays them: segments one after another, then the bars of
 *  the other rows (at most 30 fly), each landing with a flash (the music spreads along its row). */
function flyTime(segs: number, bars: number) {
  const s = segs ? (segs - 1) * 140 + 720 + 500 : 0;
  const b = bars ? segs * 140 + (segs ? 200 : 0) + Math.min(bars, 30) * 70 + 760 + 800 : 0;
  return Math.min(9000, Math.max(s, b));
}

/** State of the desk for one project: versions, the version shown, the change animation, the playhead. */
export function useDesk(project: string, cutting: boolean, tick: number) {
  const [versions, setVersions] = useState<Version[] | null>(null); // null: not loaded yet
  const [cut, setCut] = useState<Cut | null>(null); // the version shown in the monitor and the timeline
  const [source, setSource] = useState<Source | null>(null); // a media / output file playing in the monitor instead
  const [anim, setAnim] = useState<Anim | null>(null); // what changed from the version shown before
  const [base, setBase] = useState<number | null>(null); // newest version number when the running cut_propose began
  const [curId, setCurId] = useState(""); // segment under the playhead
  // a version that just showed up without its preview: watched for a while even before its render starts
  const [grace, setGrace] = useState<string | null>(null);
  const projectRef = useRef(project);
  const known = useRef<Set<string> | null>(null); // version ids seen so far (null until the first load)
  const cache = useRef(new Map<string, Cut>());
  const cutRef = useRef<Cut | null>(null);
  const sourceRef = useRef<Source | null>(null);
  const versionsRef = useRef<Version[] | null>(null);
  const running = useRef(false);
  const again = useRef(false);
  const autoplay = useRef<string | null>(null); // version whose preview starts playing once it's ready
  const pendingSeek = useRef<number | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const headRef = useRef<HTMLDivElement | null>(null);
  const stripRef = useRef<HTMLDivElement | null>(null);
  const ppsRef = useRef(0);
  const loop = useRef(0);
  cutRef.current = cut;
  sourceRef.current = source;
  versionsRef.current = versions;

  const getCut = useCallback(async (id: string) => {
    const hit = cache.current.get(id);
    if (hit) return hit;
    const r = await fetch(`/api/cut?project=${enc(projectRef.current)}&v=${enc(id)}`);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const c: Cut = await r.json();
    c.segs = Array.isArray(c.segs) ? c.segs : [];
    cache.current.set(id, c);
    return c;
  }, []);

  /** Show a version; animate: fly in what changed from the one shown before. Returns how long that takes (ms). */
  const show = useCallback(
    async (id: string, animate: boolean) => {
      const next = await getCut(id);
      const prev = cutRef.current;
      let ms = 0;
      if (animate && !reducedMotion()) {
        const old = new Map((prev?.segs ?? []).map((s) => [s.id, s]));
        const ids = new Set(next.segs.map((s) => s.id));
        const removed: Removed[] = [];
        let t = 0;
        for (const s of prev?.segs ?? []) {
          if (!ids.has(s.id)) removed.push({ seg: s, left: t * ppsRef.current, width: s.dur * ppsRef.current });
          t += s.dur;
        }
        const added = next.segs.filter((s) => !old.has(s.id)).map((s) => s.id);
        const bars = barChanges(prev, next);
        setAnim({
          key: Date.now(),
          added,
          changed: next.segs
            .filter((s) => old.has(s.id) && SAME.some((k) => JSON.stringify(old.get(s.id)![k]) !== JSON.stringify(s[k])))
            .map((s) => s.id),
          removed,
          bars,
        });
        ms = flyTime(added.length, bars.added.length);
      } else setAnim(null);
      setCut(next);
      setSource(null);
      return ms;
    },
    [getCut],
  );

  const refresh = useCallback(async () => {
    if (!projectRef.current) return;
    if (running.current) {
      again.current = true;
      return;
    }
    running.current = true;
    const pid = projectRef.current;
    try {
      const r = await fetch(`/api/cuts?project=${enc(pid)}`);
      if (!r.ok || pid !== projectRef.current) return;
      const list: Version[] = (await r.json()).versions ?? [];
      if (pid !== projectRef.current) return;
      const first = known.current === null;
      // background agents' versions show up in their rows, they don't take over the monitor
      const own = list.filter((v) => !v.task);
      const fresh = first ? [] : own.filter((v) => !known.current!.has(v.id));
      const next = first ? (own[own.length - 1] ?? list[list.length - 1])?.id : fresh[fresh.length - 1]?.id; // version to show now
      // fetch it first, so the new chip, the monitor and the timeline change together
      const ok = next ? await getCut(next).then(() => true, () => false) : false;
      if (pid !== projectRef.current) return;
      known.current = new Set(list.map((v) => v.id));
      setVersions(list);
      if (next && ok) {
        if (!first) {
          autoplay.current = next;
          if (!list.find((v) => v.id === next)?.preview) setGrace(next);
        }
        await show(next, !first);
      }
    } catch {
      /* server unreachable: the connection indicator already says so */
    } finally {
      running.current = false;
      if (again.current) {
        again.current = false;
        void refresh();
      }
    }
  }, [show]);

  // another project: start over
  useEffect(() => {
    projectRef.current = project;
    known.current = null;
    cache.current.clear();
    setVersions(null);
    setCut(null);
    setSource(null);
    setAnim(null);
    void refresh();
  }, [project, refresh]);

  // a cut_propose call is running: remember where the versions were
  useEffect(() => {
    setBase(cutting ? Math.max(0, ...(versionsRef.current ?? []).map((v) => vnum(v.id))) : null);
  }, [cutting]);
  // ...and look for the new version every second; also while a preview is being made, so it plays when ready
  useEffect(() => {
    if (!grace) return;
    const id = window.setTimeout(() => setGrace(null), 15000);
    return () => clearTimeout(id);
  }, [grace]);
  const isGrace = (v?: Version) => !!v && v.id === grace && !v.preview;
  const rendering = !!versions?.some((v) => v.rendering || isGrace(v));
  useEffect(() => {
    if (!cutting && !rendering) return;
    const id = window.setInterval(() => void refresh(), 1000);
    return () => clearInterval(id);
  }, [cutting, rendering, refresh]);

  useEffect(() => {
    if (tick) void refresh();
  }, [tick, refresh]);

  useEffect(() => {
    const onFocus = () => document.visibilityState !== "hidden" && void refresh();
    window.addEventListener("focus", onFocus);
    document.addEventListener("visibilitychange", onFocus);
    return () => {
      window.removeEventListener("focus", onFocus);
      document.removeEventListener("visibilitychange", onFocus);
    };
  }, [refresh]);

  const pending = useMemo(() => {
    if (base === null) {
      const v = versions?.find((x) => x.id === cut?.id);
      return v && !v.preview && (v.rendering || isGrace(v)) ? { id: v.id, saved: true } : null;
    }
    const mine = (versions ?? []).filter((v) => vnum(v.id) > base && !v.task);
    const v = mine[mine.length - 1];
    if (!v) return { id: `v${Math.max(base, ...(versions ?? []).map((x) => vnum(x.id))) + 1}`, saved: false };
    return v.preview ? null : { id: v.id, saved: true };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [base, versions, cut, grace]);

  // playhead: follows the preview while it plays
  const paint = useCallback(() => {
    const v = videoRef.current;
    const head = headRef.current;
    const c = cutRef.current;
    if (!head) return;
    if (!v || !c || !v.isConnected) {
      head.style.opacity = "0";
      return;
    }
    head.style.opacity = "1";
    head.style.transform = `translateX(${v.currentTime * ppsRef.current}px)`;
    let t = 0;
    let id = "";
    for (const s of c.segs) {
      if (v.currentTime < t + s.dur) {
        id = s.id;
        break;
      }
      t += s.dur;
    }
    setCurId(id);
  }, []);
  const startLoop = useCallback(() => {
    cancelAnimationFrame(loop.current);
    const step = () => {
      paint();
      loop.current = requestAnimationFrame(step);
    };
    loop.current = requestAnimationFrame(step);
  }, [paint]);
  const stopLoop = useCallback(() => {
    cancelAnimationFrame(loop.current);
    paint();
  }, [paint]);
  useEffect(() => () => cancelAnimationFrame(loop.current), []);
  useEffect(() => {
    if (source) setCurId("");
    paint();
  }, [cut, source, paint]);

  /** Play the shown version from t seconds (clicking a segment or the ruler). */
  const seek = useCallback((t: number) => {
    const v = videoRef.current;
    if (v && v.isConnected) {
      v.currentTime = t;
      void v.play().catch(() => {});
    } else if (sourceRef.current) {
      pendingSeek.current = t; // the player mounts again when the footage preview closes
      setSource(null);
    }
  }, []);

  const pick = useCallback(
    (id: string) => {
      autoplay.current = null;
      void show(id, false);
    },
    [show],
  );

  /** Replay (App.tsx): show a version as it was made, flying in from the one shown before (null: an empty desk to
   *  start from). Returns how long its flights take (ms); playFromStart once they've landed. */
  const replayTo = useCallback(
    async (id: string | null) => {
      autoplay.current = null;
      if (!id) {
        setCut(null);
        setSource(null);
        setAnim(null);
        return 0;
      }
      return show(id, true).catch(() => 0);
    },
    [show],
  );
  /** Play the shown version's preview from the start (with sound if the browser lets us, else muted). */
  const playFromStart = useCallback(() => {
    const v = videoRef.current;
    if (!v || !v.isConnected) return;
    v.currentTime = 0;
    v.play().catch(() => {
      v.muted = true;
      void v.play().catch(() => {});
    });
  }, []);
  /** Back to the newest version (of the agent you talk to, else the project's), e.g. when a replay ends. */
  const showLatest = useCallback(() => {
    const list = versionsRef.current ?? [];
    const own = list.filter((v) => !v.task);
    const id = (own[own.length - 1] ?? list[list.length - 1])?.id;
    autoplay.current = null;
    if (id) void show(id, false).catch(() => {});
  }, [show]);

  const clearRemoved = useCallback((key: number) => {
    setAnim((a) => (a && a.key === key ? { ...a, removed: [] } : a));
  }, []);

  return {
    refresh,
    versions,
    cut,
    source,
    anim,
    pending,
    curId,
    videoRef,
    headRef,
    stripRef,
    ppsRef,
    autoplay,
    pendingSeek,
    pick,
    replayTo,
    playFromStart,
    showLatest,
    preview: setSource,
    seek,
    paint,
    startLoop,
    stopLoop,
    clearRemoved,
  };
}

export type Desk = ReturnType<typeof useDesk>;

// ---- monitor: the preview of the version shown, the version track, what this version is ----

/** The rows of the version track: the versions of the agent you talk to (and yours), then one row per background
 *  agent that made versions here. */
function versionRows(versions: Version[], crew?: Crew) {
  const rows: { key: string; agent?: Agent; versions: Version[] }[] = [{ key: "", versions: [] }];
  for (const v of versions) {
    const k = v.task ?? "";
    let r = rows.find((x) => x.key === k);
    if (!r) rows.push((r = { key: k, agent: crew?.byTask.get(k), versions: [] }));
    r.versions.push(v);
  }
  return rows.filter((r) => r.versions.length || !r.key);
}

export function Monitor({
  desk,
  t,
  project,
  busy,
  exporting,
  onExport,
  crew,
  working,
  lang = "zh",
  outputKey = "",
}: {
  desk: Desk;
  t: T;
  project: string;
  busy: boolean;
  exporting: boolean;
  onExport: (version: string) => void;
  crew?: Crew;
  working?: boolean;
  lang?: string;
  outputKey?: string; // changes when output/ does: the finished videos are asked for again
}) {
  const { versions, cut, source, pending } = desk;
  // the monitor shows the cut versions (drafts) or this project's finished videos (Works.tsx)
  const finished = useWorks(project, outputKey);
  const [onWorks, setOnWorks] = useState(false);
  const showWorks = onWorks && finished.works.length > 0;
  const sel = cut ? versions?.find((v) => v.id === cut.id) : undefined;
  const rows = versionRows(versions ?? [], crew);
  const multi = rows.length > 1;
  // "latest" is the latest of the row the shown version is in
  const row = rows.find((r) => r.versions.some((v) => v.id === cut?.id)) ?? rows[0];
  const latest = row.versions.length ? row.versions[row.versions.length - 1].id : null;
  const by = (b?: string, task?: string | null) => {
    const a = task ? crew?.byTask.get(task) : undefined;
    if (a) return t("crewMadeBy", { who: `${a.letter} · ${a.task.title}` });
    return b === "user" ? t("deskByUser") : t("deskByAgent");
  };
  const [wall, setWall] = useState(false);
  const agents = crew?.agents ?? [];
  // the wall: the latest preview of every row (and the finished videos of agents working elsewhere)
  const cams: Cam[] = [];
  for (const r of rows) {
    const v = [...r.versions].reverse().find((x) => x.preview);
    if (!v) continue;
    cams.push({
      key: v.id,
      label: (
        <>
          <b className="num">{r.agent ? r.agent.letter : t("crewMeLetter")}</b> {v.id} · {r.agent ? r.agent.task.title : t("crewMe")}
        </>
      ),
      color: r.agent ? r.agent.color : r.key ? "var(--night-faint)" : "var(--a0)",
      src: fileUrl(project, previewPath(v.id)),
      poster: thumbUrl(project, previewPath(v.id), v.created ?? "1"),
      onOpen: () => {
        setWall(false);
        desk.pick(v.id);
      },
    });
  }
  const showWall = wall && cams.length >= 2 && !source && !onWorks;
  const parts = agents.flatMap((a) => a.task.files.map((f) => ({ ...f, agent: a })));

  const onCanPlay = (e: SyntheticEvent<HTMLVideoElement>) => {
    const v = e.currentTarget;
    if (desk.pendingSeek.current != null) {
      v.currentTime = desk.pendingSeek.current;
      desk.pendingSeek.current = null;
      void v.play().catch(() => {});
    }
    if (sel && desk.autoplay.current === sel.id) {
      desk.autoplay.current = null;
      // with sound if the browser lets us (the user has interacted), else muted
      v.play().catch(() => {
        v.muted = true;
        void v.play().catch(() => {});
      });
    }
    desk.paint();
  };

  return (
    <section className="mon" aria-label={t("deskMonitor")}>
      {agents.length > 0 && (
        <div className="crew-strip" role="group" aria-label={t("crewAgentsLabel")}>
          <span className="crew-chip is-me" style={{ "--agent": "var(--a0)" } as CSSProperties}>
            <Badge letter={t("crewMeLetter")} color="var(--a0)" status={working ? "running" : "idle"} size={26} />
            <span className="crew-chip-name">{t("crewMe")}</span>
          </span>
          {agents.map((a) => {
            const n = nowOf(a, t);
            const own = (versions ?? []).filter((v) => v.task === a.task.id);
            const out = a.task.outputs.find((o) => fileKind(o) === "video");
            return (
              <button
                type="button"
                key={a.task.id}
                className={`crew-chip is-${a.task.status}`}
                style={{ "--agent": a.color } as CSSProperties}
                title={`${a.letter} · ${a.task.title} · ${t(statusKey(a.task.status))}`}
                onClick={() => {
                  setWall(false);
                  if (own.length) desk.pick(own[own.length - 1].id);
                  else if (out && a.task.project.id === project) desk.preview({ folder: "output", name: out.replace(/^output\//, "") });
                  else if (a.task.files.length) desk.preview({ folder: "media", name: a.task.files[a.task.files.length - 1].path.replace(/^media\//, "") });
                }}
              >
                <Badge letter={a.letter} color={a.color} status={a.task.status} size={26} />
                <span className="crew-chip-text">
                  <span className="crew-chip-name">{a.task.title}</span>
                  {n ? <NowLine now={n} /> : <span className="crew-chip-st">{t(statusKey(a.task.status))}</span>}
                </span>
              </button>
            );
          })}
          {cams.length >= 2 && (
            <button type="button" className={`btn btn-small ${wall ? "btn-solid" : "btn-line"} crew-wallbtn`} aria-pressed={wall} onClick={() => setWall(!wall)}>
              ▦ {t("crewWall")}
            </button>
          )}
        </div>
      )}
      {finished.works.length > 0 && (
        <div className="mon-modes" role="group" aria-label={t("wk_label")}>
          <button type="button" aria-pressed={!showWorks} onClick={() => setOnWorks(false)}>
            {t("wk_tabCuts")}
          </button>
          <button
            type="button"
            aria-pressed={showWorks}
            onClick={() => {
              setOnWorks(true);
              setWall(false);
            }}
          >
            {t("wk_tabWorks", { n: finished.works.length })}
          </button>
        </div>
      )}
      <div
        className={
          "mon-screen" +
          (pending && !source && !showWall && !showWorks ? " is-cutting" : "") +
          (showWall ? " is-wall" : "") +
          (showWorks ? " is-works" : "")
        }
      >
        {showWorks ? (
          <WorksShelf
            project={project}
            works={finished.works}
            t={t}
            lang={lang}
            onChanged={finished.reload}
            onOpen={(w) => {
              setOnWorks(false);
              desk.preview({ folder: "output", name: w.file.replace(/^output\//, "") });
            }}
          />
        ) : showWall ? (
          <MultiCam cams={cams} t={t} />
        ) : source ? (
          <SourceView
            t={t}
            project={project}
            src={source}
            back={cut?.id}
            onClose={() => desk.preview(null)}
          />
        ) : sel?.preview ? (
          <video
            key={sel.id}
            ref={desk.videoRef}
            data-guide="preview"
            className="mon-media"
            src={fileUrl(project, previewPath(sel.id))}
            controls
            playsInline
            preload="auto"
            onCanPlay={onCanPlay}
            onPlay={desk.startLoop}
            onPause={desk.stopLoop}
            onEnded={desk.stopLoop}
            onSeeked={desk.paint}
            onLoadedMetadata={desk.paint}
          />
        ) : cut ? (
          !pending && <p className="mon-wait">{t("deskNoPreview")}</p>
        ) : versions && !pending ? (
          <div className="mon-empty">
            <h1 className="display">{t("workTitle")}</h1>
            <p>{t("deskEmptyHint")}</p>
          </div>
        ) : null}
        {pending && !source && !showWall && (
          <div className={"mon-cutting" + (sel?.preview ? "" : " is-center")} role="status">
            <span className="rec" aria-hidden="true" />{" "}
            {pending.saved ? t("deskRendering", { v: pending.id }) : t("deskCutting", { v: pending.id })}
          </div>
        )}
      </div>

      {!!versions?.length && (
        <div className={"vtracks" + (multi ? " is-multi" : "")}>
          {rows.map((r, ri) => {
            const a = r.agent;
            const color = a ? a.color : r.key ? "var(--night-faint)" : "var(--a0)";
            const ids = new Set(r.versions.map((v) => v.id));
            return (
              <div
                key={r.key || "me"}
                className="vtrack"
                role="group"
                aria-label={multi ? `${t("deskVersions")} · ${a ? a.task.title : t("crewMe")}` : t("deskVersions")}
                style={{ "--agent": color } as CSSProperties}
              >
                {multi && (
                  <span className="vrow-name" title={a ? a.task.title : t("crewMe")}>
                    {a ? (
                      <Badge letter={a.letter} color={a.color} status={a.task.status} size={22} />
                    ) : (
                      <Badge letter={r.key ? "?" : t("crewMeLetter")} color={color} status={r.key ? "done" : working ? "running" : "idle"} size={22} />
                    )}
                    <span className="vrow-label">{a ? a.task.title : r.key ? r.key : t("crewMe")}</span>
                  </span>
                )}
                {r.versions.map((v, i) => (
                  <Fragment key={v.id}>
                    {i > 0 && (
                      <span className="vsep" aria-hidden="true">
                        ›
                      </span>
                    )}
                    {/* made from a version in another row */}
                    {multi && v.parent && !ids.has(v.parent) && (
                      <span className="vfrom num" title={t("cvFrom", { v: v.parent })}>
                        ↳{v.parent}
                      </span>
                    )}
                    <button
                      type="button"
                      className={
                        "vchip num" +
                        (v.id === cut?.id ? " is-on" : "") +
                        (v.preview ? "" : " no-preview") +
                        (v.task ? " is-agent" : "") +
                        ((desk.anim && ri === 0 && i === r.versions.length - 1) || (v.task && Date.now() - Date.parse(v.created ?? "") < 6000) ? " is-new" : "")
                      }
                      aria-pressed={v.id === cut?.id}
                      title={[v.note, by(v.by, v.task), fmtWhen(v.created)].filter(Boolean).join(" · ")}
                      onClick={() => {
                        setWall(false);
                        desk.pick(v.id);
                      }}
                    >
                      {v.id}
                    </button>
                  </Fragment>
                ))}
                {ri === 0 && pending && !pending.saved && (
                  <>
                    {r.versions.length > 0 && (
                      <span className="vsep" aria-hidden="true">
                        ›
                      </span>
                    )}
                    <span className="vchip num is-pending">
                      <span className="rec" aria-hidden="true" />
                      {pending.id}
                    </span>
                  </>
                )}
                {a?.task.status === "running" && a.task.deliver !== "part" && (
                  <span className="vchip num is-pending is-agent" aria-label={t("crewRunning")}>
                    <span className="rec" aria-hidden="true" />…
                  </span>
                )}
              </div>
            );
          })}
        </div>
      )}

      {parts.length > 0 && (
        <div className="parts-shelf" role="group" aria-label={t("crewParts")}>
          <span className="parts-title">{t("crewParts")}</span>
          {parts.map((f) => {
            const kind = fileKind(f.path);
            return (
              <button
                type="button"
                key={f.path}
                className="part-chip"
                style={{ "--agent": f.agent.color } as CSSProperties}
                title={`${f.agent.letter} · ${f.agent.task.title} · ${baseName(f.path)}`}
                onClick={() => {
                  setWall(false);
                  desk.preview({ folder: "media", name: f.path.replace(/^media\//, "") });
                }}
              >
                {kind === "image" || kind === "video" ? (
                  <img src={thumbUrl(f.agent.task.project.id, f.path, f.mtime)} alt="" loading="lazy" onError={(e) => e.currentTarget.remove()} />
                ) : (
                  <span className="part-glyph" aria-hidden="true">
                    {kind === "audio" ? "♪" : "¶"}
                  </span>
                )}
                <span className="part-name">{baseName(f.path)}</span>
              </button>
            );
          })}
        </div>
      )}

      {!showWorks && source?.folder === "output" && fileKind(source.name) === "video" && (
        <PublishCopy project={project} video={`output/${source.name}`} t={t} />
      )}
      {cut && (
        <div className="mon-info">
          <div className="mon-meta">
            <p>
              <b className="num">{cut.id}</b> {t("deskTitle", { title: cut.title })} ·{" "}
              {segsLabel(t, cut.segs.length)} · {t("deskSecs", { n: fmtS(lengthOf(cut)) })} · {by(cut.by, sel?.task)}
              {cut.created ? ` · ${fmtWhen(cut.created)}` : ""}
            </p>
            {cut.note && <p className="mon-note">{cut.note}</p>}
            {latest && cut.id !== latest && <p className="mon-old">{t("deskViewingOld", { v: cut.id })}</p>}
          </div>
          <div className="mon-acts">
            {sel?.preview && (
              <a className="btn btn-line btn-small" href={fileUrl(project, previewPath(cut.id), true)}>
                {t("deskDownload")}
              </a>
            )}
            <button
              type="button"
              className="btn btn-solid btn-small"
              data-guide="export"
              onClick={() => onExport(cut.id)}
              disabled={busy || exporting || !!sel?.readonly}
            >
              {exporting ? t("deskExporting") : t("deskExport")}
            </button>
          </div>
        </div>
      )}
    </section>
  );
}

/** A text file in the monitor (a helper's list of moments, a publishing copy). */
function TextView({ url, md }: { url: string; md: boolean }) {
  const [text, setText] = useState("");
  useEffect(() => {
    let off = false;
    fetch(url)
      .then((r) => (r.ok ? r.text() : ""))
      .then((x) => !off && setText(x))
      .catch(() => {});
    return () => {
      off = true;
    };
  }, [url]);
  return <div className="mon-text">{md ? <Markdown text={text.slice(0, 20000)} /> : <pre>{text.slice(0, 20000)}</pre>}</div>;
}

function SourceView({
  t,
  project,
  src,
  back,
  onClose,
}: {
  t: T;
  project: string;
  src: Source;
  back?: string;
  onClose: () => void;
}) {
  const path = `${src.folder}/${src.name}`;
  const kind = fileKind(src.name);
  const url = fileUrl(project, path);
  return (
    <>
      {kind === "video" ? (
        <video key={path} className="mon-media" src={url} controls autoPlay playsInline />
      ) : kind === "image" ? (
        <img className="mon-media" src={url} alt="" />
      ) : kind === "audio" ? (
        <audio key={path} src={url} controls autoPlay />
      ) : /\.(md|txt|srt|json|csv)$/i.test(path) ? (
        <TextView url={url} md={/\.md$/i.test(path)} />
      ) : (
        <p className="mon-wait">
          {t("noPreview")}{" "}
          <a href={fileUrl(project, path, true)}>{t("download")}</a>
        </p>
      )}
      <div className="mon-src">
        <span className="fname">
          {src.folder === "media" ? t("deskSource") : t("output")} · {src.name}
        </span>
        <button type="button" className="btn btn-line btn-small" onClick={onClose}>
          {back ? t("deskBack", { v: back }) : t("close")}
        </button>
      </div>
    </>
  );
}

// ---- timeline: a filmstrip, segment width ∝ duration, the in-point frame as its picture ----

/** A copy of the bin thumbnail flies to where the new segment sits (above everything, so nothing clips it). */
function fly(from: DOMRect, to: DOMRect, img: string, delay: number): Promise<void> {
  const d = document.createElement("div");
  d.className = "fly";
  Object.assign(d.style, {
    left: `${to.left}px`,
    top: `${to.top}px`,
    width: `${to.width}px`,
    height: `${to.height}px`,
    backgroundImage: img ? `url("${img}")` : "",
  });
  document.body.appendChild(d);
  const a = d.animate(
    [
      {
        transform: `translate(${from.left - to.left}px, ${from.top - to.top}px) scale(${from.width / to.width}, ${from.height / to.height})`,
        opacity: 0.9,
      },
      { transform: "none", opacity: 1 },
    ],
    { duration: 720, delay, easing: "cubic-bezier(.2, .8, .2, 1)", fill: "both" },
  );
  return a.finished.then(
    () => d.remove(),
    () => d.remove(),
  );
}

/** A bar of the other rows flying to its place: its own size and colour all the way (words stay readable). */
function flyChip(from: DOMRect, to: DOMRect, label: string, bg: string, delay: number): Promise<void> {
  const d = document.createElement("div");
  d.className = "fly fly-chip";
  d.textContent = label;
  Object.assign(d.style, {
    left: `${to.left}px`,
    top: `${to.top}px`,
    width: `${Math.max(24, to.width)}px`,
    height: `${to.height}px`,
    backgroundImage: `linear-gradient(${bg}, ${bg})`,
  });
  document.body.appendChild(d);
  const dx = from.left + from.width / 2 - (to.left + Math.max(24, to.width) / 2);
  const dy = from.top + from.height / 2 - (to.top + to.height / 2);
  const a = d.animate(
    [
      { transform: `translate(${dx}px, ${dy}px) scale(1.35)`, opacity: 0 },
      { opacity: 1, offset: 0.18 },
      { transform: "none", opacity: 1 },
    ],
    { duration: 760, delay, easing: "cubic-bezier(.2, .8, .2, 1)", fill: "both" },
  );
  return a.finished.then(
    () => d.remove(),
    () => d.remove(),
  );
}

export function Timeline({ desk, t, project, media, crew }: { desk: Desk; t: T; project: string; media: MediaInfo[]; crew?: Crew }) {
  const { cut, anim } = desk;
  /** a part a background agent made: its colour and who (segments and bars using it wear the colour) */
  const maker = (src?: string) => {
    const a = partOwner(crew, src);
    return a ? { style: { "--agent": a.color } as CSSProperties, who: t("crewMadeBy", { who: `${a.letter} · ${a.task.title}` }) } : null;
  };
  const scroller = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(0);
  const [tip, setTip] = useState<{ title: string; sub: string; x: number; y: number } | null>(null);

  useLayoutEffect(() => {
    const el = scroller.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setWidth(el.clientWidth));
    ro.observe(el);
    setWidth(el.clientWidth);
    return () => ro.disconnect();
  }, []);

  const total = lengthOf(cut);
  const pps = total ? Math.max(MIN_PPS, (width - 4) / total) : 0;
  desk.ppsRef.current = pps;
  const bin = useMemo(() => new Map(media.map((m) => [`media/${m.name}`, m])), [media]);
  const segThumb = (s: Seg) => {
    const m = bin.get(s.src);
    const video = m?.kind ? m.kind === "video" : fileKind(s.src) === "video";
    return thumbUrl(project, s.src, m?.mtime ?? "", video ? s.in : undefined);
  };
  // the in-point frame, over the bin thumbnail while that frame is still being made
  const segBg = (s: Seg) => {
    const at = segThumb(s);
    const binThumb = thumbUrl(project, s.src, bin.get(s.src)?.mtime ?? "");
    return at === binThumb ? `url("${at}")` : `url("${at}"), url("${binThumb}")`;
  };
  let at = 0;
  const items = (cut?.segs ?? []).map((s) => {
    const it = { s, start: at, left: at * pps, w: Math.max(4, s.dur * pps - 2) };
    at += s.dur;
    return it;
  });

  // a new version arrived: new segments fly in one after another, changed ones flash
  useLayoutEffect(() => {
    const strip = desk.stripRef.current;
    if (!anim || !cut || !strip) return;
    const segEl = (id: string) => strip.querySelector<HTMLElement>(`[data-seg="${CSS.escape(id)}"]`);
    let k = 0;
    for (const id of anim.added) {
      const el = segEl(id);
      const s = cut.segs.find((x) => x.id === id);
      if (!el || !s) continue;
      const to = el.getBoundingClientRect();
      const thumb = document.querySelector<HTMLElement>(`[data-src="${CSS.escape(s.src)}"] .file-thumb`);
      const from = thumb?.getBoundingClientRect();
      const delay = k++ * 140;
      el.style.opacity = "0";
      const land = () => {
        el.style.opacity = "";
        el.animate([{ filter: "brightness(2.2)" }, { filter: "none" }], { duration: 500, easing: "ease-out" });
      };
      if (from && from.width && to.width) {
        void fly(from, to, thumb?.querySelector("img")?.currentSrc || segThumb(s), delay).then(land);
      } else {
        void el
          .animate([{ opacity: 0, transform: "translateY(24px) scale(.9)" }, { opacity: 1, transform: "none" }], {
            duration: 520,
            delay,
            easing: "cubic-bezier(.16, 1, .3, 1)",
            fill: "backwards",
          })
          .finished.then(land, land);
      }
    }
    for (const id of anim.changed) {
      segEl(id)?.animate(
        [
          { boxShadow: "inset 0 0 0 3px #cfd8ff, 0 0 22px rgb(207 216 255 / .75)", filter: "brightness(1.5)" },
          { boxShadow: "inset 0 0 0 1px rgb(255 255 255 / .14)", filter: "none" },
        ],
        { duration: 1000, delay: 250, easing: "ease-out" },
      );
    }
    // the other rows: new bars fly in after the segments (from the bin when it has their file, else from the
    // picture: subtitle lines from its bottom, text from its middle), the music then spreads along its row;
    // changed bars flash. Past MAX_FLY of them the rest just appear (a cut can have hundreds of subtitle lines).
    const MAX_FLY = 30;
    const rows = scroller.current;
    const screen = document.querySelector<HTMLElement>(".mon-screen")?.getBoundingClientRect();
    let wait = k * 140 + (k ? 200 : 0);
    let flown = 0;
    for (const key of anim.bars.added) {
      const el = rows?.querySelector<HTMLElement>(`[data-bar="${CSS.escape(key)}"]`);
      if (!el) continue;
      const box = el.getBoundingClientRect();
      const music = key === "music";
      const to = music ? new DOMRect(box.left, box.top, Math.min(box.width, 220), box.height) : box;
      const file = el.dataset.file;
      const thumb = file ? document.querySelector<HTMLElement>(`[data-src="${CSS.escape(file)}"] .file-thumb`) : null;
      const at = thumb?.getBoundingClientRect();
      const from =
        at && at.width
          ? at
          : screen && screen.width
            ? new DOMRect(screen.left + screen.width * 0.2, screen.top + screen.height * (key.startsWith("cap-") ? 0.82 : 0.45), screen.width * 0.6, 28)
            : null;
      const delay = wait;
      wait += flown < MAX_FLY ? 70 : 0;
      el.style.opacity = "0";
      const land = () => {
        el.style.opacity = "";
        if (music) el.animate([{ clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0 0 0)" }], { duration: 800, easing: "cubic-bezier(.4, 0, .2, 1)" });
        else el.animate([{ filter: "brightness(1.9)" }, { filter: "none" }], { duration: 450, easing: "ease-out" });
      };
      const img = thumb?.querySelector("img")?.currentSrc;
      if (flown++ < MAX_FLY && from && to.width) {
        const label = music ? (el.textContent ?? "").split(" · ")[0] : (el.textContent ?? "");
        void (img && !music && file && fileKind(file) !== "audio"
          ? fly(from, to, img, delay)
          : flyChip(from, to, label, getComputedStyle(el).backgroundColor, delay)
        ).then(land);
      } else {
        void el
          .animate([{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], {
            duration: 400,
            delay,
            easing: "ease-out",
            fill: "backwards",
          })
          .finished.then(land, land);
      }
    }
    for (const key of anim.bars.changed) {
      rows?.querySelector<HTMLElement>(`[data-bar="${CSS.escape(key)}"]`)?.animate(
        [
          { boxShadow: "inset 0 0 0 2px #cfd8ff, 0 0 16px rgb(207 216 255 / .7)", filter: "brightness(1.5)" },
          { boxShadow: "none", filter: "none" },
        ],
        { duration: 1000, delay: 250, easing: "ease-out" },
      );
    }
    // keep the first change in view
    const first = items.find((it) => anim.added.includes(it.s.id) || anim.changed.includes(it.s.id));
    const sc = scroller.current;
    if (first && sc && (first.left < sc.scrollLeft || first.left > sc.scrollLeft + sc.clientWidth - 40))
      sc.scrollTo({ left: Math.max(0, first.left - 40), behavior: "smooth" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [anim?.key]);

  useEffect(() => {
    if (!anim?.removed.length) return;
    const key = anim.key;
    const id = window.setTimeout(() => desk.clearRemoved(key), 700);
    return () => clearTimeout(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [anim?.key]);

  const step = [0.5, 1, 2, 5, 10, 15, 30, 60, 120].find((x) => x * pps >= 56) ?? 300;
  const ticks: number[] = [];
  for (let x = 0; x <= total + 1e-6 && pps; x += step) ticks.push(x);
  const showTip = (title: string, sub: string, el: HTMLElement) => {
    const r = el.getBoundingClientRect();
    setTip({ title, sub, x: Math.min(innerWidth - 160, Math.max(160, r.left + r.width / 2)), y: r.top });
  };
  const transName = (s: Seg, end: boolean) =>
    end
      ? s.trans === "white"
        ? t("endWhite")
        : t("endBlack")
      : s.trans === "fade"
        ? t("transFade")
        : s.trans === "black"
          ? t("transBlack")
          : t("transWhite");
  const pct = (x: number | undefined, d: number) => Math.round((x ?? d) * 100);
  const keep = cut ? t("deskKeep", { n: pct(cut.keep_audio, 1) }) : "";
  const span = (a: number, b: number) => t("deskSpan", { a: fmtS(a), b: fmtS(b) });
  const lookName = (l: string) => (LOOKS[l] ? t(LOOKS[l]) : baseName(l)); // a preset or media/<file>.cube
  const segSub = (s: Seg) =>
    [
      baseName(s.src) +
        (fileKind(s.src) === "video"
          ? ` · ${fmtS(s.in)}s → ${fmtS(s.in + s.dur * (s.speed || 1))}s` + (s.speed && s.speed !== 1 ? ` · ${s.speed}×` : "")
          : ""),
      s.look ? t("deskLook", { name: lookName(s.look) }) : "",
      !s.focus?.length
        ? ""
        : s.focus.length > 1
          ? t("deskFocusMove")
          : t("deskFocusAt", { x: Math.round(s.focus[0].x * 100), y: Math.round(s.focus[0].y * 100) }),
    ]
      .filter(Boolean)
      .join(" · ");
  const segTip = (s: Seg, el: HTMLElement) => showTip(s.why || t("deskNoWhy"), segSub(s), el);

  // lev.cut@2 rows: what's on top of the picture, subtitles, more sounds (only when the cut has them)
  const kindName = (k: string) => t(k === "image" ? "ovImage" : k === "video" ? "ovVideo" : "ovText");
  const ovBars: Bar[] = (cut?.overlays ?? []).map((o) => {
    const label = o.kind === "text" ? (o.text ?? "") : baseName(o.src ?? "");
    const end = o.start + o.dur;
    const vol = o.kind === "video" && o.volume ? t("deskVolume", { n: pct(o.volume, 0) }) : "";
    return { key: `ov:${o.id}`, start: o.start, end, label, cls: `ov-${o.kind}`, button: true, src: o.src, title: o.why || kindName(o.kind),
             sub: [o.why ? kindName(o.kind) : "", label, span(o.start, end), vol].filter(Boolean).join(" · ") };
  });
  const capInfo = [
    cut?.caption_style && CAPTION_STYLES[cut.caption_style] ? t(CAPTION_STYLES[cut.caption_style]) : "",
    cut?.captions_auto ? t("deskCaptionsAuto") : "",
  ].filter(Boolean).join(" · ");
  const capBars: Bar[] = (Array.isArray(cut?.captions) ? cut.captions : []).map((c, i) => ({
    key: `cap-${i}`, start: c.start, end: c.end, label: c.text, cls: "cap", title: c.text,
    sub: [span(c.start, c.end), capInfo].filter(Boolean).join(" · "),
  }));
  const soundBars: Bar[] = (cut?.sounds ?? []).map((x) => {
    const from = x.in ?? 0;
    return { key: `snd:${x.id}`, start: x.start, end: x.start + x.dur, label: `♪ ${x.why || baseName(x.src)}`, cls: "snd", button: true, src: x.src,
             title: x.why || baseName(x.src),
             sub: [baseName(x.src), t("deskFrom", { a: fmtS(from), b: fmtS(from + x.dur) }), span(x.start, x.start + x.dur),
                   t("deskVolume", { n: pct(x.volume, 1) })].join(" · ") };
  });
  const row = (name: string, cls: string, bars: Bar[], max: number, info = "") => {
    if (!bars.length) return null;
    const lane = lanes(bars, max);
    return (
      <div className={`tl-row ${cls}`} style={{ height: (Math.max(...lane) + 1) * LANE - 2 }}
           role="group" aria-label={[name, info].filter(Boolean).join(" · ")}>
        {bars.map((b, i) => {
          const m = maker(b.src);
          const props = {
            "data-bar": b.key,
            "data-file": b.src,
            className: `tl-bar ${b.cls}${m ? " from-agent" : ""}`,
            style: { left: b.start * pps, width: Math.max(3, (b.end - b.start) * pps - 1), top: lane[i] * LANE, ...m?.style },
            onClick: () => desk.seek(b.start + 0.001),
            onMouseEnter: (e: SyntheticEvent<HTMLElement>) => showTip(b.title, [b.sub, m?.who].filter(Boolean).join(" · "), e.currentTarget),
            onMouseLeave: () => setTip(null),
          };
          // overlays and sounds can be reached with the keyboard; hundreds of subtitle lines would be in the way
          return b.button ? (
            <button type="button" key={b.key} {...props} onFocus={props.onMouseEnter} onBlur={props.onMouseLeave}
                    aria-label={[b.title, b.sub].join(" · ")}>
              {b.label}
            </button>
          ) : (
            <span key={b.key} {...props}>{b.label}</span>
          );
        })}
      </div>
    );
  };

  return (
    <section className="tl" aria-label={t("deskTimeline")}>
      <div className="tl-top">
        <h2 className="display">{t("deskTimeline")}</h2>
        {cut && (
          <span className="dim small num">
            {cut.id} · {segsLabel(t, cut.segs.length)} · {t("deskSecs", { n: fmtS(total) })}
            {cut.look && cut.look !== "none" ? ` · ${t("deskLook", { name: lookName(cut.look) })}` : ""}
          </span>
        )}
      </div>
      <div className="tl-scroll" ref={scroller}>
        {cut ? (
          <div className="tl-inner" style={{ width: Math.max(total * pps, 1) }}>
            <div
              className="tl-ruler"
              aria-hidden="true"
              onClick={(e) => pps && desk.seek(Math.max(0, (e.clientX - e.currentTarget.getBoundingClientRect().left) / pps))}
            >
              {ticks.map((x) => (
                <span key={x} className="tl-tick num" style={{ left: x * pps }}>
                  {fmtTick(x)}
                </span>
              ))}
            </div>
            {row(t("deskOverlays"), "tl-ov", ovBars, 3)}
            <div className="tl-strip" ref={desk.stripRef}>
              {anim?.removed.map(({ seg, left, width: w }) => (
                <div
                  key={`gone-${anim.key}-${seg.id}`}
                  className="tl-seg is-gone"
                  aria-hidden="true"
                  style={{ left, width: Math.max(4, w - 2), backgroundImage: segBg(seg) }}
                >
                  <span className="tl-id num">{seg.id}</span>
                </div>
              ))}
              {items.map(({ s, start, left, w }) => (
                <button
                  type="button"
                  key={s.id}
                  data-seg={s.id}
                  className={"tl-seg" + (desk.curId === s.id ? " is-on" : "") + (maker(s.src) ? " from-agent" : "")}
                  style={{ left, width: w, backgroundImage: segBg(s), ...maker(s.src)?.style }}
                  onClick={() => desk.seek(start + 0.001)}
                  onMouseEnter={(e) => segTip(s, e.currentTarget)}
                  onMouseLeave={() => setTip(null)}
                  onFocus={(e) => segTip(s, e.currentTarget)}
                  onBlur={() => setTip(null)}
                  aria-label={[s.id, t("deskSecs", { n: fmtS(s.dur) }), s.text, s.why].filter(Boolean).join(" · ")}
                >
                  <span className="tl-id num">{s.id}</span>
                  <span className="tl-dur num">{fmtS(s.dur)}s</span>
                  {s.text && <span className="tl-text">{s.text}</span>}
                </button>
              ))}
              {items.map(({ s, start }, i) => {
                if (!s.trans || s.trans === "cut") return null;
                const end = i === items.length - 1;
                const name = transName(s, end);
                return (
                  <span
                    key={`${s.id}-tr`}
                    className={`tl-tr tr-${s.trans}` + (end ? " is-end" : "")}
                    style={{ left: (start + s.dur) * pps - (end ? 10 : 0) }}
                    role="img"
                    aria-label={name}
                    title={`${name} · ${t("deskSecs", { n: s.trans_dur })}`}
                  />
                );
              })}
            </div>
            {row(t("deskCaptions"), "tl-caps", capBars, 2, capInfo)}
            {row(t("deskSounds"), "tl-snd", soundBars, 3)}
            <div
              className={"tl-music" + (cut.music ? "" : " is-none")}
              style={{ width: Math.max(total * pps, 1) }}
              data-bar="music"
              data-file={cut.music?.src}
            >
              {cut.music
                ? `♪ ${t("deskMusic", { name: baseName(cut.music.src), start: cut.music.start, vol: pct(cut.music.volume, 1) })}` +
                  `${cut.music.duck ? ` · ${t("deskDuck")}` : ""} · ${keep}`
                : `${t("deskNoMusic")} · ${keep}`}
            </div>
            <div className="tl-play" ref={desk.headRef} aria-hidden="true" />
          </div>
        ) : (
          <div className="tl-empty">{desk.versions ? t("deskTimelineEmpty") : ""}</div>
        )}
      </div>
      {tip && (
        <div className="tl-tip" role="tooltip" style={{ left: tip.x, top: tip.y }}>
          <b>{tip.title}</b>
          {tip.sub && <span className="num">{tip.sub}</span>}
        </div>
      )}
    </section>
  );
}
