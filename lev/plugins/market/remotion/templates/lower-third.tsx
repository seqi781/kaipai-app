// Name strap (lower third), on a transparent background: an accent block slides in, the name and the role
// are revealed beside it, everything slides back out at the end. Lay it over the video as an overlay.
// Props: name, role?, color? (accent), side? ("left" | "right", default left)
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame } from "remotion";
import { colour, fit, FONT, Frame, str } from "./common";

export default function LowerThird(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const name = str(p.name, "Name");
  const role = str(p.role);
  const accent = colour(p.color, "#FFC93C");
  const right = str(p.side) === "right";
  const short = Math.min(W, H);
  const portrait = H > W;
  const nameSize = fit(name, W * 0.62, short * 0.065);
  const roleSize = fit(role, W * 0.62, nameSize * 0.55);
  const inP = spring({ frame, fps, config: { damping: 18, mass: 0.7 } });
  const textP = spring({ frame: frame - 6, fps, config: { damping: 200 }, durationInFrames: 16 });
  const outP = spring({ frame: frame - (total - 14), fps, config: { damping: 200 }, durationInFrames: 12 });
  const shown = inP - outP;
  const margin = short * 0.06;
  const bar = Math.max(6, nameSize * 0.14);
  return (
    <AbsoluteFill style={{ fontFamily: FONT }}>
      <div style={{ position: "absolute", bottom: portrait ? H * 0.24 : H * 0.12, [right ? "right" : "left"]: margin,
                    display: "flex", flexDirection: right ? "row-reverse" : "row", alignItems: "stretch",
                    transform: `translateX(${(right ? 1 : -1) * (1 - shown) * W * 0.15}px)`, opacity: Math.min(1, shown * 2) }}>
        <div style={{ width: bar, background: accent, borderRadius: bar, transform: `scaleY(${inP})` }} />
        <div style={{ overflow: "hidden", padding: `${nameSize * 0.18}px ${nameSize * 0.45}px`,
                      background: "rgba(10,10,14,0.72)", borderRadius: nameSize * 0.12,
                      [right ? "marginRight" : "marginLeft"]: bar * 0.8,
                      clipPath: `inset(0 ${right ? 0 : (1 - textP) * 100}% 0 ${right ? (1 - textP) * 100 : 0}%)`,
                      textAlign: right ? "right" : "left" }}>
          <div style={{ fontSize: nameSize, fontWeight: 800, color: "#fff", lineHeight: 1.2, whiteSpace: "nowrap" }}>{name}</div>
          {role ? (
            <div style={{ fontSize: roleSize, color: accent, marginTop: nameSize * 0.08, lineHeight: 1.25,
                          whiteSpace: "nowrap", letterSpacing: "0.04em" }}>{role}</div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
}
