// Opening title: the title rises in character by character, an accent line draws under it, the subtitle fades in.
// Props: title, subtitle?, color? (accent), background? (colour | "transparent"; default a dark gradient)
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame } from "remotion";
import { Background, colour, fit, FONT, Frame, str } from "./common";

export default function Title(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const title = str(p.title, "Title");
  const subtitle = str(p.subtitle);
  const accent = colour(p.color, "#FFC93C");
  const short = Math.min(W, H);
  const size = fit(title, W * 0.84, short * 0.15);
  const chars = Array.from(title);
  const stagger = Math.max(1, Math.min(3, Math.round(18 / Math.max(1, chars.length))));
  const lineStart = 6 + chars.length * stagger;
  const line = spring({ frame: frame - lineStart, fps, config: { damping: 200 }, durationInFrames: 18 });
  const sub = interpolate(frame, [lineStart + 6, lineStart + 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const out = interpolate(frame, [total - 10, total - 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const drift = interpolate(frame, [0, total], [1, 1.04]);
  return (
    <AbsoluteFill style={{ fontFamily: FONT }}>
      <Background value={p.background} accent={accent} frame={frame} total={total} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: p.__transparent ? out : 1 }}>
        <div style={{ transform: `scale(${drift})`, display: "flex", flexDirection: "column", alignItems: "center" }}>
          <div style={{ display: "flex", whiteSpace: "pre", fontSize: size, fontWeight: 800, color: "#fff", lineHeight: 1.15,
                        textShadow: `0 ${size * 0.04}px ${size * 0.2}px rgba(0,0,0,0.45)` }}>
            {chars.map((ch, i) => {
              const s = spring({ frame: frame - 4 - i * stagger, fps, config: { damping: 14, mass: 0.6 } });
              return (
                <span key={i} style={{ display: "inline-block", opacity: Math.min(1, s * 1.4),
                                       transform: `translateY(${(1 - s) * size * 0.6}px)` }}>
                  {ch}
                </span>
              );
            })}
          </div>
          <div style={{ marginTop: size * 0.22, height: Math.max(4, size * 0.07), width: size * 2.4 * line,
                        background: accent, borderRadius: size }} />
          {subtitle ? (
            <div style={{ marginTop: size * 0.3, fontSize: fit(subtitle, W * 0.8, size * 0.36), color: "#ffffffd9",
                          letterSpacing: "0.08em", opacity: sub, transform: `translateY(${(1 - sub) * 12}px)` }}>
              {subtitle}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
