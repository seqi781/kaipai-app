// Shared bits for Kaipai's built-in Remotion templates. Only fonts already on the computer (no downloads while
// rendering): the first Chinese-capable family found wins.
// Themes (../themes.json): render.mjs hands every component the theme named in props.theme as __theme; look() adds
// this motion's own overrides (color, background) and how text drawn straight onto the video should look.
import React from "react";
import { AbsoluteFill } from "remotion";

export const FONT =
  '"Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "PingFang SC", "Hiragino Sans GB", ' +
  '"Microsoft YaHei", "WenQuanYi Micro Hei", "Helvetica Neue", Arial, sans-serif';

export type Theme = {
  name: string; dark: boolean;
  bg: string; pattern: string; // the backdrop: glow | dots | soft | paper
  surface: string; surface2: string; line: string; // cards, muted panels, hairlines
  ink: string; dim: string; // text, secondary text
  accent: string; accent2: string; onAccent: string; // accent, second accent (highlights), text on an accent fill
  font: string; mono: string; weight: number; // titles' font family and weight; small labels
  fill: string; // big titles: "" = solid ink, or a CSS gradient (e.g. metal)
  radius: number; // corner radius of cards, as a fraction of the frame's short side
  shadow: string; // colour of card shadows
};

export type Frame = {
  __w: number; __h: number; __fps: number; __frames: number; __transparent?: boolean; __theme?: Theme;
};

export type Look = Theme & {
  transparent: boolean; // laid over the video: nothing behind it
  backdrop: string | null; // a plain background colour from the props, instead of the theme's backdrop
  // text straight on the background: the theme's colours; over the video white with a shadow
  text: { ink: string; dim: string; fill: string; shadow: (size: number) => string };
};

// rough width of a text in em: CJK characters are 1 em, everything else about 0.58 em
export function emWidth(text: string): number {
  let w = 0;
  for (const ch of text) w += /[⺀-鿿豈-﫿＀-￯　-〿]/.test(ch) ? 1 : 0.58;
  return w;
}

// the biggest font size (px) up to `max` at which the text fits in `width` px on one line
export function fit(text: string, width: number, max: number): number {
  const w = emWidth(text);
  return Math.max(12, Math.min(max, w ? width / w : max));
}

export function str(v: unknown, fallback = ""): string {
  return typeof v === "string" ? v : v == null ? fallback : String(v);
}

export function colour(v: unknown, fallback: string): string {
  const s = str(v).trim();
  return /^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$/.test(s) || /^(rgb|hsl)a?\(/.test(s) ? s : fallback;
}

// colour c at pct % over `over` (default nothing): tints and glows that work with any CSS colour
export function mix(c: string, pct: number, over = "transparent"): string {
  return `color-mix(in srgb, ${c} ${pct}%, ${over})`;
}

function isLight(c: string): boolean {
  const m = /^#([0-9a-f]{3}|[0-9a-f]{6})/i.exec(c);
  if (!m) return false;
  const h = m[1].length === 3 ? m[1].split("").map((x) => x + x).join("") : m[1];
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.55;
}

const shadowOf = (blur: number, c: string) => (size: number) => `0 ${size * 0.04}px ${size * blur}px ${c}`;

// the theme with this motion's overrides: color -> accent, background -> a plain colour or "transparent"
export function look(p: Frame & Record<string, unknown>): Look {
  const th = p.__theme;
  if (!th) throw new Error("No theme was given (render.mjs passes it as __theme).");
  const bg = str(p.background).trim();
  const transparent = !!p.__transparent || bg === "transparent";
  const backdrop = !transparent && bg ? colour(bg, th.bg) : null;
  const accent = colour(p.color, "");
  let t: Theme = accent ? { ...th, accent, onAccent: isLight(accent) ? "#111827" : "#FFFFFF" } : { ...th };
  if (backdrop && backdrop.startsWith("#") && isLight(backdrop) === t.dark) {
    // a plain background of the other kind (a light one in a dark theme …): text in colours that read on it
    t = t.dark ? { ...t, dark: false, ink: "#111827", dim: "#4B5563", fill: "" }
               : { ...t, dark: true, ink: "#F5F7FA", dim: "rgba(245,247,250,0.72)" };
  }
  const text = transparent
    ? { ink: "#FFFFFF", dim: "rgba(255,255,255,0.86)", fill: t.dark ? t.fill : "", shadow: shadowOf(0.25, "rgba(0,0,0,0.6)") }
    : { ink: t.ink, dim: t.dim, fill: t.fill, shadow: t.dark ? shadowOf(0.2, "rgba(0,0,0,0.45)") : () => "none" };
  return { ...t, transparent, backdrop, text };
}

// a big title straight on the background: solid ink with the theme's shadow, or the theme's fill (e.g. metal)
export function titleInk(t: Look, size: number): React.CSSProperties {
  const s = t.text.shadow(size);
  if (t.text.fill) {
    return { backgroundImage: t.text.fill, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent",
             WebkitTextFillColor: "transparent", filter: s === "none" ? undefined : `drop-shadow(${s})` };
  }
  return { color: t.text.ink, textShadow: s };
}

// the shadow under a card (u: the frame's short side / 1080)
export function cardShadow(t: Look, u: number): string {
  return `0 ${28 * u}px ${80 * u}px ${t.shadow}`;
}

const GRAIN = `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='256' height='256'>` +
  `<filter id='g'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/>` +
  `<feColorMatrix values='0 0 0 0 0.3  0 0 0 0 0.22  0 0 0 0 0.14  0 0 0 0.6 0'/></filter>` +
  `<rect width='256' height='256' filter='url(%23g)'/></svg>")`;

// the theme's backdrop (or the plain colour from the props; nothing over the video unless `force`)
export const Background: React.FC<{ t: Look; frame: number; total: number; short: number; force?: boolean }> = ({
  t, frame, total, short, force,
}) => {
  if (t.transparent && !force) return null;
  if (t.backdrop) return <AbsoluteFill style={{ background: t.backdrop }} />;
  const k = frame / Math.max(1, total);
  const u = short / 1080;
  if (t.pattern === "dots") {
    const mask = "radial-gradient(ellipse 70% 55% at 50% 50%, transparent 0%, rgba(0,0,0,0.35) 55%, #000 100%)";
    return (
      <AbsoluteFill style={{ background: t.bg }}>
        <AbsoluteFill style={{
          backgroundImage: `radial-gradient(circle, ${mix(t.ink, 55)} 0 ${2.2 * u}px, transparent ${2.8 * u}px)`,
          backgroundSize: `${34 * u}px ${34 * u}px`, backgroundPosition: "center", WebkitMaskImage: mask, maskImage: mask,
          opacity: 0.8,
        }} />
        <AbsoluteFill style={{
          background: `radial-gradient(ellipse 60% 40% at 50% 52%, ${mix(t.accent, 10 + 4 * Math.sin(frame / 9))}, transparent 70%)`,
        }} />
      </AbsoluteFill>
    );
  }
  if (t.pattern === "soft") {
    return (
      <AbsoluteFill style={{
        background: `radial-gradient(circle at 85% 100%, ${mix(t.accent, 9)}, transparent 45%), ` +
                    `radial-gradient(ellipse 90% 70% at ${40 + 20 * k}% 0%, ${t.surface} 0%, ${t.bg} 75%)`,
      }} />
    );
  }
  if (t.pattern === "paper") {
    return (
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 85% 75% at 50% 45%, ${t.surface} 0%, ${t.bg} 60%, ${t.surface2} 100%)` }}>
        <AbsoluteFill style={{ backgroundImage: GRAIN, backgroundSize: `${256 * u}px ${256 * u}px`, opacity: 0.16,
                               mixBlendMode: "multiply" }} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{
      background: `radial-gradient(circle at ${30 + 40 * k}% 35%, ${mix(t.accent, 20)} 0%, ${t.surface} 45%, ${t.bg} 100%)`,
    }} />
  );
};
