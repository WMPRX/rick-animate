import React, { useMemo } from "react";
import * as THREE from "three";
import { InkBox, InkCyl, InkRoof, canvasTex, toon } from "./toon";
import { mulberry32, plant } from "../acting/curves";

// Liman dünyası katmanlar halinde: zemin, rıhtım kenarı, deniz, odak noktaları, yapılar, tekrar eden eşyalar.
const QUAY_Z = -3.4;

function cobbleTexture() {
  return canvasTex(
    "cobble",
    512,
    512,
    (ctx) => {
      ctx.fillStyle = "#d8c3a0";
      ctx.fillRect(0, 0, 512, 512);
      const rand = mulberry32(7);
      const rows = 8;
      for (let r = 0; r < rows; r++) {
        const h = 512 / rows;
        const off = (r % 2) * 32;
        for (let c = -1; c < 9; c++) {
          const x = c * 64 + off;
          const y = r * h;
          const tone = 196 + Math.floor(rand() * 26);
          ctx.fillStyle = `rgb(${tone + 22},${tone + 4},${tone - 26})`;
          ctx.beginPath();
          ctx.roundRect(x + 4, y + 4, 56, h - 8, 12);
          ctx.fill();
          ctx.strokeStyle = "rgba(90,60,40,0.35)";
          ctx.lineWidth = 3;
          ctx.stroke();
        }
      }
    },
    [10, 6],
  );
}

function plankTexture() {
  return canvasTex(
    "planks",
    512,
    512,
    (ctx) => {
      const rand = mulberry32(3);
      for (let i = 0; i < 8; i++) {
        const tone = 150 + Math.floor(rand() * 30);
        ctx.fillStyle = `rgb(${tone},${Math.floor(tone * 0.68)},${Math.floor(tone * 0.42)})`;
        ctx.fillRect(i * 64, 0, 64, 512);
        ctx.fillStyle = "rgba(40,20,10,0.55)";
        ctx.fillRect(i * 64, 0, 4, 512);
        ctx.fillRect(i * 64 + 20, 120 + rand() * 260, 24, 3);
      }
    },
    [8, 1],
  );
}

export function stoneTexture() {
  return canvasTex("granite", 512, 512, (ctx) => {
    ctx.fillStyle = "#9097a6";
    ctx.fillRect(0, 0, 512, 512);
    const rand = mulberry32(11);
    for (let i = 0; i < 900; i++) {
      const g = 110 + Math.floor(rand() * 70);
      ctx.fillStyle = `rgba(${g},${g + 4},${g + 14},0.5)`;
      ctx.beginPath();
      ctx.arc(rand() * 512, rand() * 512, 2 + rand() * 6, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.strokeStyle = "rgba(30,30,45,0.85)";
    ctx.lineWidth = 7;
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(300, 0);
    ctx.lineTo(270, 90);
    ctx.lineTo(320, 160);
    ctx.lineTo(290, 240);
    ctx.moveTo(320, 160);
    ctx.lineTo(380, 190);
    ctx.stroke();
    ctx.fillStyle = "rgba(255,255,255,0.18)";
    ctx.fillRect(0, 0, 512, 40);
  });
}

const House: React.FC<{ x: number; z: number; w: number; h: number; d: number; wall: string; roof: string; rotY?: number }> = ({
  x,
  z,
  w,
  h,
  d,
  wall,
  roof,
  rotY = 0,
}) => {
  const win = canvasTex(`win-${wall}`, 256, 256, (ctx) => {
    ctx.fillStyle = wall;
    ctx.fillRect(0, 0, 256, 256);
    ctx.fillStyle = "#2f3e5c";
    ctx.strokeStyle = "#1a1a1a";
    ctx.lineWidth = 8;
    for (const [wx, wy] of [
      [40, 50],
      [150, 50],
      [40, 150],
      [150, 150],
    ]) {
      ctx.fillRect(wx, wy, 66, 62);
      ctx.strokeRect(wx, wy, 66, 62);
      ctx.fillStyle = "#f6d77a";
      ctx.fillRect(wx + 8, wy + 8, 20, 18);
      ctx.fillStyle = "#2f3e5c";
    }
  });
  return (
    <group position={[x, 0, z]} rotation={[0, rotY, 0]}>
      <InkBox size={[w, h, d]} position={[0, h / 2, 0]} color="#ffffff" map={win} ink={0.05} />
      <InkRoof r={Math.max(w, d) * 0.78} h={h * 0.55} position={[0, h + h * 0.27, 0]} color={roof} />
    </group>
  );
};

const Crate: React.FC<{ x: number; z: number; s: number; rot: number }> = ({ x, z, s, rot }) => (
  <group position={[x, 0, z]} rotation={[0, rot, 0]}>
    <InkBox size={[0.7 * s, 0.7 * s, 0.7 * s]} position={[0, 0.35 * s, 0]} color="#b98550" ink={0.022} />
    <InkBox size={[0.74 * s, 0.1 * s, 0.74 * s]} position={[0, 0.58 * s, 0]} color="#8a5a32" ink={0} />
  </group>
);

const StandingBarrel: React.FC<{ x: number; z: number; s: number }> = ({ x, z, s }) => (
  <group position={[x, 0, z]}>
    <InkCyl r={0.3 * s} h={0.8 * s} position={[0, 0.4 * s, 0]} color="#9b6a3c" />
    <InkCyl r={0.31 * s} h={0.06 * s} position={[0, 0.2 * s, 0]} color="#3d3a3a" ink={0} />
    <InkCyl r={0.31 * s} h={0.06 * s} position={[0, 0.62 * s, 0]} color="#3d3a3a" ink={0} />
  </group>
);

export const HarborWorld: React.FC<{ frame: number }> = ({ frame }) => {
  const cobble = cobbleTexture();
  const planks = plankTexture();

  // Tekrar eden eşyalar: aksiyon alanına (taş, kaldıraç, karakterler) düşmesin.
  const props = useMemo(() => {
    const isAllowed = (x: number, z: number) => !(x > -8.5 && x < 7.5 && z > -2.9 && z < 6) && z < 6;
    return plant(16, 42, { minX: -14, maxX: 13, minZ: -3.0, maxZ: 3 }, isAllowed);
  }, []);

  const sail = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(0, 0);
    s.lineTo(2.2, 0);
    s.lineTo(0, 3.6);
    s.closePath();
    return new THREE.ShapeGeometry(s);
  }, []);

  const bob = Math.sin(frame * 0.06) * 0.06;
  const roll = Math.sin(frame * 0.05 + 1) * 0.03;

  return (
    <group>
      {/* zemin: arnavut kaldırımı meydan */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 8]} receiveShadow material={toon("#ffffff", cobble)}>
        <planeGeometry args={[70, 23]} />
      </mesh>
      {/* rıhtım tahta şeridi */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, QUAY_Z + 0.9]} receiveShadow material={toon("#ffffff", planks)}>
        <planeGeometry args={[70, 1.8]} />
      </mesh>
      {/* rıhtım duvarı */}
      <InkBox size={[70, 1.2, 0.5]} position={[0, -0.6, QUAY_Z - 0.25]} color="#8d8a85" ink={0.03} />
      {/* deniz */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.45, -45]} material={toon("#3f8fc8")}>
        <planeGeometry args={[200, 82]} />
      </mesh>
      {Array.from({ length: 22 }).map((_, i) => {
        const r = mulberry32(100 + i);
        const x = -26 + r() * 52;
        const z = -6 - r() * 30;
        const len = 0.6 + r() * 1.4;
        const drift = Math.sin(frame * 0.04 + i) * 0.25;
        return (
          <mesh key={i} position={[x + drift, -0.43, z]} rotation={[-Math.PI / 2, 0, 0]} material={toon("#d9f0ff")}>
            <planeGeometry args={[len, 0.07]} />
          </mesh>
        );
      })}
      {/* babalar (iskele bağlama direkleri) */}
      {[-9, -5, -1, 3, 7].map((x) => (
        <group key={x} position={[x, 0, QUAY_Z + 0.35]}>
          <InkCyl r={0.16} h={0.45} position={[0, 0.22, 0]} color="#3b3f4a" />
          <InkCyl r={0.22} h={0.08} position={[0, 0.47, 0]} color="#3b3f4a" />
        </group>
      ))}
      {/* yelkenli */}
      <group position={[4.5, -0.35 + bob, -6.8]} rotation={[0, 0.15, roll]}>
        <InkBox size={[4.2, 0.8, 1.5]} position={[0, 0.2, 0]} color="#c8553d" ink={0.04} />
        <InkBox size={[4.25, 0.14, 1.55]} position={[0, 0.62, 0]} color="#f2e7d0" ink={0} />
        <InkCyl r={0.07} h={4.2} position={[-0.3, 2.6, 0]} color="#6b4a2d" />
        <mesh geometry={sail} position={[-0.2, 0.9, 0]} material={toon("#fbf6ea")} castShadow />
      </group>
      <group position={[-6.5, -0.35 - bob * 0.8, -9.5]} rotation={[0, -0.2, -roll]}>
        <InkBox size={[3.2, 0.7, 1.2]} position={[0, 0.2, 0]} color="#2f6c8f" ink={0.04} />
        <InkCyl r={0.06} h={3.2} position={[0.2, 2.0, 0]} color="#6b4a2d" />
        <mesh geometry={sail} position={[0.25, 0.7, 0]} scale={[0.8, 0.8, 1]} material={toon("#f6d6a8")} castShadow />
      </group>
      {/* ada ve deniz feneri */}
      <group position={[-15, -0.45, -40]}>
        <mesh material={toon("#7fae6a")}>
          <sphereGeometry args={[7, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />
        </mesh>
        <InkCyl r={0.9} rTop={0.7} h={7} position={[0, 9.5, 0]} color="#fbf6ea" ink={0.08} />
        <InkCyl r={0.86} rTop={0.8} h={1.2} position={[0, 8.2, 0]} color="#d24a3b" ink={0} />
        <InkCyl r={0.76} rTop={0.72} h={1.2} position={[0, 10.8, 0]} color="#d24a3b" ink={0} />
        <InkCyl r={0.9} h={1.0} position={[0, 13.5, 0]} color="#f8d675" ink={0.08} />
        <InkRoof r={1.1} h={1.2} position={[0, 14.6, 0]} color="#d24a3b" />
      </group>
      {/* uzak tepeler */}
      {[
        [22, -55, 14, "#8fb7a0"],
        [42, -60, 18, "#9cc0b0"],
        [-40, -62, 16, "#9cc0b0"],
      ].map(([x, z, r, c], i) => (
        <mesh key={i} position={[x as number, -0.45, z as number]} material={toon(c as string)}>
          <sphereGeometry args={[r as number, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />
        </mesh>
      ))}
      {/* liman evleri */}
      <House x={-12.5} z={-1.2} w={3.2} h={3.6} d={3} wall="#f0c987" roof="#c0503d" rotY={0.25} />
      <House x={-16.5} z={1.5} w={3} h={4.4} d={3} wall="#9ac6d8" roof="#2f4f7a" rotY={0.5} />
      <House x={11.8} z={-1.0} w={3.2} h={3.2} d={3} wall="#f3e6d2" roof="#3f7d4f" rotY={-0.25} />
      <House x={15.8} z={2.0} w={3.2} h={4.6} d={3} wall="#e59a7d" roof="#5b3b6e" rotY={-0.5} />
      {props.map((p, i) =>
        p.r > 0.5 ? (
          <Crate key={i} x={p.x} z={p.z} s={p.scale} rot={p.rotY} />
        ) : (
          <StandingBarrel key={i} x={p.x} z={p.z} s={p.scale} />
        ),
      )}
      {/* halat yığını */}
      <group position={[-7.6, 0, -2.4]}>
        <InkCyl r={0.45} h={0.18} position={[0, 0.09, 0]} color="#c9a66b" />
        <InkCyl r={0.32} h={0.12} position={[0, 0.24, 0]} color="#c9a66b" />
      </group>
    </group>
  );
};
