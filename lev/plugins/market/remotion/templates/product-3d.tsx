// 3D product showcase: the product on a round pedestal under studio light, with a title and subtitle (name, price,
// slogan) above it. A 3D model (.glb) turns round on the pedestal. A product photo with a transparent background
// stands on it in its own colours, a little thick, and sways gently (a photo has no back).
// Props: model ("media/….glb") or image ("media/….png|webp|jpg"; render.mjs passes files as data: URLs), title?,
// subtitle?, color? (the pedestal's light), motion? (spin | sway | still), pedestal? (round | none), background?
import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, cancelRender, continueRender, delayRender, interpolate, spring, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { Frame, look, str } from "./common";
import { Heading, headingLayout, pick, shade, Stage3D, usePicture, view } from "./common3d";

const SLICES = 20; // a photo is stacked from this many slices to give it a little thickness
const TILT = 0.22; // the stage leans towards the viewer so the pedestal's top shows
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Model = { scene: THREE.Object3D; size: THREE.Vector3 };

// load the model before the 3D canvas exists, so the first frame already has it; centred, standing on y = 0
function useModel(url: string | null): Model | null {
  const [handle] = useState(() => (url ? delayRender("Loading the 3D model") : null));
  const [model, setModel] = useState<Model | null>(null);
  useEffect(() => {
    if (!url) return;
    const fail = (e: unknown) => cancelRender(new Error(
      `The 3D model could not be read (${e instanceof Error ? e.message : String(e)}). ` +
      "Use a .glb file without Draco or KTX2 compression."));
    fetch(url)
      .then((r) => r.arrayBuffer())
      .then((buf) => {
        const loader = new GLTFLoader();
        loader.setMeshoptDecoder(MeshoptDecoder);
        loader.parse(buf, "", (gltf) => {
          const scene = gltf.scene;
          scene.updateMatrixWorld(true);
          const box = new THREE.Box3().setFromObject(scene);
          if (box.isEmpty()) {
            fail(new Error("it has nothing to show"));
            return;
          }
          const center = box.getCenter(new THREE.Vector3());
          scene.position.x -= center.x;
          scene.position.y -= box.min.y;
          scene.position.z -= center.z;
          setModel({ scene, size: box.getSize(new THREE.Vector3()) });
        }, fail);
      })
      .catch(fail);
  }, [url]);
  useEffect(() => {
    if (model && handle !== null) continueRender(handle); // after the canvas below has mounted
  }, [model, handle]);
  return model;
}

// a soft round shadow (black in the middle, fading out) for under the product
function shadowTexture(): THREE.Texture {
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const g = c.getContext("2d")!;
  const grad = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  grad.addColorStop(0, "rgba(0,0,0,0.65)");
  grad.addColorStop(0.5, "rgba(0,0,0,0.3)");
  grad.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = grad;
  g.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(c);
}

export default function Product3D(p: Frame & Record<string, unknown>) {
  const frame = useCurrentFrame();
  const { __w: W, __h: H, __fps: fps, __frames: total } = p;
  const modelUrl = str(p.model).trim();
  const imageUrl = str(p.image).trim();
  if (modelUrl && !modelUrl.startsWith("data:model/")) {
    throw new Error('product-3d: "model" must be a .glb file in media/ (e.g. "media/shoe.glb").');
  }
  if (!modelUrl && !imageUrl.startsWith("data:image/")) {
    throw new Error('product-3d needs "model" (a .glb file in media/) or "image" (a product photo in media/; a PNG ' +
                    "with a transparent background is best).");
  }
  const isModel = Boolean(modelUrl);
  const model = useModel(isModel ? modelUrl : null);
  const pic = usePicture(isModel ? null : imageUrl);
  const motion = pick(p.motion, ["spin", "sway", "still"], isModel ? "spin" : "sway");
  const t = look(p);
  const accent = t.accent;
  const pedestal = pick(p.pedestal, ["round", "none"], "round") === "round";
  const title = str(p.title).trim();
  const subtitle = str(p.subtitle).trim();

  const mats = useMemo(() => ({
    stand: new THREE.MeshPhysicalMaterial({
      color: "#1d1f26", roughness: 0.3, metalness: 0.3, clearcoat: 1, clearcoatRoughness: 0.12,
    }),
    ring: new THREE.MeshBasicMaterial({ color: accent, toneMapped: false }),
    shadow: new THREE.MeshBasicMaterial({ map: shadowTexture(), transparent: true, depthWrite: false }),
  }), [accent]);

  // a photo: the front slice shows it unlit (its own colours), the others are its sides
  const slices = useMemo(() => {
    if (!pic) return null;
    const w = pic.aspect >= 1 ? 1 : pic.aspect;
    const h = pic.aspect >= 1 ? 1 / pic.aspect : 1;
    return {
      w, h, plane: new THREE.PlaneGeometry(w, h),
      front: new THREE.MeshBasicMaterial({ map: pic.pic, alphaTest: 0.5, side: THREE.DoubleSide, toneMapped: false }),
      side: new THREE.MeshStandardMaterial({
        color: shade(pic.average, 0.55), map: pic.mask, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.6,
      }),
    };
  }, [pic]);

  if (!model && !slices) return null; // still loading (rendering waits for it)

  // the product's size before scaling: how wide it gets (while turning), how tall
  const w0 = model ? (motion === "spin" ? Math.hypot(model.size.x, model.size.z) : Math.max(model.size.x, model.size.z))
    : slices!.w;
  const h0 = model ? model.size.y : slices!.h;
  const { vw, vh } = view(W, H);
  const short = Math.min(W, H);
  const head = headingLayout(title, subtitle, W, H);
  const topPx = head.bottom ? head.bottom + short * 0.03 : H * 0.08;
  const yTop = (0.5 - topPx / H) * vh;
  const yBottom = (0.5 - 0.95) * vh;
  const free = yTop - yBottom;
  const k = Math.min((vw * 0.66) / Math.max(w0, 1e-6), (free * 0.64) / Math.max(h0, 1e-6));
  const R = Math.min(vw * 0.44, Math.max(w0 * k * 0.62, h0 * k * 0.3)); // pedestal radius
  const ph = R * 0.2; // pedestal height
  // the pedestal's top is at y = 0: centre the whole (pedestal and product) in the free space
  const blockTop = h0 * k;
  const blockBottom = pedestal ? -(ph + R * 0.3) : 0;
  const baseY = (yTop + yBottom) / 2 - (blockTop + blockBottom) / 2;

  const e = spring({ frame, fps, config: { damping: 15, mass: 0.8 } });
  const ry = motion === "spin" ? -0.6 + (2 * Math.PI * frame) / Math.max(total, fps * 6)
    : motion === "sway" ? 0.3 * Math.sin((2 * Math.PI * frame) / (fps * 5))
      : isModel ? -0.5 : 0.15;
  const out = p.__transparent ? interpolate(frame, [total - 10, total - 1], [1, 0], clamp) : 1;
  const shadowW = w0 * k * (isModel ? 1.15 : 1.1);
  const shadowD = isModel ? shadowW : Math.max(0.2, w0 * k * 0.35);
  const depth = slices ? 0.03 * Math.max(slices.w, slices.h) : 0;

  return (
    <AbsoluteFill>
      <Stage3D p={p} accent={accent}>
        <group position={[0, baseY - (1 - e) * 0.25 * vh, 0]} rotation={[TILT, 0, 0]} scale={0.86 + 0.14 * e}>
          {pedestal ? (
            <>
              <mesh position={[0, -ph / 2, 0]} material={mats.stand}>
                <cylinderGeometry args={[R, R * 1.03, ph, 96]} />
              </mesh>
              <mesh rotation={[Math.PI / 2, 0, 0]} material={mats.ring}>
                <torusGeometry args={[R, R * 0.012, 12, 128]} />
              </mesh>
            </>
          ) : null}
          <group rotation={[0, ry, 0]}>
            {pedestal ? (
              <mesh position={[0, 0.004, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[shadowW, shadowD, 1]}
                    material={mats.shadow}>
                <planeGeometry args={[1, 1]} />
              </mesh>
            ) : null}
            {model ? (
              <group scale={k}>
                <primitive object={model.scene} />
              </group>
            ) : null}
            {slices ? (
              <group scale={k} position={[0, (slices.h * k) / 2, 0]}>
                {Array.from({ length: SLICES }, (_, i) => (
                  <mesh key={i} geometry={slices.plane} material={i === 0 ? slices.front : slices.side}
                        position={[0, 0, depth / 2 - (depth * i) / (SLICES - 1)]} />
                ))}
              </group>
            ) : null}
          </group>
        </group>
      </Stage3D>
      <Heading title={title} subtitle={subtitle} W={W} H={H} frame={frame} opacity={out} t={t} />
    </AbsoluteFill>
  );
}
