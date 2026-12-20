import React from "react";
import * as THREE from "three";
import { InkBox, InkCyl, canvasTex, toon } from "../world/toon";
import { stoneTexture } from "../world/HarborWorld";
import { BARREL, PLANK, STONE } from "./lever";
import { mulberry32 } from "../acting/curves";
import { INK } from "../characters/specs";

export const LyingBarrel: React.FC = () => (
  <group position={[BARREL.x, BARREL.r, 0]} rotation={[Math.PI / 2, 0, 0]}>
    <InkCyl r={BARREL.r} h={BARREL.len} color="#a26d3d" seg={24} />
    <InkCyl r={BARREL.r * 1.04} h={0.04} position={[0, BARREL.len * 0.3, 0]} color="#3d3a3a" ink={0} seg={24} />
    <InkCyl r={BARREL.r * 1.04} h={0.04} position={[0, -BARREL.len * 0.3, 0]} color="#3d3a3a" ink={0} seg={24} />
  </group>
);

export interface PlankPose {
  center: [number, number, number];
  rotZ: number;
  visible: boolean;
}

export const Plank: React.FC<{ pose: PlankPose }> = ({ pose }) => {
  const wood = canvasTex("plankwood", 512, 64, (ctx) => {
    ctx.fillStyle = "#cf9a5a";
    ctx.fillRect(0, 0, 512, 64);
    ctx.strokeStyle = "rgba(110,60,25,0.5)";
    ctx.lineWidth = 3;
    const r = mulberry32(5);
    for (let i = 0; i < 9; i++) {
      ctx.beginPath();
      const y = 6 + r() * 52;
      ctx.moveTo(0, y);
      ctx.bezierCurveTo(170, y + (r() - 0.5) * 14, 340, y + (r() - 0.5) * 14, 512, y);
      ctx.stroke();
    }
  });
  if (!pose.visible) return null;
  return (
    <group position={pose.center} rotation={[0, 0, pose.rotZ]}>
      <InkBox size={[PLANK.len, PLANK.thick, PLANK.depth]} color="#ffffff" map={wood} ink={0.018} />
    </group>
  );
};

export const Stone: React.FC<{ tilt: number; jitter?: number }> = ({ tilt, jitter = 0 }) => (
  <group position={[STONE.farX, 0, 0]} rotation={[0, 0, -tilt + jitter]}>
    <InkBox
      size={[STONE.w, STONE.h, STONE.d]}
      position={[-(STONE.farX - STONE.nearX) / 2, STONE.h / 2, 0]}
      color="#ffffff"
      map={stoneTexture()}
      ink={0.035}
    />
  </group>
);

const ROPE_MAT = new THREE.MeshToonMaterial({ color: "#c9a66b" });
const ROPE_INK = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });

/** Halat: noktalardan geçen tüp (gerginlik titreşimi noktalara eklenir). */
export const Rope: React.FC<{ points: [number, number, number][]; r?: number }> = ({ points, r = 0.035 }) => {
  if (points.length < 2) return null;
  const curve = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)));
  const geo = new THREE.TubeGeometry(curve, Math.max(8, points.length * 6), r, 8, false);
  const geoInk = new THREE.TubeGeometry(curve, Math.max(8, points.length * 6), r + 0.014, 8, false);
  return (
    <>
      <mesh geometry={geo} material={ROPE_MAT} castShadow />
      <mesh geometry={geoInk} material={ROPE_INK} />
    </>
  );
};

/** Toz bulutu: t (0..1) ile büyüyüp sönen küreler. */
export const Dust: React.FC<{ at: [number, number, number]; t: number; spread?: number; seed?: number }> = ({
  at,
  t,
  spread = 1,
  seed = 1,
}) => {
  if (t <= 0 || t >= 1) return null;
  const r = mulberry32(seed);
  return (
    <group position={at}>
      {Array.from({ length: 9 }).map((_, i) => {
        const a = r() * Math.PI * 2;
        const sp = (0.25 + r() * 0.5) * spread;
        const k = 1 - Math.pow(1 - t, 2);
        const size = (0.08 + r() * 0.12) * spread * (0.6 + k) * (1 - t * 0.6);
        return (
          <mesh
            key={i}
            position={[Math.cos(a) * sp * k, 0.05 + k * 0.25 * spread * r(), Math.sin(a) * sp * k * 0.6]}
            material={dustMat(1 - t)}
          >
            <sphereGeometry args={[size, 10, 8]} />
          </mesh>
        );
      })}
    </group>
  );
};
const dustMats = new Map<number, THREE.MeshBasicMaterial>();
const dustMat = (o: number) => {
  const k = Math.round(o * 20);
  let m = dustMats.get(k);
  if (!m) {
    m = new THREE.MeshBasicMaterial({ color: "#efe2c8", transparent: true, opacity: (k / 20) * 0.85, depthWrite: false });
    dustMats.set(k, m);
  }
  return m;
};

export { toon };
