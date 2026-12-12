// What the conversation shows besides words (App.tsx): each version of the cut as a player card with Export,
// the files added as a row of thumbnails, the pictures, clips and sounds a tool made right under its call, and the background agents as progress cards. The project page is the
// conversation alone; everything 开拍 makes appears in it, where it was made.
import { useEffect, useRef, useState } from "react";
import { Badge, NowLine, OPEN, elapsed, fmtClock, nowOf, statusKey, useNow, type Crew } from "./Crew";
import { fileKind, fileUrl, fmtDur, thumbUrl, type T } from "./common";
import "./talk.css";

// ---- saved conversations (GET /api/sessions) ----
export type SavedItem =
  | { kind: "text"; text: string }
  | { kind: "user"; text: string } // said mid-turn
  | { kind: "tool"; name: string; call: string; result: string[]; error: boolean; media?: string[] };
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
  task?: string; // a background agent's conversation
  title?: string; // …and its task's title
};

// ---- versions of the cut (GET /api/cuts) ----
export type Version = {
  id: string;
  title: string;
  note: string;
  aspect?: string;
  segs: number;
  duration: number;
  preview: boolean; // its preview video is made
  rendering?: boolean; // …or being made
  task?: string | null;
};
const previewPath = (v: string) => `.lev/cache/previews/${v}.mp4`;

/** The project's versions; fetched again when tick changes, and every second while a preview is being made. */
export function useVersions(project: string, tick: number) {
  const [versions, setVersions] = useState<Version[] | null>(null);
  const [n, setN] = useState(0);
  const waited = useRef(0);
  useEffect(() => {
    waited.current = 0;
  }, [tick]);
  useEffect(() => {
    if (!project) return;
    let off = false;
    fetch(`/api/cuts?project=${encodeURIComponent(project)}`)
      .then((r) => r.json())
      .then((r) => !off && setVersions(r.versions ?? []))
      .catch(() => {});
    return () => {
      off = true;
    };
  }, [project, tick, n]);
  // a preview on its way (or a new version whose render hasn't started yet: looked at for 20 s)
  const last = versions?.[versions.length - 1];
  const waiting = !!versions?.some((v) => v.rendering) || (!!last && !last.preview && waited.current < 20);
  useEffect(() => {
    if (!waiting) return;
    const id = window.setTimeout(() => (waited.current++, setN((x) => x + 1)), 1000);
    return () => clearTimeout(id);
  }, [waiting, versions]);
  return versions;
}

/** One version of the cut in the conversation: its preview to play, and Export. */
export function CutCard({
  v,
  versions,
  project,
  t,
  busy,
  onExport,
}: {
  v: string;
  versions: Version[] | null;
  project: string;
  t: T;
  busy: boolean;
  onExport: (v: string) => void;
}) {
  const info = versions?.find((x) => x.id === v);
  const n = v.replace(/^v/, "");
  return (
    <div className="result-card cut-card">
      <div className="result-head">
        <span>
          <b>{t("tk_cut", { n })}</b>
          {info && (
            <span className="dim num">
              {" "}
              · {[info.title, info.aspect, info.duration ? fmtDur(info.duration) : ""].filter(Boolean).join(" · ")}
            </span>
          )}
        </span>
        {info && (
          <button className="btn btn-solid btn-small" data-guide="export" disabled={busy} onClick={() => onExport(v)}>
            {t("deskExport")}
          </button>
        )}
      </div>
      {!versions ? null : !info ? (
        <p className="dim small">{t("tk_cutGone")}</p>
      ) : info.preview ? (
        <video
          className="player"
          data-guide="preview"
          src={fileUrl(project, previewPath(v))}
          poster={thumbUrl(project, previewPath(v))}
          controls
          playsInline
          preload="none"
        />
      ) : (
        <p className="cut-wait dim">
          <span className="rec" aria-hidden="true" /> {t("tk_cutWait")}
        </p>
      )}
      {info?.note && <p className="cut-note dim small">{info.note}</p>}
    </div>
  );
}

/** Files added to the project, as thumbnails; a click plays one right under the row (another click closes it). */
export function MediaStrip({
  names,
  mtimes,
  project,
  t,
}: {
  names: string[];
  mtimes: Map<string, number>;
  project: string;
  t: T;
}) {
  const [open, setOpen] = useState<string | null>(null); // the file playing right under the row
  const kindOpen = open ? fileKind(open) : "other";
  const src = open ? fileUrl(project, `media/${open}`) : "";
  return (
    <>
    <div className="media-strip" aria-label={t("media")}>
      {names.map((name) => {
        const kind = fileKind(name);
        return (
          <button key={name} type="button" className={"media-chip" + (open === name ? " is-open" : "")} title={name} aria-expanded={open === name} onClick={() => setOpen(open === name ? null : name)}>
            <span className="media-chip-pic">
              {kind === "video" || kind === "image" ? (
                <img src={thumbUrl(project, `media/${name}`, mtimes.get(name) ?? "")} alt="" loading="lazy" onError={(e) => e.currentTarget.remove()} />
              ) : (
                <span aria-hidden="true">{kind === "audio" ? "♪" : "·"}</span>
              )}
            </span>
            <span className="media-chip-name">{name}</span>
          </button>
        );
      })}
    </div>
    {open && (
      <div className="media-open">
        <div className="result-head">
          <b>{open}</b>
          <button type="button" className="btn btn-line btn-small" onClick={() => setOpen(null)} aria-label={t("close")}>
            ×
          </button>
        </div>
        {kindOpen === "video" ? (
          <video className="player" src={src} controls playsInline autoPlay />
        ) : kindOpen === "image" ? (
          <img className="player" src={src} alt={open} />
        ) : kindOpen === "audio" ? (
          <audio className="player-audio" src={src} controls autoPlay />
        ) : (
          <a href={src} target="_blank" rel="noreferrer">{open}</a>
        )}
      </div>
    )}
    </>
  );
}

const ROW = 24; // files shown before "All n files"

/** Material a tool made (AI images, clips, voice-over …), right under the call that made it: one picture or clip
 * large, several as a row (a click opens one), sounds as small players. */
export function MadeMedia({ names, mtimes, project, t }: { names: string[]; mtimes: Map<string, number>; project: string; t: T }) {
  const [open, setOpen] = useState<string | null>(null);
  const [all, setAll] = useState(false);
  // the version asks for the file again when it was made anew under the same name
  const url = (name: string) => `${fileUrl(project, `media/${name}`)}&v=${mtimes.get(name) ?? ""}`;
  const seen = names.filter((n) => ["image", "video"].includes(fileKind(n)));
  const heard = names.filter((n) => fileKind(n) === "audio");
  const full = (name: string) =>
    fileKind(name) === "video" ? (
      <video className="player" src={url(name)} poster={thumbUrl(project, `media/${name}`, mtimes.get(name) ?? "")} controls playsInline preload="none" />
    ) : (
      <a href={url(name)} target="_blank" rel="noreferrer">
        <img src={url(name)} alt={name} />
      </a>
    );
  return (
    <div className="made">
      {seen.length === 1 ? (
        <figure className="made-one">
          {full(seen[0])}
          <figcaption className="dim small">{seen[0]}</figcaption>
        </figure>
      ) : seen.length > 1 ? (
        <div className="made-row">
          {(all ? seen : seen.slice(0, ROW)).map((name) => (
            <button key={name} type="button" className={"made-pic" + (open === name ? " is-open" : "")} title={name} aria-label={name} aria-expanded={open === name} onClick={() => setOpen(open === name ? null : name)}>
              <img src={thumbUrl(project, `media/${name}`, mtimes.get(name) ?? "")} alt="" onError={(e) => e.currentTarget.remove()} />
              {fileKind(name) === "video" && <span className="made-play" aria-hidden="true">▶</span>}
            </button>
          ))}
        </div>
      ) : null}
      {open && seen.length > 1 && (
        <figure className="made-one" key={open}>
          {full(open)}
          <figcaption className="dim small">{open}</figcaption>
        </figure>
      )}
      {(all ? heard : heard.slice(0, 4)).map((name) => (
        <div key={name} className="made-sound">
          <span className="dim small">{name}</span>
          <audio src={url(name)} controls preload="none" />
        </div>
      ))}
      {!all && (seen.length > ROW || heard.length > 4) && (
        <button type="button" className="link" onClick={() => setAll(true)}>
          {t("tk_allMedia", { n: names.length })}
        </button>
      )}
    </div>
  );
}

/** The background agents at work in this project (and those that ended while the page was open). */
export function CrewCards({ crew, t }: { crew: Crew; t: T }) {
  const seen = useRef(new Set<string>());
  for (const a of crew.agents) if (OPEN(a.task.status)) seen.current.add(a.task.id);
  const shown = crew.agents.filter((a) => seen.current.has(a.task.id));
  const now = useNow(shown.some((a) => OPEN(a.task.status)));
  if (!shown.length) return null;
  return (
    <div className="crew-cards">
      {shown.map((a) => {
        const open = OPEN(a.task.status);
        return (
          <div key={a.task.id} className="crew-card">
            <Badge letter={a.letter} color={a.color} status={a.task.status} size={30} />
            <div className="crew-card-main">
              <div className="crew-card-h">
                <b>{a.task.title}</b>
                <span className="dim small num">
                  {t(statusKey(a.task.status))} · {fmtClock(elapsed(a.task, now))}
                </span>
              </div>
              {open ? <NowLine now={nowOf(a, t)} /> : a.task.error ? <div className="small err-text">{a.task.error}</div> : null}
            </div>
            {open && (
              <button className="btn btn-line btn-small" onClick={() => void crew.stop(a.task.id)}>
                {t("stop")}
              </button>
            )}
          </div>
        );
      })}
    </div>
  );
}
