// Opening title: the title rises in character by character, an accent line draws under it, the subtitle fades in.
// Props: title, subtitle?, theme?, color? (accent), background? (colour | "transparent"; default the theme's)
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame } from "remotion";
import { Background, fit, Frame, look, str, titleInk } from "./common";

export default function Title(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const t = look(p);
  const title = str(p.title, "Title");
  const subtitle = str(p.subtitle);
  const short = Math.min(W, H);
  const size = fit(title, W * 0.84, short * 0.15);
  const chars = Array.from(title);
  const stagger = Math.max(1, Math.min(3, Math.round(18 / Math.max(1, chars.length))));
  const lineStart = 6 + chars.length * stagger;
  const line = spring({ frame: frame - lineStart, fps, config: { damping: 200 }, durationInFrames: 18 });
  const sub = interpolate(frame, [lineStart + 6, lineStart + 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const out = interpolate(frame, [total - 10, total - 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const drift = interpolate(frame, [0, total], [1, 1.04]);
  const ink = titleInk(t, size);
  return (
    <AbsoluteFill style={{ fontFamily: t.font }}>
      <Background t={t} frame={frame} total={total} short={short} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: t.transparent ? out : 1 }}>
        <div style={{ transform: `scale(${drift})`, display: "flex", flexDirection: "column", alignItems: "center" }}>
          <div style={{ display: "flex", whiteSpace: "pre", fontSize: size, fontWeight: t.weight, lineHeight: 1.15 }}>
            {chars.map((ch, i) => {
              const s = spring({ frame: frame - 4 - i * stagger, fps, config: { damping: 14, mass: 0.6 } });
              return (
                <span key={i} style={{ ...ink, display: "inline-block", opacity: Math.min(1, s * 1.4),
                                       transform: `translateY(${(1 - s) * size * 0.6}px)` }}>
                  {ch}
                </span>
              );
            })}
          </div>
          <div style={{ marginTop: size * 0.22, height: Math.max(4, size * 0.07), width: size * 2.4 * line,
                        background: t.accent, borderRadius: t.radius >= 0.02 ? size : 0 }} />
          {subtitle ? (
            <div style={{ marginTop: size * 0.3, fontSize: fit(subtitle, W * 0.8, size * 0.36), color: t.text.dim,
                          textShadow: t.text.shadow(size * 0.36), letterSpacing: "0.08em", opacity: sub,
                          transform: `translateY(${(1 - sub) * 12}px)` }}>
              {subtitle}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
