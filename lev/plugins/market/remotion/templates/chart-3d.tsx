// 3D chart: bars that grow one after another, or a donut whose pieces fly in one after another, turning slowly under
// studio light while the values count up. Labels and values are flat text next to the 3D shapes, so they always
// read clearly. Title and subtitle above it.
// Props: items [{label, value}] (bars: up to 10, donut: up to 8), kind? (bars | donut), title?, subtitle?, unit?,
// color?, highlight? (the label of the item to stand out), background?
import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { emWidth, Frame, look, str } from "./common";
import { Heading, headingLayout, matrixOf, pick, project, Stage3D, view } from "./common3d";

const PALETTE = ["#4C8DFF", "#3DDC97", "#FF6B6B", "#A78BFA", "#FF9F43", "#2EC4D6", "#F472B6", "#94A3B8"];
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// bars
const BAR = 0.62; // width and depth
const STEP = 1; // from one bar to the next
const TALL = 3; // the highest bar
// donut
const OUTER = 2;
const INNER = 1.15;
const THICK = 0.5;

type Item = { label: string; value: number };

function readItems(v: unknown, max: number): Item[] {
  if (!Array.isArray(v) || !v.length) throw new Error('chart-3d needs "items": [{"label": "…", "value": 12}, …].');
  if (v.length > max) throw new Error(`chart-3d: at most ${max} items for this kind of chart.`);
  const list = v.map((it, i) => {
    const o = (it && typeof it === "object" ? it : {}) as Record<string, unknown>;
    const value = typeof o.value === "number" ? o.value : parseFloat(str(o.value));
    if (!Number.isFinite(value) || value < 0) throw new Error(`chart-3d: items[${i}].value must be a number, 0 or more.`);
    return { label: str(o.label).trim(), value };
  });
  if (!list.some((it) => it.value > 0)) throw new Error("chart-3d: every value is 0.");
  return list;
}

function format(v: number, decimals: number): string {
  const [whole, part] = v.toFixed(decimals).split(".");
  return whole.replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (part ? "." + part : "");
}

function glossy(c: string, lit: boolean): THREE.Material {
  return new THREE.MeshPhysicalMaterial({
    color: c, roughness: 0.3, metalness: 0.05, clearcoat: 0.7, clearcoatRoughness: 0.15,
    emissive: lit ? c : "#000000", emissiveIntensity: lit ? 0.3 : 0,
  });
}

// one piece of the donut, from angle a0 down to a1 (clockwise), with a small gap on each side
function piece(a0: number, a1: number): THREE.ExtrudeGeometry {
  const gap = Math.min(0.02, (a0 - a1) / 4);
  const s = new THREE.Shape();
  s.absarc(0, 0, OUTER, a0 - gap, a1 + gap, true);
  s.absarc(0, 0, INNER, a1 + gap, a0 - gap, false);
  return new THREE.ExtrudeGeometry(s, {
    depth: THICK, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.03, bevelSegments: 2,
    curveSegments: Math.max(6, Math.ceil(((a0 - a1) / (2 * Math.PI)) * 96)),
  });
}

// a flat label at a point of the chart: lines [name, value]; size: font size of a one-line label (pixels)
type Label = { key: string; x: number; y: number; lines: [string, string]; align: "left" | "center" | "right";
               anchor: "above" | "below" | "middle"; opacity: number; size?: number };

export default function Chart3D(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const kind = pick(p.kind, ["bars", "donut"], "bars");
  const list = readItems(p.items, kind === "donut" ? 8 : 10);
  const unit = str(p.unit).trim();
  const t = look(p);
  const base = t.accent;
  const HIGHLIGHT = t.accent2;
  const hl = str(p.highlight).trim();
  const hi = hl ? list.findIndex((it) => it.label === hl) : -1;
  const title = str(p.title).trim();
  const subtitle = str(p.subtitle).trim();
  const decimals = Math.min(2, Math.max(0, ...list.map((it) => (String(it.value).split(".")[1] || "").length)));
  const sum = list.reduce((a, it) => a + it.value, 0);
  const vmax = Math.max(...list.map((it) => it.value));
  const n = list.length;

  // the 3D pieces, made once
  const shapes = useMemo(() => {
    if (kind === "bars") {
      return list.map((it, i) => {
        const h = Math.max(0.02, (it.value / vmax) * TALL);
        const g = new RoundedBoxGeometry(BAR, h, BAR, 4, Math.min(0.06, h * 0.45));
        g.translate(0, h / 2, 0); // stands on y = 0, grows upwards when scaled
        return { geometry: g, material: glossy(i === hi ? HIGHLIGHT : base, i === hi), h, a0: 0, a1: 0 };
      });
    }
    let acc = 0;
    return list.map((it, i) => {
      const a0 = Math.PI / 2 - (acc / sum) * 2 * Math.PI;
      acc += it.value;
      const a1 = Math.PI / 2 - (acc / sum) * 2 * Math.PI;
      const c = i === hi ? HIGHLIGHT : i === 0 ? base : PALETTE[i % PALETTE.length];
      return { geometry: it.value > 0 ? piece(a0, a1) : null, material: glossy(c, i === hi), h: 0, a0, a1 };
    });
  }, [kind, JSON.stringify(list), hi, base, HIGHLIGHT]); // eslint-disable-line react-hooks/exhaustive-deps
  const floor = useMemo(() => new THREE.MeshPhysicalMaterial({
    color: "#1b1d24", roughness: 0.45, metalness: 0.2, clearcoat: 0.6, clearcoatRoughness: 0.2,
  }), []);

  const { vw, vh } = view(W, H);
  const short = Math.min(W, H);
  const head = headingLayout(title, subtitle, W, H);
  const topPx = head.bottom ? head.bottom + short * 0.05 : H * 0.1;
  const yTop = (0.5 - topPx / H) * vh;
  const yBottom = (0.5 - 0.9) * vh;
  const free = yTop - yBottom;
  const mid = (yTop + yBottom) / 2;
  const out = p.__transparent ? interpolate(frame, [total - 10, total - 1], [1, 0], clamp) : 1;
  const textIn = interpolate(frame, [4, 18], [0, 1], clamp) * out;
  const grow = (i: number, step: number) => spring({ frame: frame - 6 - i * step, fps, config: { damping: 14, mass: 0.8 } });
  const valueText = (v: number, i: number) => {
    if (kind === "donut" && !unit) return format((v / sum) * 100, (list[i].value / sum) * 100 < 10 ? 1 : 0) + "%";
    return format(v, decimals) + unit;
  };

  const labels: Label[] = [];
  let scene: React.ReactNode;
  if (kind === "bars") {
    const width = (n - 1) * STEP + BAR;
    const k = Math.min((vw * 0.84) / (width + 0.9), (free * 0.62) / (TALL + 0.6));
    const rx = 0.3;
    const ry = interpolate(frame, [0, Math.max(1, total)], [-0.38, -0.2]);
    const pos: [number, number, number] = [0, mid - TALL * k * 0.42, 0];
    const m = matrixOf(pos, [rx, ry, 0], k);
    const x = (i: number) => (i - (n - 1) / 2) * STEP;
    const gs = list.map((_, i) => grow(i, Math.min(4, 24 / n)));
    // the space between two bars on screen decides how big their labels can be
    const gapPx = n > 1 ? Math.abs(project(W, H, m, x(1), 0, 0)[0] - project(W, H, m, x(0), 0, 0)[0]) : W * 0.3;
    const longest = (texts: string[]) => Math.max(1, ...texts.map(emWidth));
    const catSize = Math.min(short * 0.032, (gapPx * 0.92) / longest(list.map((it) => it.label)));
    const valSize = Math.min(short * 0.036, (gapPx * 0.92) / longest(list.map((it, i) => valueText(it.value, i))));
    list.forEach((it, i) => {
      const g = Math.min(1, gs[i]);
      const [vx, vy] = project(W, H, m, x(i), shapes[i].h * Math.max(0, gs[i]) + 0.15, 0);
      labels.push({ key: `v${i}`, x: vx, y: vy, lines: ["", valueText(it.value * Math.max(0, g), i)], align: "center",
                    anchor: "above", opacity: interpolate(gs[i], [0.15, 0.6], [0, 1], clamp) * out, size: valSize });
      if (it.label) {
        const [cx, cy] = project(W, H, m, x(i), 0, BAR / 2 + 0.3);
        labels.push({ key: `c${i}`, x: cx, y: cy, lines: [it.label, ""], align: "center", anchor: "below", opacity: textIn,
                      size: catSize });
      }
    });
    scene = (
      <group position={pos} rotation={[rx, ry, 0]} scale={k}>
        <mesh position={[0, -0.03, 0]} material={floor}>
          <boxGeometry args={[width + 0.9, 0.06, BAR + 0.9]} />
        </mesh>
        {shapes.map((s, i) => (
          <mesh key={i} geometry={s.geometry} material={s.material} position={[x(i), 0, 0]}
                scale={[1, Math.max(0.001, gs[i]), 1]} />
        ))}
      </group>
    );
  } else {
    const k = Math.min((vw * 0.6) / (2 * OUTER + 1.4), (free * 0.72) / 3.8);
    const rx = -0.95;
    const rz = interpolate(frame, [0, Math.max(1, total)], [0.25, -0.25]);
    const pos: [number, number, number] = [0, mid, 0];
    const m = matrixOf(pos, [rx, 0, 0], k).multiply(matrixOf([0, 0, 0], [0, 0, rz]));
    const [cx] = project(W, H, m, 0, 0, 0);
    const gs = list.map((_, i) => grow(i, Math.min(5, 30 / n)));
    const parts: React.ReactNode[] = [];
    shapes.forEach((s, i) => {
      if (!s.geometry) return;
      const a = (s.a0 + s.a1) / 2;
      const pull = i === hi ? 0.24 : 0;
      const g = gs[i];
      const ox = Math.cos(a) * pull;
      const oy = Math.sin(a) * pull;
      parts.push(
        <mesh key={i} geometry={s.geometry} material={s.material} scale={Math.max(0.001, g)}
              position={[ox, oy, (1 - g) * 0.8 + (i === hi ? 0.12 : 0)]} />,
      );
      const [lx, ly] = project(W, H, m, ox + Math.cos(a) * (OUTER + 0.55), oy + Math.sin(a) * (OUTER + 0.55), THICK / 2);
      const align = Math.abs(lx - cx) < W * 0.05 ? "center" : lx < cx ? "right" : "left";
      labels.push({ key: `d${i}`, x: lx, y: ly, lines: [list[i].label, valueText(list[i].value * Math.min(1, Math.max(0, g)), i)],
                    align, anchor: "middle", opacity: interpolate(g, [0.3, 0.8], [0, 1], clamp) * out });
    });
    scene = (
      <group position={pos} rotation={[rx, 0, 0]} scale={k}>
        <group rotation={[0, 0, rz]}>{parts}</group>
      </group>
    );
  }

  const nameSize = short * 0.03; // donut labels
  const numSize = short * 0.038;
  return (
    <AbsoluteFill>
      <Stage3D p={p} accent={hi >= 0 ? HIGHLIGHT : base}>
        {scene}
      </Stage3D>
      <AbsoluteFill style={{ fontFamily: t.font, color: t.text.ink, pointerEvents: "none" }}>
        {labels.map((l) => {
          const tx = l.align === "center" ? "-50%" : l.align === "right" ? "-100%" : "0%";
          const ty = l.anchor === "above" ? "-100%" : l.anchor === "below" ? "0%" : "-50%";
          return (
            <div key={l.key} style={{
              position: "absolute", left: l.x, top: l.y, transform: `translate(${tx}, ${ty})`, opacity: l.opacity,
              textAlign: l.align, whiteSpace: "pre", textShadow: t.text.shadow(numSize), lineHeight: 1.25,
            }}>
              {l.lines[0] ? <div style={{ fontSize: l.size ?? nameSize, color: t.text.dim }}>{l.lines[0]}</div> : null}
              {l.lines[1] ? <div style={{ fontSize: l.size ?? numSize, fontWeight: 700 }}>{l.lines[1]}</div> : null}
            </div>
          );
        })}
      </AbsoluteFill>
      <Heading title={title} subtitle={subtitle} W={W} H={H} frame={frame} opacity={out} t={t} />
    </AbsoluteFill>
  );
}
