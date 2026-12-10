// Kinetic tech title: viewfinder corner brackets, mono labels, a running timecode and a level meter around a big
// title whose characters rise in one by one out of a blur; an accent bar fills under it, the subtitle follows.
// Rewritten from the style of MotionGit "Kinetic Tech" (MIT, Copyright (c) 2026 MotionGit contributors,
// https://github.com/motiontemplates/385712); no fonts, brand assets or media from the package.
// Props: title, subtitle?, tag? (top-left label), chapter? (bottom-left label), theme? (looks best in "tech"),
// color? (accent), background? (colour | "transparent")
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Background, Frame, look, mix, str, titleInk } from "./common";

const ip = (f: number, a: number, b: number, x: number, y: number, e: (t: number) => number = Easing.out(Easing.cubic)) =>
  interpolate(f, [a, b], [x, y], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });

export default function TechTitle(p: Frame & Record<string, unknown>) {
  const f = useCurrentFrame();
  const { __w: W, __h: H, __frames: N, __fps: fps } = p;
  const t = look(p);
  const short = Math.min(W, H);
  const u = short / 1080;
  const title = str(p.title, "Kinetic Tech");
  const subtitle = str(p.subtitle);
  const tag = str(p.tag, "KINETIC TECH");
  const chapter = str(p.chapter, "01 — OPENING");
  const chars = Array.from(title);
  const fs = Math.min(150 * u, (W * 0.84) / Math.max(chars.length, 4));
  const m = 56 * u;
  const frameColour = mix(t.text.ink, 80);
  const bracket = (pos: React.CSSProperties) => (
    <div style={{ position: "absolute", width: 44 * u, height: 44 * u, borderColor: frameColour, borderStyle: "solid",
                  borderWidth: 0, ...pos, opacity: ip(f, 0, 8, 0, 1) }} />
  );
  const sec = Math.floor(f / fps), fr = f % fps;
  const tc = `00:00:${String(sec).padStart(2, "0")}:${String(Math.round((fr / fps) * 99)).padStart(2, "0")}`;
  const barP = ip(f, N * 0.28, N * 0.55, 0, 1, Easing.inOut(Easing.cubic));
  const subP = ip(f, N * 0.45, N * 0.65, 0, 1);
  const label: React.CSSProperties = { position: "absolute", fontFamily: t.mono, color: frameColour,
                                       textShadow: t.text.shadow(24 * u) };
  const ink = titleInk(t, fs);

  return (
    <AbsoluteFill style={{ fontFamily: t.font, overflow: "hidden" }}>
      <Background t={t} frame={f} total={N} short={short} />
      {bracket({ left: m, top: m, borderLeftWidth: 3 * u, borderTopWidth: 3 * u })}
      {bracket({ right: m, top: m, borderRightWidth: 3 * u, borderTopWidth: 3 * u })}
      {bracket({ left: m, bottom: m, borderLeftWidth: 3 * u, borderBottomWidth: 3 * u })}
      {bracket({ right: m, bottom: m, borderRightWidth: 3 * u, borderBottomWidth: 3 * u })}
      <div style={{ ...label, left: m + 60 * u, top: m + 2 * u, fontSize: 24 * u, letterSpacing: 4 * u, opacity: ip(f, 4, 16, 0, 1) }}>{tag}</div>
      <div style={{ ...label, right: m + 60 * u, top: m + 2 * u, fontSize: 24 * u, letterSpacing: 3 * u, opacity: ip(f, 4, 16, 0, 1) }}>{tc}</div>
      <div style={{ ...label, left: m + 60 * u, bottom: m + 2 * u, fontSize: 22 * u, letterSpacing: 3 * u, color: t.text.dim,
                    opacity: ip(f, 8, 20, 0, 1) * 0.7 }}>{chapter}</div>
      <div style={{ position: "absolute", right: m + 60 * u, bottom: m + 8 * u, display: "flex", gap: 5 * u, opacity: ip(f, 8, 20, 0, 1) }}>
        {Array.from({ length: 18 }).map((_, i) => (
          <div key={i} style={{ width: 4 * u, height: (10 + ((i * 7 + Math.floor(f / 3)) % 5) * 5) * u,
                                background: i < 6 ? t.accent : mix(t.text.ink, 30) }} />
        ))}
      </div>

      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", maxWidth: W * 0.9 }}>
          <div style={{ display: "flex", justifyContent: "center", whiteSpace: "nowrap" }}>
            {chars.map((c, i) => {
              const a = 6 + i * 3;
              const k = ip(f, a, a + 14, 0, 1);
              const blur = `blur(${(1 - k) * 10 * u}px)`;
              return (
                <span key={i} style={{
                  ...ink, display: "inline-block", fontSize: fs, fontWeight: t.weight, lineHeight: 1.1, letterSpacing: fs * 0.04,
                  opacity: k, transform: `translateY(${(1 - k) * 60 * u}px)`, filter: ink.filter ? `${ink.filter} ${blur}` : blur,
                }}>{c}</span>
              );
            })}
          </div>
          <div style={{ marginTop: 34 * u, width: Math.min(W * 0.62, chars.length * fs * 0.9), height: 8 * u,
                        background: mix(t.text.ink, 12), position: "relative", overflow: "hidden" }}>
            <div style={{ position: "absolute", left: 0, top: 0, height: "100%", width: `${barP * 100}%`, background: t.accent,
                          boxShadow: t.dark ? `0 0 ${24 * u}px ${t.accent}` : undefined }} />
          </div>
          {subtitle ? (
            <div style={{ marginTop: 34 * u, fontFamily: t.mono, fontSize: 32 * u, letterSpacing: 6 * u, color: t.accent,
                          textShadow: t.text.shadow(32 * u), opacity: subP, transform: `translateY(${(1 - subP) * 20 * u}px)` }}>{subtitle}</div>
          ) : null}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
