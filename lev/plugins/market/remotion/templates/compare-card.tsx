// Compare card: two sides side by side. The left panel is muted, the right one is wiped in vivid, the points come
// in row by row, a VS badge pops between them and a verdict bar rises at the end.
// Rewritten as a Remotion component from HyperFrames comparison-split (Copyright 2026 HeyGen, Inc., Apache License
// 2.0, https://github.com/heygen-com/hyperframes), changed from the HTML/GSAP.
// Props: left / right {label, points (up to 4)}, title?, verdict? (shown as given, e.g. "结论：相机更适合"),
// theme?, color? (the right side and the verdict), background? (colour | "transparent")
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Background, cardShadow, fit, Frame, look, mix, str, titleInk } from "./common";

const ip = (f: number, a: number, b: number, x: number, y: number, e: (t: number) => number = Easing.out(Easing.cubic)) =>
  interpolate(f, [a, b], [x, y], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });

function side(v: unknown, label: string, points: string[]): { label: string; points: string[] } {
  const o = (v && typeof v === "object" ? v : {}) as Record<string, unknown>;
  const given = Array.isArray(o.points) ? o.points.map((x) => str(x)).filter(Boolean) : [];
  return { label: str(o.label, label), points: (given.length ? given : points).slice(0, 4) };
}

export default function CompareCard(p: Frame & Record<string, unknown>) {
  const f = useCurrentFrame();
  const { __w: W, __h: H, __frames: N } = p;
  const t = look(p);
  const short = Math.min(W, H);
  const u = short / 1080;
  const portrait = H > W;
  const title = str(p.title);
  const left = side(p.left, "A", ["Cheaper", "Quicker to learn"]);
  const right = side(p.right, "B", ["Better results", "Grows with you"]);
  const verdict = str(p.verdict);
  const rows = Math.max(left.points.length, right.points.length, 1);

  const titleH = title ? 120 * u : 0;
  const verdictH = verdict ? 186 * u : 0;
  const rowH = Math.min(140 * u, (H * 0.88 - titleH - verdictH - 220 * u) / rows);
  const panelH = 190 * u + rows * rowH + 20 * u;
  const totalH = titleH + panelH + verdictH;
  const startY = (H - totalH) / 2;
  const top = startY + titleH;
  const bottom = top + panelH;
  const gapC = 10 * u;
  const panelW = (W * (portrait ? 0.92 : 0.84) - gapC) / 2;
  const x0 = (W - (panelW * 2 + gapC)) / 2;
  const radius = short * t.radius * 0.9;

  const inP = ip(f, 0, N * 0.12, 0, 1);
  const wipe = ip(f, N * 0.1, N * 0.3, 0, 1, Easing.inOut(Easing.cubic)); // the right panel is uncovered
  const fsLabel = Math.min(54 * u, panelW / 5.2);
  const fsPoint = Math.min(44 * u, panelW / 6.6);
  const pointStart = N * 0.3, pointSpan = N * 0.3;
  const vP = ip(f, N * 0.7, N * 0.84, 0, 1);

  const panel = (isR: boolean) => {
    const data = isR ? right : left;
    const col = isR ? t.accent : t.dim;
    return (
      <div style={{
        position: "absolute", left: x0 + (isR ? panelW + gapC : 0), top, width: panelW, height: panelH,
        borderRadius: radius, boxSizing: "border-box", padding: 36 * u, overflow: "hidden",
        background: isR ? `linear-gradient(180deg, ${mix(t.accent, 16, t.surface)}, ${t.surface})` : t.surface2,
        border: `${2 * u}px solid ${isR ? t.accent : t.line}`,
        boxShadow: isR ? cardShadow(t, u) : undefined,
        opacity: isR ? wipe : inP,
        clipPath: isR ? `inset(0 ${(1 - wipe) * 100}% 0 0)` : undefined,
      }}>
        <div style={{ fontSize: fsLabel, fontWeight: t.weight, color: isR ? t.ink : t.dim, letterSpacing: 1 * u, textAlign: "center",
                      paddingBottom: 24 * u, borderBottom: `${3 * u}px solid ${mix(col, 35)}` }}>{data.label}</div>
        <div style={{ marginTop: 20 * u }}>
          {data.points.map((text, i) => {
            const a = pointStart + (pointSpan * i) / rows + (isR ? N * 0.04 : 0);
            const pp = ip(f, a, a + N * 0.1, 0, 1);
            return (
              <div key={i} style={{ height: rowH, display: "flex", alignItems: "center", justifyContent: "center", gap: 14 * u,
                                    opacity: pp, transform: `translateY(${(1 - pp) * 24 * u}px)` }}>
                <div style={{ width: 14 * u, height: 14 * u, borderRadius: t.radius >= 0.02 ? 14 * u : 2 * u, background: col, flex: "none" }} />
                <div style={{ fontSize: fsPoint, fontWeight: 700, color: isR ? t.ink : t.dim, textAlign: "center" }}>{text}</div>
              </div>
            );
          })}
        </div>
      </div>
    );
  };

  const divX = x0 + panelW + gapC / 2;
  return (
    <AbsoluteFill style={{ fontFamily: t.font }}>
      <Background t={t} frame={f} total={N} short={short} />
      {title ? (
        <div style={{ ...titleInk(t, 66 * u), position: "absolute", top: startY, left: 0, right: 0, textAlign: "center", fontSize: 66 * u,
                      fontWeight: t.weight, opacity: inP, transform: `translateY(${(1 - inP) * -30 * u}px)` }}>{title}</div>
      ) : null}
      {panel(false)}
      {panel(true)}
      <div style={{
        position: "absolute", left: divX - 44 * u, top: top + panelH / 2 - 44 * u, width: 88 * u, height: 88 * u,
        borderRadius: t.radius >= 0.02 ? 88 * u : 6 * u, background: t.ink, color: t.surface, fontSize: 38 * u, fontWeight: 900,
        display: "flex", alignItems: "center", justifyContent: "center", boxShadow: cardShadow(t, u * 0.5),
        transform: `scale(${ip(f, N * 0.22, N * 0.34, 0, 1, Easing.out(Easing.back(2)))})`,
      }}>VS</div>
      {verdict ? (
        <div style={{
          position: "absolute", left: x0, width: panelW * 2 + gapC, top: bottom + 36 * u, height: 150 * u, borderRadius: radius,
          background: t.accent, display: "flex", alignItems: "center", justifyContent: "center", padding: `0 ${30 * u}px`, boxSizing: "border-box",
          opacity: vP, transform: `translateY(${(1 - vP) * 60 * u}px)`,
        }}>
          <div style={{ fontSize: fit(verdict, panelW * 2 - 60 * u, 56 * u), fontWeight: t.weight, color: t.onAccent,
                        textAlign: "center", whiteSpace: "nowrap" }}>{verdict}</div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
}
