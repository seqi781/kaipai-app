// 3D logo: the user's logo given depth and lit, turning into view. An SVG is extruded shape by shape (in its own
// colours, or in a material); a PNG / JPG / WebP is cut out along its transparency and stacked into a solid piece
// (a picture without transparency becomes a thick plaque).
// Props: logo ("media/….svg|png|jpg|webp"; render.mjs passes it as a data: URL), material? ("original" or a 3D
// material), color?, motion?, text? (a caption under it), background?, depth? (fraction of the logo's size).
import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { colour, fit, Frame, look, str } from "./common";
import {
  accentOf, boxOf, Caption, fitScale, lightness, materials, MATERIALS, MOTIONS, num, pick, pose, shade, Stage3D,
  stagger, svgParts, svgSize, usePicture, view,
} from "./common3d";

const LAYERS = 28; // slices a picture logo is stacked from

function dataText(url: string): string {
  const bin = atob(url.slice(url.indexOf(",") + 1));
  return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
}

export default function Logo3D(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const url = str(p.logo);
  if (!url.startsWith("data:image/")) {
    throw new Error('logo-3d needs "logo": a picture in media/ (e.g. "media/logo.svg" or "media/logo.png").');
  }
  const isSvg = url.startsWith("data:image/svg");
  const kind = pick(p.material, ["original", ...MATERIALS], "original");
  const motion = pick(p.motion, MOTIONS, "swing");
  const tint = colour(p.color, "") || null;
  const accent = accentOf(kind === "original" ? "gold" : kind, tint);
  const pic = usePicture(isSvg ? null : url);

  const svg = useMemo(() => {
    if (!isSvg) return null;
    const text = dataText(url);
    const size = svgSize(text);
    if (!size) throw new Error("The SVG logo has no filled shapes (only lines?); use a PNG, or an SVG with filled shapes.");
    const parts = svgParts(text, size * num(p.depth, 0.02, 0.5, 0.12), size * 0.004);
    return { parts, box: boxOf(parts) };
  }, [url, p.depth]); // eslint-disable-line react-hooks/exhaustive-deps

  const mats = useMemo(() => (svg?.parts || []).map(({ colour: c }) => {
    if (kind === "original") {
      return [
        new THREE.MeshStandardMaterial({ color: c || "#222222", metalness: 0.25, roughness: 0.35 }),
        new THREE.MeshStandardMaterial({ color: shade(c || "#222222", 0.55), metalness: 0.3, roughness: 0.45 }),
      ];
    }
    // one material for all: each shape keeps how light or dark it was, so the design still reads
    const [cap, side] = materials(kind, tint) as [THREE.MeshStandardMaterial, THREE.MeshStandardMaterial];
    const k = 0.35 + 0.65 * (c ? lightness(c) : 0.5);
    cap.color.multiplyScalar(k);
    cap.emissive.multiplyScalar(k);
    return [cap, side];
  }), [svg, kind, tint]);
  const shared = useMemo(() => (kind === "original" ? null : materials(kind, tint)), [kind, tint]);

  // picture logos: the front slice shows the picture (or the material), the others are the sides
  const slices = useMemo(() => {
    if (!pic) return null;
    const plane = new THREE.PlaneGeometry(pic.aspect >= 1 ? 1 : pic.aspect, pic.aspect >= 1 ? 1 / pic.aspect : 1);
    const cut = (m: THREE.Material, map: THREE.Texture) => {
      const c = m.clone() as THREE.MeshStandardMaterial;
      c.map = map;
      c.alphaTest = 0.5;
      c.side = THREE.DoubleSide;
      return c;
    };
    const [front, side] = shared
      ? [cut(shared[0], pic.mask), cut(shared[1], pic.mask)]
      : [cut(new THREE.MeshStandardMaterial({ roughness: 0.35, metalness: 0.1 }), pic.pic),
         cut(new THREE.MeshStandardMaterial({ color: shade(pic.average, 0.55), roughness: 0.5, metalness: 0.2 }), pic.mask)];
    return { plane, front, side, depth: num(p.depth, 0.02, 0.5, 0.05) };
  }, [pic, shared]); // eslint-disable-line react-hooks/exhaustive-deps

  const ps = pose(motion, frame, fps, total);
  const { vh } = view(W, H);
  let content: React.ReactNode = null;
  let height = 0; // on screen, world units
  if (svg) {
    const size = svg.box.getSize(new THREE.Vector3());
    const center = svg.box.getCenter(new THREE.Vector3());
    const k = fitScale(size.x, size.y, W, H, 0.62, 0.42);
    height = size.y * k;
    const n = svg.parts.length;
    const lift = Math.min(size.z * 0.03, (size.z * 0.6) / Math.max(1, n)); // later shapes sit a little in front
    content = (
      <group scale={[k, -k, k]}>
        <group position={[-center.x, -center.y, -center.z]}>
          {svg.parts.map((part, i) => {
            const [dy, rx] = motion === "rise" ? stagger(frame, fps, i, n, -size.y) : [0, 0];
            return (
              <mesh key={i} geometry={part.geometry} material={mats[i]}
                    position={[0, dy, i * lift]} rotation={[-rx, 0, 0]} />
            );
          })}
        </group>
      </group>
    );
  } else if (slices && pic) {
    const w = pic.aspect >= 1 ? 1 : pic.aspect;
    const h = pic.aspect >= 1 ? 1 / pic.aspect : 1;
    const k = fitScale(w, h, W, H, 0.62, 0.42);
    height = h * k;
    const [dy, rx] = motion === "rise" ? stagger(frame, fps, 0, 1, h) : [0, 0];
    content = (
      <group scale={k} position={[0, dy * k, 0]} rotation={[rx, 0, 0]}>
        <group position={[0, 0, slices.depth / 2]}>
          {Array.from({ length: LAYERS }, (_, i) => (
            <mesh key={i} geometry={slices.plane} material={i === 0 ? slices.front : slices.side}
                  position={[0, 0, (-slices.depth * i) / (LAYERS - 1)]} />
          ))}
        </group>
      </group>
    );
  }

  const caption = str(p.text).trim();
  const short = Math.min(W, H);
  const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const capIn = interpolate(frame, [Math.round(total * 0.35), Math.round(total * 0.35) + 14], [0, 1], clamp);
  const out = p.__transparent ? interpolate(frame, [total - 10, total - 1], [1, 0], clamp) : 1;
  if (!content) return null; // the picture is still loading (rendering waits for it)
  return (
    <AbsoluteFill>
      <Stage3D p={p} accent={accent} glow={kind === "neon" ? accent : null}>
        <group position={[0, ps.py * vh, ps.pz]} rotation={[ps.rx, ps.ry, 0]} scale={ps.s}>
          {content}
        </group>
      </Stage3D>
      {caption ? (
        <Caption text={caption} top={H / 2 + (height / vh) * H * 0.5 + short * 0.05}
                 size={fit(caption, W * 0.8, short * 0.055)} t={look(p)} opacity={capIn * out} />
      ) : null}
    </AbsoluteFill>
  );
}
