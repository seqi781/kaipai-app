// The shelf: what a project has made, at a glance (the first view of a project that has finished videos, App.tsx).
// Finished videos as covers in their groups (playing muted under the pointer), then the footage as thumbnails.
// A click opens the details in place: a big player, title, aspect, length, the publishing copy (to copy), download,
// "Keep working on this" (puts a line naming the video in the chat box) and "Open the cutting desk" (the timeline,
// on the cut version it was exported from). Footage opens in the same player.
import { useEffect, useState, type CSSProperties, type ReactNode } from "react";
import { coverUrl } from "./Stage";
import type { ProjectWork } from "./Works";
import { fileKind, fileUrl, fmtDur, fmtSize, thumbUrl, type T } from "./common";
import "./shelf.css";

export type ShelfFile = { name: string; size: number; mtime?: number; duration?: number | null; summary?: string };
export type ShelfOpen = { kind: "work"; id: string } | { kind: "media"; name: string } | null;

const ratio = (aspect?: string | null) => {
  const m = /^(\d+):(\d+)$/.exec(aspect ?? "");
  return m ? `${m[1]} / ${m[2]}` : "16 / 9";
};
const hover = {
  onMouseEnter: (e: { currentTarget: HTMLElement }) => void e.currentTarget.querySelector("video")?.play().catch(() => {}),
  onMouseLeave: (e: { currentTarget: HTMLElement }) => e.currentTarget.querySelector("video")?.pause(),
};

export default function Shelf({
  t,
  project,
  works,
  loaded,
  media,
  open,
  onOpen,
  onContinue,
  onDesk,
  upload,
}: {
  t: T;
  project: string;
  works: ProjectWork[];
  loaded: boolean;
  media: ShelfFile[];
  open: ShelfOpen;
  onOpen: (o: ShelfOpen) => void;
  onContinue: (w: ProjectWork) => void;
  onDesk: (w?: ProjectWork) => void;
  upload: ReactNode;
}) {
  const work = open?.kind === "work" ? works.find((w) => w.id === open.id) : undefined;
  const file = open?.kind === "media" ? media.find((f) => f.name === open.name) : undefined;

  // the publishing copy of the open video (a .md beside it)
  const [copy, setCopy] = useState("");
  const [copied, setCopied] = useState(false);
  useEffect(() => {
    setCopy("");
    setCopied(false);
    if (!work?.copy) return;
    let off = false;
    fetch(fileUrl(project, work.copy))
      .then((r) => (r.ok ? r.text() : ""))
      .then((x) => !off && setCopy(x.trim()))
      .catch(() => {});
    return () => {
      off = true;
    };
  }, [project, work?.id, work?.copy]);
  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === "Escape" && !(e.target as HTMLElement)?.closest?.("textarea, input") && onOpen(null);
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, [open]);

  if (work || file) {
    const src = work ? fileUrl(project, work.file) : fileUrl(project, `media/${file!.name}`);
    const kind = work ? "video" : fileKind(file!.name);
    return (
      <section className="shelf shelf-detail" aria-label={work?.title ?? file!.name}>
        <div className="shelf-bar">
          <button type="button" className="btn btn-line btn-small" onClick={() => onOpen(null)}>
            ← {t("sh_back")}
          </button>
          <h2 className="shelf-title">{work?.title ?? file!.name}</h2>
          <span className="dim small num">
            {work
              ? [work.aspect, work.duration ? fmtDur(work.duration) : "", work.group].filter(Boolean).join(" · ")
              : [file!.duration ? fmtDur(file!.duration) : "", fmtSize(file!.size)].filter(Boolean).join(" · ")}
          </span>
        </div>
        <div className="shelf-player">
          {kind === "video" ? (
            <video key={src} src={src} poster={work ? coverUrl({ project, file: work.file, cover: work.cover }) : undefined} controls playsInline autoPlay />
          ) : kind === "image" ? (
            <img src={src} alt={file!.name} />
          ) : kind === "audio" ? (
            <audio key={src} src={src} controls autoPlay />
          ) : (
            <p className="dim">{file!.name}</p>
          )}
        </div>
        <div className="shelf-acts">
          {work && (
            <>
              <button type="button" className="btn btn-solid btn-small" onClick={() => onContinue(work)}>
                {t("sh_continue")}
              </button>
              <button type="button" className="btn btn-line btn-small" onClick={() => onDesk(work)}>
                {t("sh_openDesk")}
              </button>
            </>
          )}
          <a className="btn btn-line btn-small" href={work ? fileUrl(project, work.file, true) : fileUrl(project, `media/${file!.name}`, true)}>
            ↓ {t("download")}
          </a>
          {work && <span className="dim small shelf-file">{work.file}</span>}
        </div>
        {file?.summary && <p className="shelf-summary">{file.summary}</p>}
        {work && copy && (
          <div className="shelf-copy">
            <div className="shelf-copy-h">
              <h3>{t("sh_copy")}</h3>
              <button
                type="button"
                className="btn btn-line btn-small"
                onClick={() => void navigator.clipboard?.writeText(copy).then(() => setCopied(true)).catch(() => {})}
              >
                {copied ? t("sh_copied") : t("sh_copyBtn")}
              </button>
            </div>
            <pre>{copy}</pre>
          </div>
        )}
      </section>
    );
  }

  // groups in the order of their newest video; the ungrouped ones last
  const groups: [string | null, ProjectWork[]][] = [];
  for (const w of works) {
    const at = groups.find(([k]) => k === (w.group ?? null));
    if (at) at[1].push(w);
    else groups.push([w.group ?? null, [w]]);
  }
  groups.sort((a, b) => (a[0] === null ? 1 : 0) - (b[0] === null ? 1 : 0));
  const named = groups.some(([g]) => g !== null);

  return (
    <section className="shelf" aria-label={t("viewShelf")}>
      <div className="shelf-h">
        <h2 className="display">
          {t("output")}
          {works.length > 0 && <b className="num">{works.length}</b>}
        </h2>
        <button type="button" className="btn btn-line btn-small" onClick={() => onDesk()}>
          {t("sh_openDesk")}
        </button>
      </div>
      {!loaded ? (
        <p className="dim">{t("loading")}</p>
      ) : works.length === 0 ? (
        <p className="dim">{t("sh_none")}</p>
      ) : (
        groups.map(([g, list]) => (
          <div key={g ?? "-"} className="shelf-group">
            {named && <h3 className="shelf-gh">{g ?? t("wk_ungrouped")}</h3>}
            <ul className="shelf-row">
              {list.map((w) => (
                <li key={w.id}>
                  <button type="button" className="shelf-card" onClick={() => onOpen({ kind: "work", id: w.id })} aria-label={t("reelPlayThis", { title: w.title })} {...hover}>
                    <span className="shelf-pic" style={{ "--ar": ratio(w.aspect) } as CSSProperties}>
                      <video src={fileUrl(project, w.file)} poster={coverUrl({ project, file: w.file, cover: w.cover })} muted loop playsInline preload="none" tabIndex={-1} />
                      {w.duration ? <span className="shelf-dur num">{fmtDur(w.duration)}</span> : null}
                    </span>
                    <span className="shelf-name">{w.title}</span>
                    <span className="shelf-meta dim num">{[w.aspect, w.copy && t("wk_hasCopy")].filter(Boolean).join(" · ")}</span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        ))
      )}

      <div className="shelf-h shelf-h2">
        <h2 className="display">
          {t("media")}
          {media.length > 0 && <b className="num">{media.length}</b>}
        </h2>
        {upload}
      </div>
      {media.length === 0 ? (
        <p className="dim">{t("noMedia")}</p>
      ) : (
        <ul className="shelf-media">
          {media.map((f) => {
            const kind = fileKind(f.name);
            return (
              <li key={f.name}>
                <button type="button" className="shelf-thumb" onClick={() => onOpen({ kind: "media", name: f.name })} title={f.summary || f.name}>
                  <span className="shelf-thumb-pic">
                    {kind === "video" || kind === "image" ? (
                      <img src={thumbUrl(project, `media/${f.name}`, f.mtime ?? "")} alt="" loading="lazy" decoding="async" onError={(e) => e.currentTarget.remove()} />
                    ) : (
                      <span aria-hidden="true">{kind === "audio" ? "♪" : "·"}</span>
                    )}
                    {f.duration ? <span className="shelf-dur num">{fmtDur(f.duration)}</span> : null}
                  </span>
                  <span className="shelf-thumb-name">{f.name}</span>
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
