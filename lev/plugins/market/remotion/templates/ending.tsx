// Ending card: the title settles in, the lines below it (credits, a call to action, an account name) come in
// one by one, and the picture fades to black at the very end.
// Props: title, lines? (list of short lines), color? (accent), background? (colour | "transparent"; default a dark gradient)
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame } from "remotion";
import { Background, colour, fit, FONT, Frame, str } from "./common";

export default function Ending(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const title = str(p.title, "Thanks for watching");
  const lines = (Array.isArray(p.lines) ? p.lines : p.lines ? [p.lines] : []).map((x) => str(x)).filter(Boolean).slice(0, 6);
  const accent = colour(p.color, "#FFC93C");
  const short = Math.min(W, H);
  const size = fit(title, W * 0.8, short * 0.12);
  const lineSize = Math.min(size * 0.4, ...lines.map((l) => fit(l, W * 0.8, size * 0.4)));
  const t = spring({ frame, fps, config: { damping: 20, mass: 0.8 } });
  const fadeOut = interpolate(frame, [total - 18, total - 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ fontFamily: FONT, background: p.__transparent ? undefined : "#000" }}>
      <AbsoluteFill style={{ opacity: fadeOut }}>
        <Background value={p.background} accent={accent} frame={frame} total={total} />
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
          <div style={{ fontSize: size, fontWeight: 800, color: "#fff", whiteSpace: "pre", opacity: t,
                        transform: `scale(${1.25 - 0.25 * t})`, letterSpacing: `${(1 - t) * 0.3}em` }}>{title}</div>
          <div style={{ width: size * 0.9 * t, height: Math.max(3, size * 0.05), background: accent,
                        margin: `${size * 0.28}px 0 ${size * 0.22}px`, borderRadius: size }} />
          {lines.map((l, i) => {
            const s = spring({ frame: frame - 14 - i * 6, fps, config: { damping: 200 }, durationInFrames: 14 });
            return (
              <div key={i} style={{ fontSize: lineSize, color: "#ffffffcc", lineHeight: 1.6, whiteSpace: "pre",
                                    opacity: s, transform: `translateY(${(1 - s) * lineSize}px)` }}>{l}</div>
            );
          })}
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
