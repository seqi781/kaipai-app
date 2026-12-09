// 3D title text: the text extruded in a material (gold, silver, glass, neon …) with a light sweeping across it.
// Props: text ("\n" starts another line, up to 3), subtitle?, material?, color?, motion?, background?,
// font? ("sans" | "serif"), depth? (thickness in em, default 0.28).
// The outlines come from a font on this computer: render.mjs fills in __glyphs for components that mention it.
import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { SVGLoader } from "three/addons/loaders/SVGLoader.js";
import { colour, fit, FONT, Frame, str } from "./common";
import {
  accentOf, boxOf, Caption, fitScale, materials, MATERIALS, MOTIONS, num, pick, pose, Stage3D, stagger, view,
} from "./common3d";

type Glyph = { d: string; a: number };
const LINE = 1.25; // line height, em

function glyphGeometry(d: string, depth: number): THREE.ExtrudeGeometry | null {
  if (!d) return null;
  const data = new SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${d}"/></svg>`);
  const shapes = data.paths.flatMap((path) => SVGLoader.createShapes(path));
  if (!shapes.length) return null;
  return new THREE.ExtrudeGeometry(shapes, {
    depth, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.012, bevelSegments: 2, curveSegments: 6,
  });
}

export default function Text3D(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const text = str(p.text, "Kaipai").replace(/\r/g, "").trim() || "Kaipai";
  const lines = text.split("\n").map((l) => l.trim()).filter(Boolean).slice(0, 3);
  const glyphs = (p.__glyphs || {}) as Record<string, Glyph>;
  const font = (p.__font || {}) as { name?: string };
  const missing = Array.from(new Set(Array.from(lines.join("")).filter((ch) => !glyphs[ch])));
  if (missing.length) {
    throw new Error(`3D text: the font ${font.name || ""} has no outline for ${missing.join(" ")}; `
                    + "leave these characters out (emoji can't be made 3D).");
  }
  const kind = pick(p.material, MATERIALS, "gold");
  const motion = pick(p.motion, MOTIONS, "swing");
  const tint = colour(p.color, "") || null;
  const accent = accentOf(kind, tint);
  const depth = num(p.depth, 0.05, 1, 0.28);

  // extra space between characters (em): off-centre characters show a side in perspective, which needs room
  const track = 0.04 + 0.25 * depth;
  const layout = useMemo(() => {
    const items: { geometry: THREE.ExtrudeGeometry; x: number; y: number }[] = [];
    const made = new Map<string, THREE.ExtrudeGeometry | null>();
    lines.forEach((line, li) => {
      const chars = Array.from(line);
      let x = -(chars.reduce((w, ch) => w + glyphs[ch].a, 0) + track * (chars.length - 1)) / 2;
      for (const ch of chars) {
        if (!made.has(ch)) made.set(ch, glyphGeometry(glyphs[ch].d, depth));
        const geometry = made.get(ch);
        if (geometry) items.push({ geometry, x, y: -li * LINE });
        x += glyphs[ch].a + track;
      }
    });
    return { items, box: boxOf(items) };
  }, [text, depth]); // eslint-disable-line react-hooks/exhaustive-deps

  const mats = useMemo(() => materials(kind, tint), [kind, tint]);
  const size = layout.box.getSize(new THREE.Vector3());
  const center = layout.box.getCenter(new THREE.Vector3());
  const k = fitScale(size.x, size.y, W, H, 0.84, lines.length > 1 ? 0.42 : 0.3);
  const ps = pose(motion, frame, fps, total);
  const { vh } = view(W, H);
  const n = layout.items.length;

  const subtitle = str(p.subtitle).trim();
  const short = Math.min(W, H);
  const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const subIn = interpolate(frame, [Math.round(total * 0.35), Math.round(total * 0.35) + 14], [0, 1], clamp);
  const out = p.__transparent ? interpolate(frame, [total - 10, total - 1], [1, 0], clamp) : 1;
  return (
    <AbsoluteFill>
      <Stage3D p={p} accent={accent} glow={kind === "neon" ? accent : null}>
        <group position={[0, ps.py * vh, ps.pz]} rotation={[ps.rx, ps.ry, 0]} scale={k * ps.s}>
          <group position={[-center.x, -center.y, -center.z]}>
            {layout.items.map((it, i) => {
              const [dy, rx] = motion === "rise" ? stagger(frame, fps, i, n, size.y) : [0, 0];
              return <mesh key={i} geometry={it.geometry} material={mats} position={[it.x, it.y + dy, 0]} rotation={[rx, 0, 0]} />;
            })}
          </group>
        </group>
      </Stage3D>
      {subtitle ? (
        <Caption text={subtitle} top={H / 2 + ((size.y * k) / vh) * H * 0.5 + short * 0.05}
                 size={fit(subtitle, W * 0.8, short * 0.055)} font={FONT} opacity={subIn * out} />
      ) : null}
    </AbsoluteFill>
  );
}
