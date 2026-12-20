import React from "react";
import * as THREE from "three";
import { INK } from "../characters/specs";

// 3 tonlu çizgi film gölgelemesi
let gradient: THREE.DataTexture | null = null;
export function toonGradient() {
  if (gradient) return gradient;
  const data = new Uint8Array([90, 90, 90, 255, 175, 175, 175, 255, 255, 255, 255, 255]);
  gradient = new THREE.DataTexture(data, 3, 1, THREE.RGBAFormat);
  gradient.minFilter = THREE.NearestFilter;
  gradient.magFilter = THREE.NearestFilter;
  gradient.needsUpdate = true;
  return gradient;
}

const toonCache = new Map<string, THREE.MeshToonMaterial>();
export function toon(color: string, map?: THREE.Texture) {
  const key = color + (map ? map.uuid : "");
  let m = toonCache.get(key);
  if (!m) {
    m = new THREE.MeshToonMaterial({ color, gradientMap: toonGradient(), map: map ?? null });
    toonCache.set(key, m);
  }
  return m;
}

export const INK_BACK = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide, toneMapped: false });

type MeshProps = {
  position?: [number, number, number];
  rotation?: [number, number, number];
  color: string;
  map?: THREE.Texture;
  ink?: number;
  cast?: boolean;
  receive?: boolean;
};

/** Ters kabuk mürekkep konturlu kutu. */
export const InkBox: React.FC<MeshProps & { size: [number, number, number] }> = ({
  size,
  position,
  rotation,
  color,
  map,
  ink = 0.025,
  cast = true,
  receive = true,
}) => (
  <group position={position} rotation={rotation}>
    <mesh castShadow={cast} receiveShadow={receive} material={toon(color, map)}>
      <boxGeometry args={size} />
    </mesh>
    {ink > 0 && (
      <mesh material={INK_BACK}>
        <boxGeometry args={[size[0] + ink * 2, size[1] + ink * 2, size[2] + ink * 2]} />
      </mesh>
    )}
  </group>
);

/** Ters kabuk mürekkep konturlu silindir (Y ekseni). */
export const InkCyl: React.FC<MeshProps & { r: number; h: number; rTop?: number; seg?: number }> = ({
  r,
  rTop,
  h,
  seg = 20,
  position,
  rotation,
  color,
  map,
  ink = 0.022,
  cast = true,
  receive = true,
}) => (
  <group position={position} rotation={rotation}>
    <mesh castShadow={cast} receiveShadow={receive} material={toon(color, map)}>
      <cylinderGeometry args={[rTop ?? r, r, h, seg]} />
    </mesh>
    {ink > 0 && (
      <mesh material={INK_BACK}>
        <cylinderGeometry args={[(rTop ?? r) + ink, r + ink, h + ink * 2, seg]} />
      </mesh>
    )}
  </group>
);

/** Dört kenarlı piramit çatı (koni). */
export const InkRoof: React.FC<MeshProps & { r: number; h: number }> = ({ r, h, position, color, ink = 0.03 }) => (
  <group position={position} rotation={[0, Math.PI / 4, 0]}>
    <mesh castShadow receiveShadow material={toon(color)}>
      <coneGeometry args={[r, h, 4]} />
    </mesh>
    <mesh material={INK_BACK}>
      <coneGeometry args={[r + ink * 1.5, h + ink * 2, 4]} />
    </mesh>
  </group>
);

const texCache = new Map<string, THREE.CanvasTexture>();
export function canvasTex(key: string, w: number, h: number, draw: (ctx: CanvasRenderingContext2D) => void, repeat?: [number, number]) {
  const hit = texCache.get(key);
  if (hit) return hit;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeat[0], repeat[1]);
  }
  t.anisotropy = 8;
  texCache.set(key, t);
  return t;
}
