// Shared bits for Kaipai's built-in 3D templates (three.js through @remotion/three). Every change comes from the
// frame number; nothing is loaded from the internet (reflections come from three's built-in RoomEnvironment).
import React, { useEffect, useMemo, useState } from "react";
import {
  AbsoluteFill, cancelRender, continueRender, delayRender, Easing, interpolate, spring, useCurrentFrame,
} from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { SVGLoader } from "three/addons/loaders/SVGLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { Background, fit, FONT, Frame, str } from "./common";

export const FOV = 30;
const CAMERA_Z = 10;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const MATERIALS = ["gold", "silver", "rose-gold", "glass", "neon", "matte", "plastic"];
export const MOTIONS = ["swing", "spin", "rise", "fly", "still"];

export function pick(v: unknown, allowed: string[], fallback: string): string {
  const s = str(v).trim().toLowerCase();
  return allowed.includes(s) ? s : fallback;
}

export function num(v: unknown, lo: number, hi: number, fallback: number): number {
  const n = typeof v === "number" ? v : parseFloat(str(v));
  return Number.isFinite(n) ? Math.min(hi, Math.max(lo, n)) : fallback;
}

// the size of the view at z = 0, in world units
export function view(W: number, H: number) {
  const vh = 2 * CAMERA_Z * Math.tan((FOV * Math.PI) / 360);
  return { vw: (vh * W) / H, vh };
}

// scale that makes a w × h box take at most fw × fh of the view
export function fitScale(w: number, h: number, W: number, H: number, fw: number, fh: number): number {
  const { vw, vh } = view(W, H);
  return Math.min((vw * fw) / Math.max(w, 1e-6), (vh * fh) / Math.max(h, 1e-6));
}

export function shade(c: string, k: number): string {
  return "#" + new THREE.Color(c).multiplyScalar(k).getHexString();
}

// how light a colour looks, 0 (black) to 1 (white)
export function lightness(c: string): number {
  const hsl = { h: 0, s: 0, l: 0 };
  new THREE.Color(c).getHSL(hsl, THREE.SRGBColorSpace);
  return hsl.l;
}

const ACCENT: Record<string, string> = {
  gold: "#FFC93C", silver: "#C9D3E0", "rose-gold": "#F4A896", glass: "#9AD7FF", neon: "#FF3DA8",
  matte: "#E8E2D6", plastic: "#FF5A5F",
};

export function accentOf(kind: string, tint: string | null): string {
  return tint || ACCENT[kind] || ACCENT.gold;
}

// [front and back faces, sides] for one of MATERIALS; tint (#RRGGBB) changes the base colour
export function materials(kind: string, tint: string | null): [THREE.Material, THREE.Material] {
  const metal = (c: string, rough: number, side: string, sideRough: number): [THREE.Material, THREE.Material] => [
    new THREE.MeshStandardMaterial({ color: c, metalness: 1, roughness: rough, envMapIntensity: 1.5 }),
    new THREE.MeshStandardMaterial({ color: side, metalness: 1, roughness: sideRough, envMapIntensity: 1.1 }),
  ];
  switch (kind) {
    case "silver":
      return metal(tint || "#D5DAE1", 0.1, tint ? shade(tint, 0.6) : "#7E8590", 0.28);
    case "rose-gold":
      return metal(tint || "#F2B8A2", 0.2, tint ? shade(tint, 0.6) : "#B0705C", 0.32);
    case "glass": {
      const c = tint || "#A8DCFF";
      const glass = (opacity: number) => new THREE.MeshPhysicalMaterial({
        color: c, metalness: 0, roughness: 0.05, transparent: true, opacity, clearcoat: 1, clearcoatRoughness: 0.03,
        envMapIntensity: 1.5, depthWrite: false, side: THREE.DoubleSide,
      });
      return [glass(0.3), glass(0.55)];
    }
    case "neon": {
      const c = tint || ACCENT.neon;
      return [
        // not tone mapped: bright pinks and blues would otherwise wash out to white
        new THREE.MeshStandardMaterial({ color: shade(c, 0.25), emissive: c, emissiveIntensity: 0.95, roughness: 0.4,
                                         toneMapped: false }),
        new THREE.MeshStandardMaterial({ color: "#16161c", emissive: c, emissiveIntensity: 0.35, roughness: 0.5 }),
      ];
    }
    case "matte": {
      const c = tint || "#EFE9DD";
      return [
        new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, metalness: 0 }),
        new THREE.MeshStandardMaterial({ color: shade(c, 0.6), roughness: 0.8, metalness: 0 }),
      ];
    }
    case "plastic": {
      const c = tint || ACCENT.plastic;
      return [
        new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.28, metalness: 0, clearcoat: 0.8, clearcoatRoughness: 0.1 }),
        new THREE.MeshPhysicalMaterial({ color: shade(c, 0.65), roughness: 0.35, metalness: 0, clearcoat: 0.5 }),
      ];
    }
    default: // gold
      return metal(tint || "#F4C25B", 0.16, tint ? shade(tint, 0.6) : "#A86F1E", 0.32);
  }
}

// where the object is at this frame. py: fraction of the view height; pz: world units (negative = farther away)
export type Pose = { rx: number; ry: number; py: number; pz: number; s: number };

export function pose(kind: string, frame: number, fps: number, total: number): Pose {
  const intro = Math.max(8, Math.min(Math.round(total * 0.5), Math.round(fps * 1.5)));
  const k = spring({ frame, fps, config: { damping: 16, mass: 0.9, stiffness: 90 }, durationInFrames: intro });
  const e = interpolate(frame, [0, intro], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  // after the entrance it keeps turning slowly, so the sides (the depth) stay in view. It never rests tilted up or
  // down: metal fronts tilted a few degrees mirror the room's ceiling light (white) or its dark floor
  const drift = interpolate(frame, [0, Math.max(1, total)], [-0.14, 0.14]);
  switch (kind) {
    case "spin": { // one full turn, done by the middle (at most 2 s), then it faces the viewer
      const end = Math.max(8, Math.min(Math.round(total * 0.5), Math.round(fps * 2)));
      const t = interpolate(frame, [0, end], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
      return { rx: 0, ry: (t - 1) * Math.PI * 2 + drift * t, py: 0, pz: 0, s: 0.9 + 0.1 * e };
    }
    case "rise":
      return { rx: 0, ry: drift, py: 0, pz: 0, s: 1 }; // the parts rise one by one (see stagger)
    case "fly":
      return { rx: (1 - e) * 0.25, ry: (1 - e) * 0.9 + drift, py: 0, pz: (e - 1) * 14, s: 1 };
    case "still":
      return { rx: 0, ry: -0.12, py: 0, pz: 0, s: 1 };
    default: // swing
      return { rx: (1 - k) * 0.25, ry: (k - 1) * 1.15 + drift, py: 0, pz: 0, s: 0.85 + 0.15 * k };
  }
}

// "rise": part i comes up from below, a little after part i - 1 (all of them within about half a second).
// Returns [y offset in the parts' units, x rotation]
export function stagger(frame: number, fps: number, i: number, n: number, height: number): [number, number] {
  const step = Math.min(4, 16 / Math.max(1, n));
  const k = spring({ frame: frame - 2 - i * step, fps, config: { damping: 13, mass: 0.7 } });
  return [(k - 1) * height * 1.6, (1 - k) * 1.1];
}

// the lights and the reflections: a studio room environment that turns slowly (light sweeps across metal)
const Lights: React.FC<{ frame: number; total: number; accent: string }> = ({ frame, total, accent }) => {
  const { gl, scene } = useThree();
  const env = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const t = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    pm.dispose();
    return t;
  }, [gl]);
  scene.environment = env;
  scene.environmentRotation.set(0, interpolate(frame, [0, Math.max(1, total)], [-1.3, 1.3]), 0);
  const lx = interpolate(frame, [0, Math.max(1, total)], [-7, 7]);
  return (
    <>
      <ambientLight intensity={0.25} />
      <directionalLight position={[3, 5, 8]} intensity={2.2} />
      <directionalLight position={[-6, 2, -4]} intensity={1.2} color={accent} />
      <pointLight position={[lx, 2.5, 4]} intensity={60} decay={2} />
    </>
  );
};

// the 3D canvas over the background (none when it is an overlay); overlays fade out at the end
export const Stage3D: React.FC<{
  p: Frame & Record<string, unknown>; accent: string; glow?: string | null; children: React.ReactNode;
}> = ({ p, accent, glow, children }) => {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __frames: total } = p;
  const short = Math.min(W, H);
  const out = p.__transparent ? interpolate(frame, [total - 10, total - 1], [1, 0], clamp) : 1;
  return (
    <AbsoluteFill>
      {p.__transparent ? null : <Background value={p.background} accent={accent} frame={frame} total={total} />}
      <AbsoluteFill style={{
        opacity: out,
        filter: glow ? `drop-shadow(0 0 ${short * 0.012}px ${glow}) drop-shadow(0 0 ${short * 0.04}px ${glow})` : undefined,
      }}>
        <ThreeCanvas width={W} height={H} camera={{ fov: FOV, position: [0, 0, CAMERA_Z], near: 0.1, far: 200 }}
                     gl={{ antialias: true, alpha: true }}>
          <Lights frame={frame} total={total} accent={accent} />
          {children}
        </ThreeCanvas>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

function validColour(v: unknown): v is string {
  if (typeof v !== "string") return false;
  const s = v.trim().toLowerCase();
  return /^#([0-9a-f]{3}|[0-9a-f]{6})$/.test(s) || /^(rgb|hsl)a?\(/.test(s) || s in THREE.Color.NAMES;
}

export type Part = { geometry: THREE.ExtrudeGeometry; colour: string | null };

// filled shapes of an SVG document, extruded. y points down in SVG: flip the group (scale y = -1) to show it
export function svgParts(svg: string, depth: number, bevel: number, curveSegments = 24): Part[] {
  const data = new SVGLoader().parse(svg);
  const parts: Part[] = [];
  for (const path of data.paths) {
    const style = ((path.userData as any)?.style || {}) as Record<string, unknown>;
    if (style.fill === "none" || style.fill === "transparent" || Number(style.fillOpacity ?? 1) === 0) continue;
    const shapes = SVGLoader.createShapes(path);
    if (!shapes.length) continue;
    const geometry = new THREE.ExtrudeGeometry(shapes, {
      depth, bevelEnabled: bevel > 0, bevelThickness: bevel * 1.6, bevelSize: bevel, bevelSegments: 2, curveSegments,
    });
    parts.push({ geometry, colour: validColour(style.fill) ? style.fill : null });
  }
  return parts;
}

// the size of an SVG's filled shapes (before extruding), to pick the depth and bevel
export function svgSize(svg: string): number {
  const box = new THREE.Box2();
  for (const path of new SVGLoader().parse(svg).paths) {
    for (const shape of SVGLoader.createShapes(path)) for (const pt of shape.getPoints(4)) box.expandByPoint(pt);
  }
  return box.isEmpty() ? 0 : Math.max(box.max.x - box.min.x, box.max.y - box.min.y);
}

export function boxOf(geometries: { geometry: THREE.BufferGeometry; x?: number; y?: number }[]): THREE.Box3 {
  const box = new THREE.Box3();
  for (const { geometry, x = 0, y = 0 } of geometries) {
    geometry.computeBoundingBox();
    const b = geometry.boundingBox!.clone().translate(new THREE.Vector3(x, y, 0));
    box.union(b);
  }
  return box;
}

// a line of 2D text under the 3D object (subtitle, caption)
export const Caption: React.FC<{ text: string; top: number; size: number; font: string; opacity: number }> = ({
  text, top, size, font, opacity,
}) => (
  <AbsoluteFill style={{ alignItems: "center", fontFamily: font, pointerEvents: "none" }}>
    <div style={{ position: "absolute", top, fontSize: size, color: "#ffffffe6", letterSpacing: "0.08em",
                  textShadow: `0 ${size * 0.06}px ${size * 0.3}px rgba(0,0,0,0.55)`, whiteSpace: "pre",
                  opacity, transform: `translateY(${(1 - opacity) * size * 0.6}px)` }}>
      {text}
    </div>
  </AbsoluteFill>
);

const MAX_SIDE = 1024; // pixels: bigger pictures are scaled down first

export type Picture = { pic: THREE.Texture; mask: THREE.Texture; aspect: number; average: string };

// the picture as a texture, its silhouette (white, same transparency) and the average colour of what is visible;
// transparent margins are cut off so the logo itself fills the space
function picture(img: HTMLImageElement): Picture {
  const s = Math.min(1, MAX_SIDE / Math.max(img.naturalWidth, img.naturalHeight));
  const W0 = Math.max(1, Math.round(img.naturalWidth * s));
  const H0 = Math.max(1, Math.round(img.naturalHeight * s));
  const probe = document.createElement("canvas");
  probe.width = W0;
  probe.height = H0;
  const pctx = probe.getContext("2d")!;
  pctx.drawImage(img, 0, 0, W0, H0);
  const px = pctx.getImageData(0, 0, W0, H0).data;
  let x0 = W0, y0 = H0, x1 = -1, y1 = -1, r = 0, g = 0, b = 0, n = 0;
  for (let y = 0; y < H0; y++) {
    for (let x = 0; x < W0; x++) {
      const i = (y * W0 + x) * 4;
      if (px[i + 3] <= 16) continue;
      if (x < x0) x0 = x;
      if (x > x1) x1 = x;
      if (y < y0) y0 = y;
      if (y > y1) y1 = y;
      if (px[i + 3] > 128 && (x + y) % 4 === 0) {
        r += px[i];
        g += px[i + 1];
        b += px[i + 2];
        n++;
      }
    }
  }
  if (x1 < 0) throw new Error("The logo picture is completely transparent.");
  const w = x1 - x0 + 1;
  const h = y1 - y0 + 1;
  const canvas = (): [HTMLCanvasElement, CanvasRenderingContext2D] => {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    const ctx = c.getContext("2d")!;
    ctx.drawImage(probe, x0, y0, w, h, 0, 0, w, h);
    return [c, ctx];
  };
  const [picCanvas] = canvas();
  const [maskCanvas, mctx] = canvas();
  const average = n ? `rgb(${Math.round(r / n)}, ${Math.round(g / n)}, ${Math.round(b / n)})` : "#888888";
  mctx.globalCompositeOperation = "source-in";
  mctx.fillStyle = "#ffffff";
  mctx.fillRect(0, 0, w, h);
  const pic = new THREE.CanvasTexture(picCanvas);
  pic.colorSpace = THREE.SRGBColorSpace;
  const mask = new THREE.CanvasTexture(maskCanvas);
  mask.colorSpace = THREE.SRGBColorSpace;
  return { pic, mask, aspect: w / h, average };
}

// load the picture before the 3D canvas exists, so the first frame already has it
export function usePicture(url: string | null): Picture | null {
  const [handle] = useState(() => (url ? delayRender("Loading the logo picture") : null));
  const [pic, setPic] = useState<Picture | null>(null);
  useEffect(() => {
    if (!url) return;
    const img = new Image();
    img.onload = () => setPic(picture(img));
    img.onerror = () => cancelRender(new Error("The logo picture could not be read; use a PNG, JPG, WebP or SVG file."));
    img.src = url;
  }, [url]);
  useEffect(() => {
    if (pic && handle !== null) continueRender(handle); // after the canvas below has mounted
  }, [pic, handle]);
  return pic;
}

// where a point of an object lands on the screen (pixels), for flat labels next to 3D things: the same camera as
// Stage3D; matrix places the point in the scene (see matrixOf)
export function project(W: number, H: number, matrix: THREE.Matrix4, x: number, y: number, z: number): [number, number] {
  const cam = new THREE.PerspectiveCamera(FOV, W / H, 0.1, 200);
  cam.position.set(0, 0, CAMERA_Z);
  cam.updateMatrixWorld();
  const v = new THREE.Vector3(x, y, z).applyMatrix4(matrix).project(cam);
  return [((v.x + 1) / 2) * W, ((1 - v.y) / 2) * H];
}

// the matrix of a <group position rotation scale> (multiply them for nested groups, outer first)
export function matrixOf(position: [number, number, number], rotation: [number, number, number], scale = 1): THREE.Matrix4 {
  const o = new THREE.Object3D();
  o.position.set(...position);
  o.rotation.set(...rotation);
  o.scale.setScalar(scale);
  o.updateMatrix();
  return o.matrix.clone();
}

// a title (bold) and a subtitle at the top of the frame; bottom: where the free space under them starts (pixels)
export function headingLayout(title: string, subtitle: string, W: number, H: number) {
  const short = Math.min(W, H);
  const top = H * (H > W ? 0.09 : 0.07);
  const tSize = title ? fit(title, W * 0.86, short * 0.085) : 0;
  const sSize = subtitle ? fit(subtitle, W * 0.84, short * 0.042) : 0;
  const bottom = title || subtitle ? top + tSize * 1.3 + sSize * 1.6 : 0;
  return { top, tSize, sSize, bottom };
}

export const Heading: React.FC<{ title: string; subtitle: string; W: number; H: number; frame: number; opacity: number }> = ({
  title, subtitle, W, H, frame, opacity,
}) => {
  if (!title && !subtitle) return null;
  const { top, tSize, sSize } = headingLayout(title, subtitle, W, H);
  const a = interpolate(frame, [3, 16], [0, 1], clamp) * opacity;
  const b = interpolate(frame, [9, 22], [0, 1], clamp) * opacity;
  const line = (size: number): React.CSSProperties => ({
    position: "absolute", whiteSpace: "pre", textShadow: `0 ${size * 0.06}px ${size * 0.3}px rgba(0,0,0,0.55)`,
  });
  return (
    <AbsoluteFill style={{ alignItems: "center", fontFamily: FONT, color: "#ffffff", pointerEvents: "none" }}>
      {title ? (
        <div style={{ ...line(tSize), top, fontSize: tSize, fontWeight: 800, letterSpacing: "0.04em", opacity: a,
                      transform: `translateY(${(1 - a) * tSize * 0.4}px)` }}>{title}</div>
      ) : null}
      {subtitle ? (
        <div style={{ ...line(sSize), top: top + tSize * 1.3, fontSize: sSize, color: "#ffffffd0", letterSpacing: "0.08em",
                      opacity: b, transform: `translateY(${(1 - b) * sSize * 0.6}px)` }}>{subtitle}</div>
      ) : null}
    </AbsoluteFill>
  );
};
