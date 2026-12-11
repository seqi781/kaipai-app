// 开拍: the 懒 video of hbg-hanzi-chaizi-video (https://github.com/Mr-funny/hbg-hanzi-chaizi-video, MIT,
// Mr-funny) made general: any character is written stroke by stroke on the top board while, below, it splits into
// its parts, each of which becomes a character of its own; a narration and one-line captions run under it.
//
// props: {
//   char: "懒",                       the character (its strokes come from hanzi-writer-data, MIT)
//   parts: ["心", "赖"],              what the two parts become (optional: without it they only split apart)
//   split: [0, 1, 2],                 the strokes of the first part (default: the radical's strokes)
//   narration: "media/lan.mp3",       the voice-over (optional); the video is as long as it
//   captions: [{text, startMs, endMs}] or lines: ["…", "…"] (spread over the length by their length)
//   highlights: ["心", "赖"],          words drawn in yellow in the captions (default: char and parts)
//   duration: 10,                     seconds, without a narration (default 10)
//   bgm: "media/x.mp3", bgmVolume: 0.25
// }
import React from "react";
import {
  AbsoluteFill,
  Audio,
  CalculateMetadataFunction,
  Composition,
  Easing,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { getAudioDurationInSeconds } from "@remotion/media-utils";

const FPS = 30;
const CDN = "https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0/";
const COLORS = {
  board: "#103e36",
  cream: "#fff7df",
  yellow: "#ffd84d",
  red: "#ff6655",
  brown: "#8c5937",
  darkBrown: "#2c1b14",
};

type Glyph = { strokes: string[]; medians: number[][][]; radStrokes?: number[] };
type Caption = { text: string; startMs: number; endMs: number };
export type ChaiziProps = {
  char: string;
  parts?: string[];
  split?: number[];
  narration?: string;
  captions?: Caption[];
  lines?: string[];
  highlights?: string[];
  duration?: number;
  bgm?: string;
  bgmVolume?: number;
  // filled in by calculateMetadata
  glyph?: Glyph;
  partGlyphs?: Glyph[];
  seconds?: number;
};

const load = async (c: string): Promise<Glyph> => {
  const r = await fetch(CDN + encodeURIComponent(c) + ".json");
  if (!r.ok) throw new Error(`No stroke data for ${c} (hanzi-writer-data)`);
  return r.json();
};

const calculateMetadata: CalculateMetadataFunction<ChaiziProps> = async ({ props }) => {
  if (!props.char) throw new Error("props.char: the character to write and split");
  const glyph = await load(props.char);
  const partGlyphs = await Promise.all((props.parts ?? []).slice(0, 2).map(load));
  let seconds = props.duration ?? 10;
  if (props.narration) seconds = (await getAudioDurationInSeconds(props.narration)) + 0.6;
  else if (props.captions?.length) seconds = Math.max(...props.captions.map((c) => c.endMs)) / 1000 + 0.6;
  return {
    durationInFrames: Math.max(90, Math.ceil(seconds * FPS)),
    props: { ...props, glyph, partGlyphs, seconds },
  };
};

const pathLength = (pts: number[][]) =>
  pts.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);

const centre = (glyph: Glyph, idx: number[]) => {
  const pts = idx.flatMap((i) => glyph.medians[i] ?? []);
  if (!pts.length) return [512, 450];
  return [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length];
};

const easeInOut = Easing.bezier(0.45, 0, 0.55, 1);
const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
const timed = (frame: number, fps: number, a: number, b: number, easing = easeInOut) =>
  interpolate(frame, [a * fps, b * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });

const ChalkDust: React.FC = () => (
  <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
    {Array.from({ length: 70 }, (_, i) => (
      <span
        key={i}
        style={{
          position: "absolute",
          left: `${4 + ((i * 37) % 92)}%`,
          top: `${3 + ((i * 53) % 94)}%`,
          width: 1 + (i % 3),
          height: 1 + (i % 3),
          borderRadius: 999,
          background: COLORS.cream,
          opacity: 0.03 + (i % 5) * 0.008,
        }}
      />
    ))}
  </div>
);

const Board: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: COLORS.brown }}>
    <div
      style={{
        position: "absolute",
        inset: 28,
        overflow: "hidden",
        background: COLORS.board,
        border: `8px solid ${COLORS.darkBrown}`,
        boxShadow: "inset 0 0 95px rgba(0,0,0,0.34)",
      }}
    >
      <ChalkDust />
      {children}
      <div
        style={{
          position: "absolute",
          left: 52,
          right: 52,
          bottom: 68,
          height: 34,
          borderRadius: "4px 4px 18px 18px",
          background: "#573724",
          boxShadow: `0 8px 0 ${COLORS.darkBrown}`,
        }}
      />
    </div>
  </AbsoluteFill>
);

const panel: React.CSSProperties = {
  position: "absolute",
  left: 72,
  right: 92,
  border: "4px solid rgba(255,247,223,0.28)",
  borderRadius: 34,
  background: "rgba(4,30,25,0.2)",
  filter: "drop-shadow(7px 9px 0 rgba(0,0,0,0.14))",
};

const Writing: React.FC<{ glyph: Glyph }> = ({ glyph }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const total = interpolate(frame, [0, durationInFrames - 1], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const lengths = glyph.medians.map(pathLength);
  const sum = lengths.reduce((a, b) => a + b, 0) || 1;
  let cursor = 0;
  const strokes = glyph.strokes.map((shape, i) => {
    const start = cursor / sum;
    cursor += lengths[i];
    return {
      shape,
      length: lengths[i],
      span: [start, cursor / sum] as const,
      median: glyph.medians[i].map((p, j) => `${j ? "L" : "M"} ${p[0]} ${p[1]}`).join(" "),
    };
  });
  return (
    <div style={{ ...panel, top: 74, height: 770, padding: "18px 92px 10px" }}>
      <svg viewBox="0 0 1024 920" style={{ width: "100%", height: "100%", overflow: "visible" }}>
        <defs>
          {strokes.map((s, i) => (
            <clipPath id={`kp-stroke-${i}`} key={i}>
              <path d={s.shape} />
            </clipPath>
          ))}
        </defs>
        <g transform="scale(1,-1) translate(0,-900)">
          {strokes.map((s, i) => (
            <path key={`g${i}`} d={s.shape} fill={COLORS.cream} opacity={0.07} />
          ))}
          {strokes.map((s, i) => {
            const local = interpolate(total, s.span, [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
            return (
              <React.Fragment key={`s${i}`}>
                <path
                  d={s.shape}
                  fill={COLORS.cream}
                  opacity={interpolate(local, [0.86, 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
                />
                <path
                  d={s.median}
                  fill="none"
                  stroke={COLORS.cream}
                  strokeWidth={118}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeDasharray={`${s.length} ${s.length}`}
                  strokeDashoffset={s.length * (1 - local)}
                  opacity={interpolate(local, [0, 0.04, 0.94, 1], [0, 1, 1, 0], {
                    extrapolateLeft: "clamp",
                    extrapolateRight: "clamp",
                  })}
                  clipPath={`url(#kp-stroke-${i})`}
                />
              </React.Fragment>
            );
          })}
        </g>
      </svg>
    </div>
  );
};

const Paths: React.FC<{ paths: string[]; color: string }> = ({ paths, color }) => (
  <>
    {paths.map((d, i) => (
      <path key={i} d={d} fill={color} />
    ))}
  </>
);

const Splitting: React.FC<{ glyph: Glyph; split: number[]; parts: Glyph[] }> = ({ glyph, split, parts }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = timed(frame, fps, 0.25, 0.8125, easeOut);
  const apart = timed(frame, fps, 0.9375, 2.3125);
  const morph = parts.length === 2 ? timed(frame, fps, 2.4375, 3.9375) : 0;
  const rest = glyph.strokes.map((_, i) => i).filter((i) => !split.includes(i));
  const [ax, ay] = centre(glyph, split);
  const [bx, by] = centre(glyph, rest);
  const len = Math.hypot(bx - ax, by - ay) || 1;
  const [dx, dy] = [(bx - ax) / len, (by - ay) / len];
  const shiftA = interpolate(apart, [0, 1], [0, -70]);
  const shiftB = interpolate(apart, [0, 1], [0, 110]);
  const scale = interpolate(morph, [0, 1], [0.78, 1]);
  return (
    <div style={{ ...panel, top: 900, height: 520, overflow: "hidden" }}>
      <svg
        viewBox="0 0 1024 900"
        style={{
          position: "absolute",
          left: 66,
          right: 66,
          top: 2,
          width: "calc(100% - 132px)",
          height: 470,
          overflow: "visible",
          opacity: enter,
        }}
      >
        <g transform="scale(1,-1) translate(0,-900)">
          <g opacity={1 - morph} transform={`translate(${dx * shiftA} ${dy * shiftA})`}>
            <Paths paths={split.map((i) => glyph.strokes[i]).filter(Boolean)} color={COLORS.yellow} />
          </g>
          <g opacity={1 - morph} transform={`translate(${dx * shiftB} ${dy * shiftB})`}>
            <Paths paths={rest.map((i) => glyph.strokes[i])} color={COLORS.red} />
          </g>
        </g>
        {parts.map((p, i) => (
          <g key={i} opacity={morph} transform={`translate(${i ? 530 : 40} 185) scale(${0.48 * scale})`}>
            <g transform="scale(1,-1) translate(0,-900)">
              <Paths paths={p.strokes} color={i ? COLORS.red : COLORS.yellow} />
            </g>
          </g>
        ))}
      </svg>
    </div>
  );
};

const Captions: React.FC<{ captions: Caption[]; highlights: string[] }> = ({ captions, highlights }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const active = captions.find((c) => ms >= c.startMs && ms < c.endMs);
  if (!active) return null;
  const words = highlights.filter(Boolean).sort((a, b) => b.length - a.length);
  const esc = words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const text = active.text.replace(/[，。！？、；：,.!?;:]+$/, ""); // the voice keeps the pause, the screen not
  const shown = esc.length ? text.split(new RegExp(`(${esc.join("|")})`, "g")) : [text];
  return (
    <div
      style={{
        position: "absolute",
        zIndex: 50,
        left: 76,
        right: 96,
        bottom: 252,
        minHeight: 142,
        padding: "24px 38px",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        border: "5px solid #fff7df",
        borderRadius: 30,
        background: "rgba(5, 29, 24, 0.94)",
        boxShadow: "12px 14px 0 rgba(0,0,0,0.2)",
        transform: `scale(${interpolate(ms - active.startMs, [0, 150], [0.9, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })})`,
      }}
    >
      <div
        style={{
          color: COLORS.cream,
          fontSize: text.length > 16 ? 40 : 46,
          fontWeight: 900,
          lineHeight: 1.35,
          textAlign: "center",
          letterSpacing: 1,
        }}
      >
        {shown.map((p, i) => (
          <span key={i} style={{ color: words.includes(p) ? COLORS.yellow : COLORS.cream }}>
            {p}
          </span>
        ))}
      </div>
    </div>
  );
};

const spread = (lines: string[], seconds: number): Caption[] => {
  const weights = lines.map((l) => Math.max(2, l.length));
  const sum = weights.reduce((a, b) => a + b, 0);
  let at = 0;
  return lines.map((text, i) => {
    const len = ((seconds - 0.6) * 1000 * weights[i]) / sum;
    const c = { text, startMs: Math.round(at), endMs: Math.round(at + len) };
    at += len;
    return c;
  });
};

export const ChaiziVideo: React.FC<ChaiziProps> = (props) => {
  const glyph = props.glyph!;
  const split = props.split ?? glyph.radStrokes ?? glyph.strokes.map((_, i) => i).slice(0, Math.ceil(glyph.strokes.length / 2));
  const captions = props.captions ?? (props.lines ? spread(props.lines, props.seconds ?? 10) : []);
  return (
    <Board>
      {props.bgm ? <Audio src={props.bgm} volume={props.bgmVolume ?? 0.25} loop /> : null}
      {props.narration ? <Audio src={props.narration} volume={1} /> : null}
      <Writing glyph={glyph} />
      <Splitting glyph={glyph} split={split} parts={props.partGlyphs ?? []} />
      <Captions captions={captions} highlights={props.highlights ?? [props.char, ...(props.parts ?? [])]} />
    </Board>
  );
};

export const ChaiziComposition: React.FC = () => (
  <Composition
    id="Chaizi"
    component={ChaiziVideo}
    durationInFrames={300}
    fps={FPS}
    width={1080}
    height={1920}
    defaultProps={{ char: "懒", parts: ["心", "赖"], lines: ["懒，是心里住进了一个赖"] } as ChaiziProps}
    calculateMetadata={calculateMetadata}
  />
);
