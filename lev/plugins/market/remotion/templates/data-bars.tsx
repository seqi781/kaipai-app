// Data bars: a card whose bars grow one after another with counting values, a smooth line drawn across their tops
// and a big headline number counting up in the corner.
// Rewritten as a Remotion component from HyperFrames animated-bar-chart / data-chart (Copyright 2026 HeyGen, Inc.,
// Apache License 2.0, https://github.com/heygen-com/hyperframes), changed from the HTML/GSAP.
// Props: items [{label, value}] (up to 8), title?, subtitle?, headline? ("+42%", "¥12.8亿": its number counts up),
// unit?, highlight? (the label of the bar to stand out), theme?, color? (bars), background? (colour | "transparent")
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Background, cardShadow, Frame, look, str } from "./common";

const ip = (f: number, a: number, b: number, x: number, y: number, e: (t: number) => number = Easing.out(Easing.cubic)) =>
  interpolate(f, [a, b], [x, y], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });

type Item = { label: string; value: number };

function readItems(v: unknown): Item[] {
  const list = (Array.isArray(v) ? v : []).map((it) => {
    const o = (it && typeof it === "object" ? it : {}) as Record<string, unknown>;
    const value = typeof o.value === "number" ? o.value : parseFloat(str(o.value));
    return { label: str(o.label), value: Number.isFinite(value) ? Math.max(0, value) : 0 };
  });
  return (list.length ? list : [
    { label: "Jan", value: 42 }, { label: "Feb", value: 72 }, { label: "Mar", value: 56 },
    { label: "Apr", value: 88 }, { label: "May", value: 64 }, { label: "Jun", value: 95 },
  ]).slice(0, 8);
}

export default function DataBars(p: Frame & Record<string, unknown>) {
  const f = useCurrentFrame();
  const { __w: W, __h: H, __frames: N } = p;
  const t = look(p);
  const short = Math.min(W, H);
  const u = short / 1080;
  const items = readItems(p.items);
  const title = str(p.title);
  const subtitle = str(p.subtitle);
  const unit = str(p.unit);
  const headline = str(p.headline);
  const highlight = str(p.highlight);

  const cardW = Math.min(W * 0.9, 1500 * u);
  const cardH = Math.min(H * 0.86, W > H ? 880 * u : 1180 * u);
  const pad = 54 * u;
  const chartW = cardW - pad * 2;
  const headH = 190 * u;
  const labelH = 64 * u;
  const chartH = cardH - pad * 2 - headH - labelH;
  const max = Math.max(...items.map((i) => i.value), 1);
  const n = items.length;
  const gap = chartW / n;
  const barW = Math.min(gap * 0.62, 150 * u);
  const round = t.radius >= 0.02;

  const cardIn = ip(f, 0, N * 0.14, 0, 1);
  const barStart = N * 0.12, barSpan = N * 0.5;
  const each = (i: number) => {
    const a = barStart + (barSpan * i) / Math.max(n, 1) * 0.75;
    return ip(f, a, a + barSpan * 0.45, 0, 1, Easing.out(Easing.cubic));
  };

  // the headline ("+42%", "¥12.8亿"): its number counts up from 0
  const m = headline.match(/^([^0-9\-+.]*)([+\-]?[0-9][0-9,]*\.?[0-9]*)(.*)$/);
  let headShown = headline;
  if (m) {
    const raw = m[2].replace(/,/g, "");
    const target = parseFloat(raw);
    const dec = (raw.split(".")[1] || "").length;
    const v = target * ip(f, N * 0.12, N * 0.62, 0, 1);
    headShown = m[1] + (target > 0 && m[2].startsWith("+") ? "+" : "") + v.toFixed(dec) + m[3];
  }

  // the line along the tops of the bars, smooth
  const pts = items.map((it, i) => [gap * i + gap / 2, chartH - (it.value / max) * chartH * 0.92] as [number, number]);
  let d = "";
  pts.forEach((pt, i) => {
    if (i === 0) d = `M${pt[0]},${pt[1]}`;
    else {
      const q = pts[i - 1], cx = (q[0] + pt[0]) / 2;
      d += ` C${cx},${q[1]} ${cx},${pt[1]} ${pt[0]},${pt[1]}`;
    }
  });
  const lineP = ip(f, N * 0.3, N * 0.72, 0, 1, Easing.inOut(Easing.cubic));

  return (
    <AbsoluteFill style={{ fontFamily: t.font, alignItems: "center", justifyContent: "center" }}>
      <Background t={t} frame={f} total={N} short={short} />
      <div style={{
        width: cardW, height: cardH, borderRadius: short * t.radius, background: t.surface, padding: pad, boxSizing: "border-box",
        boxShadow: cardShadow(t, u), border: t.dark ? `${2 * u}px solid ${t.line}` : undefined,
        opacity: cardIn, transform: `translateY(${(1 - cardIn) * 40 * u}px)`, position: "relative",
      }}>
        <div style={{ height: headH, display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 20 * u }}>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ fontSize: 52 * u, fontWeight: t.weight, color: t.ink, lineHeight: 1.15, letterSpacing: -1 * u }}>{title}</div>
            {subtitle ? <div style={{ fontSize: 28 * u, color: t.dim, marginTop: 12 * u }}>{subtitle}</div> : null}
          </div>
          {headline ? (
            <div style={{ fontSize: 84 * u, fontWeight: 900, color: t.accent, lineHeight: 1, letterSpacing: -3 * u, whiteSpace: "nowrap" }}>{headShown}</div>
          ) : null}
        </div>
        <div style={{ position: "relative", width: chartW, height: chartH + labelH }}>
          {[0.25, 0.5, 0.75, 1].map((g) => (
            <div key={g} style={{ position: "absolute", left: 0, right: 0, top: chartH - chartH * 0.92 * g, height: 2 * u, background: t.line, opacity: 0.6 }} />
          ))}
          {items.map((it, i) => {
            const g = each(i);
            const h = (it.value / max) * chartH * 0.92 * g;
            const hi = highlight && it.label === highlight;
            const shown = it.value * g;
            const txt = (Number.isInteger(it.value) ? Math.round(shown) : shown.toFixed(1)).toString() + unit;
            return (
              <div key={i}>
                <div style={{
                  position: "absolute", left: gap * i + gap / 2 - barW / 2, top: chartH - h, width: barW, height: h,
                  borderRadius: round ? `${14 * u}px ${14 * u}px ${5 * u}px ${5 * u}px` : `${3 * u}px`,
                  background: hi ? t.accent2 : t.accent,
                }} />
                <div style={{
                  position: "absolute", left: gap * i, width: gap, top: chartH - h + 14 * u, textAlign: "center",
                  fontSize: 32 * u, fontWeight: 800, color: t.onAccent, opacity: ip(f, barStart, barStart + 8, 0, 1) * Math.min(1, g * 3), whiteSpace: "nowrap",
                }}>{txt}</div>
                <div style={{ position: "absolute", left: gap * i, width: gap, top: chartH + 16 * u, textAlign: "center", fontSize: 28 * u,
                              color: hi ? t.ink : t.dim, fontWeight: hi ? 700 : 400, whiteSpace: "nowrap" }}>{it.label}</div>
              </div>
            );
          })}
          <svg width={chartW} height={chartH} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <path d={d} fill="none" stroke={t.dim} strokeOpacity={0.7} strokeWidth={7 * u} strokeLinecap="round" pathLength={1}
              strokeDasharray={1} strokeDashoffset={1 - lineP} />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
}
