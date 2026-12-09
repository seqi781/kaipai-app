// Two versions side by side (from the canvas: "Compare" on one version card, then "Compare with v1" on another).
// One play button and one scrubber drive both previews; the left one leads and the right one is pulled back in
// step when it drifts. Sound from the left, the right or neither. Esc closes, Space plays / pauses.
import { useCallback, useEffect, useRef, useState } from "react";
import type { Version } from "./Desk";
import { fileUrl, type T } from "./common";

const previewPath = (v: string) => `.lev/cache/previews/${v}.mp4`;
const fmt = (x: number) => `${Math.floor(x / 60)}:${String(Math.floor(x % 60)).padStart(2, "0")}`;

export default function Compare({
  t,
  project,
  a,
  b,
  onOpen,
  onClose,
}: {
  t: T;
  project: string;
  a: Version;
  b: Version;
  onOpen: (id: string) => void;
  onClose: () => void;
}) {
  const refs = [useRef<HTMLVideoElement>(null), useRef<HTMLVideoElement>(null)];
  const playBtn = useRef<HTMLButtonElement>(null);
  const [playing, setPlaying] = useState(false);
  const [time, setTime] = useState(0);
  const [sound, setSound] = useState<"a" | "b" | "off">("a");
  const loop = useRef(0);
  const total = Math.max(a.duration || 0, b.duration || 0);

  const vids = () => refs.map((r) => r.current).filter((v): v is HTMLVideoElement => !!v);

  // keep the two in step while playing; stop when both have ended
  const tick = useCallback(() => {
    const [l, r] = refs.map((x) => x.current);
    const lead = l && !l.ended ? l : r;
    if (lead) {
      setTime(lead.currentTime);
      const other = lead === l ? r : l;
      if (
        other &&
        !other.ended &&
        lead.currentTime < (other.duration || 0) &&
        Math.abs(other.currentTime - lead.currentTime) > 0.15
      )
        other.currentTime = lead.currentTime;
    }
    if (vids().every((v) => v.ended || v.paused)) {
      setPlaying(false);
      return;
    }
    loop.current = requestAnimationFrame(tick);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const play = () => {
    const vs = vids();
    if (!vs.length) return;
    if (vs.every((v) => v.ended || v.currentTime >= (v.duration || 0) - 0.05)) for (const v of vs) v.currentTime = 0;
    for (const v of vs) if (v.currentTime < (v.duration || 0)) void v.play().catch(() => {});
    setPlaying(true);
    cancelAnimationFrame(loop.current);
    loop.current = requestAnimationFrame(tick);
  };
  const pause = () => {
    for (const v of vids()) v.pause();
    cancelAnimationFrame(loop.current);
    setPlaying(false);
  };
  const seek = (x: number) => {
    for (const v of vids()) v.currentTime = Math.min(x, Math.max(0, (v.duration || 0) - 0.05));
    setTime(x);
  };

  useEffect(() => {
    const [l, r] = refs.map((x) => x.current);
    if (l) l.muted = sound !== "a";
    if (r) r.muted = sound !== "b";
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sound]);

  useEffect(() => {
    playBtn.current?.focus();
    return () => cancelAnimationFrame(loop.current);
  }, []);

  const onKey = (e: React.KeyboardEvent) => {
    if (e.key === "Escape") {
      e.stopPropagation();
      onClose();
    } else if (e.key === " " && !(e.target as Element).closest("button, input")) {
      e.preventDefault();
      if (playing) pause();
      else play();
    }
  };

  const side = (v: Version, i: number) => (
    <section className="cmp-side" key={v.id}>
      <div className="cmp-head">
        <b className="num">{v.id}</b> {v.title ? t("deskTitle", { title: v.title }) : ""}
      </div>
      <div className="cmp-pic">
        {v.preview ? (
          <video
            ref={refs[i]}
            src={fileUrl(project, previewPath(v.id))}
            preload="auto"
            playsInline
            muted={i === 0 ? sound !== "a" : sound !== "b"}
            onClick={() => (playing ? pause() : play())}
          />
        ) : (
          <div className="dim small">{v.rendering ? t("deskRendering", { v: v.id }) : t("deskNoPreview")}</div>
        )}
      </div>
      <div className="dim small num">
        {[
          v.by === "user" ? t("deskByUser") : t("deskByAgent"),
          t("deskSecs", { n: Math.round(v.duration * 10) / 10 }),
          v.segs === 1 ? t("deskSeg1") : t("deskSegs", { n: v.segs }),
          v.parent ? t("cvFrom", { v: v.parent }) : "",
        ]
          .filter(Boolean)
          .join(" · ")}
      </div>
      {v.note && <p className="cmp-note">{v.note}</p>}
      <button type="button" className="btn btn-line btn-small" onClick={() => onOpen(v.id)}>
        {t("cvOpenDesk")}
      </button>
    </section>
  );

  return (
    <div className="modal-bg" onClick={onClose}>
      <div
        className="modal cmp"
        role="dialog"
        aria-modal="true"
        aria-labelledby="cmp-title"
        onClick={(e) => e.stopPropagation()}
        onKeyDown={onKey}
      >
        <div className="mp-head">
          <h2 className="display" id="cmp-title">
            {t("cmpTitle", { a: a.id, b: b.id })}
          </h2>
          <button className="x" onClick={onClose} aria-label={t("close")} title={t("close")}>
            ×
          </button>
        </div>
        <div className="cmp-cols">{[a, b].map(side)}</div>
        <div className="cmp-bar">
          <button
            ref={playBtn}
            type="button"
            className="send"
            onClick={() => (playing ? pause() : play())}
            aria-label={playing ? t("cmpPause") : t("cmpPlay")}
            title={playing ? t("cmpPause") : t("cmpPlay")}
          >
            {playing ? "❚❚" : "▶"}
          </button>
          <input
            type="range"
            min={0}
            max={total || 1}
            step={0.05}
            value={time}
            onChange={(e) => seek(Number(e.target.value))}
            aria-label={t("cmpSeek")}
          />
          <span className="num dim">
            {fmt(time)} / {fmt(total)}
          </span>
          <div className="cmp-sound" role="group" aria-label={t("cmpSound")}>
            <span className="dim small">{t("cmpSound")}</span>
            {(["a", "b", "off"] as const).map((s) => (
              <button
                key={s}
                type="button"
                className={sound === s ? "on" : ""}
                aria-pressed={sound === s}
                onClick={() => setSound(s)}
              >
                {s === "a" ? a.id : s === "b" ? b.id : t("cmpMute")}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
