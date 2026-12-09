// Shared bits for Kaipai's built-in Remotion templates. Only fonts already on the computer (no downloads while
// rendering): the first Chinese-capable family found wins.
import React from "react";
import { AbsoluteFill } from "remotion";

export const FONT =
  '"Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "PingFang SC", "Hiragino Sans GB", ' +
  '"Microsoft YaHei", "WenQuanYi Micro Hei", "Helvetica Neue", Arial, sans-serif';

export type Frame = { __w: number; __h: number; __fps: number; __frames: number; __transparent?: boolean };

// rough width of a text in em: CJK characters are 1 em, everything else about 0.58 em
export function emWidth(text: string): number {
  let w = 0;
  for (const ch of text) w += /[⺀-鿿豈-﫿＀-￯　-〿]/.test(ch) ? 1 : 0.58;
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

// background: a colour, "transparent", or nothing (a dark gradient)
export const Background: React.FC<{ value: unknown; accent: string; frame: number; total: number }> = ({
  value, accent, frame, total,
}) => {
  const s = str(value).trim();
  if (s === "transparent") return null;
  if (s) return <AbsoluteFill style={{ background: colour(s, "#0E0E12") }} />;
  const x = 30 + (40 * frame) / Math.max(1, total);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at ${x}% 35%, ${accent}33 0%, #16161c 45%, #0b0b0e 100%)`,
      }}
    />
  );
};
