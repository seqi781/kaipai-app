// Key points: a title and 1–5 points that slide in one by one, each followed by an accent underline sweep. Over
// the video a dark shade comes in behind the text from the left.
// Rewritten as a Remotion component from HyperFrames mk-specs-list (Copyright 2026 HeyGen, Inc., Apache License 2.0,
// https://github.com/heygen-com/hyperframes): the row entrances and underline sweeps, changed from the HTML/GSAP.
// Props: title, points (1–5 short lines), theme?, color? (accent), background? (colour | "transparent")
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Background, Frame, look, mix, str, titleInk } from "./common";

const ip = (f: number, a: number, b: number, x: number, y: number, e: (t: number) => number = Easing.out(Easing.cubic)) =>
  interpolate(f, [a, b], [x, y], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });

export default function KeyPoints(p: Frame & Record<string, unknown>) {
  const f = useCurrentFrame();
  const { __w: W, __h: H, __frames: N } = p;
  const t = look(p);
  const short = Math.min(W, H);
  const u = short / 1080;
  const portrait = H > W;
  const title = str(p.title, "Key points");
  const given = Array.isArray(p.points) ? p.points.map((x) => str(x)).filter(Boolean) : [];
  const points = (given.length ? given : ["First", "Second", "Third"]).slice(0, 5);
  const n = points.length;
  const left = portrait ? W * 0.09 : W * 0.12;
  const colW = W - left * 2;
  const fs = Math.min(portrait ? 76 * u : 60 * u, (colW - 120 * u) / 9);
  const rowGap = Math.min(portrait ? 176 * u : 110 * u, (H * 0.6) / n);
  const totalH = 76 * u + (portrait ? 90 : 70) * u + rowGap * n;
  const titleP = ip(f, 0, N * 0.16, 0, 1);
  const startRows = N * 0.2;
  const span = N * 0.55;
  const round = t.radius >= 0.02;

  return (
    <AbsoluteFill style={{ fontFamily: t.font }}>
      <Background t={t} frame={f} total={N} short={short} />
      {t.transparent ? (
        <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 70%)", opacity: titleP }} />
      ) : null}
      <div style={{ position: "absolute", left, top: Math.max(H * 0.08, (H - totalH) / 2), width: colW }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20 * u, opacity: titleP, transform: `translateX(${(1 - titleP) * -40 * u}px)` }}>
          <div style={{ width: 10 * u, height: 76 * u, background: t.accent, borderRadius: round ? 5 * u : 0 }} />
          <div style={{ ...titleInk(t, 76 * u), fontSize: 76 * u, fontWeight: t.weight, letterSpacing: 2 * u }}>{title}</div>
        </div>
        <div style={{ marginTop: (portrait ? 90 : 70) * u }}>
          {points.map((text, i) => {
            const a = startRows + (span * i) / n;
            const rp = ip(f, a, a + N * 0.14, 0, 1);
            const lp = ip(f, a + N * 0.05, a + N * 0.2, 0, 1, Easing.inOut(Easing.cubic));
            return (
              <div key={i} style={{ height: rowGap, opacity: rp, transform: `translateX(${(1 - rp) * -70 * u}px)` }}>
                <div style={{ display: "flex", alignItems: "baseline", gap: 26 * u }}>
                  <div style={{ fontSize: fs * 0.6, fontWeight: 800, color: t.accent, minWidth: 64 * u, fontFamily: t.mono,
                                textShadow: t.text.shadow(fs * 0.6) }}>{String(i + 1).padStart(2, "0")}</div>
                  <div style={{ fontSize: fs, fontWeight: 700, color: t.text.ink, textShadow: t.text.shadow(fs),
                                whiteSpace: "nowrap" }}>{text}</div>
                </div>
                <div style={{ marginTop: 16 * u, height: 3 * u, background: mix(t.text.ink, 14), borderRadius: round ? 2 * u : 0,
                              overflow: "hidden", width: colW }}>
                  <div style={{ height: "100%", background: t.accent, width: `${lp * 100}%` }} />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
}
