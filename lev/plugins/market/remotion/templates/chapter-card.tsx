// Chapter card, a break between sections ("Part two"): a panel sweeps in, the kicker and the big title rise, an
// accent line draws, a faint big number sits behind, then the panel sweeps out. Original design by Kaipai.
// Laid over the video it works as a wipe: the panel covers the picture and uncovers it again.
// Props: kicker? (e.g. "PART 02"; its number becomes the faint big one), title, subtitle?, theme?, color? (accent),
// background? (the panel's colour)
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Background, Frame, look, mix, str } from "./common";

const ip = (f: number, a: number, b: number, x: number, y: number, e: (t: number) => number = Easing.out(Easing.cubic)) =>
  interpolate(f, [a, b], [x, y], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });

export default function ChapterCard(p: Frame & Record<string, unknown>) {
  const f = useCurrentFrame();
  const { __w: W, __h: H, __frames: N } = p;
  // the panel is always drawn (over the video too): its text is in the theme's own colours
  const t = look({ ...p, __transparent: false, background: str(p.background) === "transparent" ? "" : p.background });
  const short = Math.min(W, H);
  const u = short / 1080;
  const portrait = H > W;
  const kicker = str(p.kicker, "PART 02");
  const title = str(p.title, "Part two");
  const subtitle = str(p.subtitle);
  const ease = Easing.inOut(Easing.cubic);

  // the panel: sweeps in from the left over 0–22 %, out to the right over 78–100 %
  const inP = ip(f, 0, N * 0.22, 0, 1, ease);
  const outP = ip(f, N * 0.78, N * 0.98, 0, 1, ease);
  const panelL = (inP - 1) * 100 + outP * 100; // %
  const t1 = ip(f, N * 0.2, N * 0.4, 0, 1);
  const t2 = ip(f, N * 0.28, N * 0.5, 0, 1);
  const line = ip(f, N * 0.3, N * 0.55, 0, 1, ease);
  const fs = Math.min(170 * u, (W * 0.86) / Math.max(Array.from(title).length, 3));
  const ghost = short * 0.9;
  const digits = (kicker.match(/[0-9]+/) || [""])[0];

  return (
    <AbsoluteFill style={{ fontFamily: t.font, overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, transform: `translateX(${panelL}%)` }}>
        <Background t={t} frame={f} total={N} short={short} force />
        <div style={{ position: "absolute", right: 0, top: 0, bottom: 0, width: 26 * u, background: t.accent }} />
        {digits ? (
          <div style={{ position: "absolute", right: -ghost * 0.05, bottom: -ghost * 0.18, fontSize: ghost, fontWeight: 900,
                        color: mix(t.ink, 6), lineHeight: 1, letterSpacing: -10 * u }}>{digits}</div>
        ) : null}
        <AbsoluteFill style={{ justifyContent: "center", padding: `0 ${W * (portrait ? 0.1 : 0.12)}px` }}>
          <div>
            <div style={{ fontSize: 34 * u, fontWeight: 700, letterSpacing: 10 * u, color: t.accent, opacity: t1,
                          transform: `translateY(${(1 - t1) * 24 * u}px)` }}>{kicker}</div>
            <div style={{ overflow: "hidden", marginTop: 14 * u, paddingBottom: 10 * u }}>
              <div style={{ fontSize: fs, fontWeight: t.weight, color: t.ink, lineHeight: 1.15, whiteSpace: "nowrap",
                            transform: `translateY(${(1 - t2) * 110}%)` }}>{title}</div>
            </div>
            <div style={{ marginTop: 22 * u, height: 8 * u, width: Math.min(W * 0.5, 520 * u) * line, background: t.accent }} />
            {subtitle ? (
              <div style={{ marginTop: 30 * u, fontSize: 40 * u, color: t.dim, opacity: ip(f, N * 0.42, N * 0.6, 0, 1) }}>{subtitle}</div>
            ) : null}
          </div>
        </AbsoluteFill>
      </div>
    </AbsoluteFill>
  );
}
