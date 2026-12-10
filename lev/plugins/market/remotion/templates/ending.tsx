// Ending card: the title settles in, the lines below it (credits, a call to action, an account name) come in
// one by one, and the picture fades to black at the very end.
// Props: title, lines? (list of short lines), theme?, color? (accent), background? (colour | "transparent")
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame } from "remotion";
import { Background, fit, Frame, look, str, titleInk } from "./common";

export default function Ending(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const t = look(p);
  const title = str(p.title, "Thanks for watching");
  const lines = (Array.isArray(p.lines) ? p.lines : p.lines ? [p.lines] : []).map((x) => str(x)).filter(Boolean).slice(0, 6);
  const short = Math.min(W, H);
  const size = fit(title, W * 0.8, short * 0.12);
  const lineSize = Math.min(size * 0.4, ...lines.map((l) => fit(l, W * 0.8, size * 0.4)));
  const s = spring({ frame, fps, config: { damping: 20, mass: 0.8 } });
  const fadeOut = interpolate(frame, [total - 18, total - 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ fontFamily: t.font, background: t.transparent ? undefined : "#000" }}>
      <AbsoluteFill style={{ opacity: fadeOut }}>
        <Background t={t} frame={frame} total={total} short={short} />
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
          <div style={{ ...titleInk(t, size), fontSize: size, fontWeight: t.weight, whiteSpace: "pre", opacity: s,
                        transform: `scale(${1.25 - 0.25 * s})`, letterSpacing: `${(1 - s) * 0.3}em` }}>{title}</div>
          <div style={{ width: size * 0.9 * s, height: Math.max(3, size * 0.05), background: t.accent,
                        margin: `${size * 0.28}px 0 ${size * 0.22}px`, borderRadius: t.radius >= 0.02 ? size : 0 }} />
          {lines.map((l, i) => {
            const k = spring({ frame: frame - 14 - i * 6, fps, config: { damping: 200 }, durationInFrames: 14 });
            return (
              <div key={i} style={{ fontSize: lineSize, color: t.text.dim, textShadow: t.text.shadow(lineSize),
                                    lineHeight: 1.6, whiteSpace: "pre", opacity: k,
                                    transform: `translateY(${(1 - k) * lineSize}px)` }}>{l}</div>
            );
          })}
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
