import React from "react";
import * as THREE from "three";
import { CharacterSpec, Expr, INK } from "./specs";
import { HEAD_CY, HEAD_R, View, headTexture, torsoTexture } from "./draw";

export type Vec3 = [number, number, number];
export type ArmMode = "hang" | "hips" | "push" | "up" | "wave" | "flail" | "target";
export type LegMode = "stand" | "walk" | "brace" | "pull" | "sit" | "dangle" | "crouch";

export interface ActorState {
  pos: Vec3; // ayak tabanı (dünya)
  yaw: number; // bakış yönü: 0 = +z (kameraya), PI/2 = +x
  lean: number; // + = baktığı yöne eğilme (radyan)
  squash: number; // 1 = normal
  expr: Expr;
  arms: ArmMode;
  hands?: [Vec3, Vec3]; // arms === "target" iken dünya koordinatında el hedefleri
  legs: LegMode;
  phase?: number; // yürüyüş fazı
  visible?: boolean;
}

/** Beceri: kamera ile karakter yönü arasındaki açıya göre görünüm seçimi (beş açı). */
export function selectTurnView(yaw: number, pos: Vec3, cam: Vec3) {
  const bb = Math.atan2(cam[0] - pos[0], cam[2] - pos[2]); // kart kameraya döner
  const f = [Math.sin(yaw), Math.cos(yaw)];
  const toCam = [Math.sin(bb), Math.cos(bb)];
  const cos = f[0] * toCam[0] + f[1] * toCam[1];
  const delta = Math.acos(Math.max(-1, Math.min(1, cos)));
  // kartın yerel +x ekseni (ekranda sağ)
  const localX = [Math.cos(bb), -Math.sin(bb)];
  const side = f[0] * localX[0] + f[1] * localX[1];
  const deg = (delta * 180) / Math.PI;
  let view: View;
  if (deg < 28) view = "front";
  else if (deg < 62) view = "q";
  else if (deg < 128) view = "side";
  else view = "back";
  const s = view === "front" || view === "back" ? 0 : side >= 0 ? 1 : -1;
  return { view, s, bb, flipX: s < 0 };
}

// ------------------------------------------------------------ çubuk uzuvlar
const UNIT_CYL = new THREE.CylinderGeometry(1, 1, 1, 10, 1);
const UNIT_SPH = new THREE.SphereGeometry(1, 12, 10);
const Y = new THREE.Vector3(0, 1, 0);

const Stick: React.FC<{ a: THREE.Vector3; b: THREE.Vector3; r: number; mat: THREE.Material }> = ({ a, b, r, mat }) => {
  const dir = b.clone().sub(a);
  const len = Math.max(1e-4, dir.length());
  const q = new THREE.Quaternion().setFromUnitVectors(Y, dir.normalize());
  const mid = a.clone().add(b).multiplyScalar(0.5);
  return (
    <>
      <mesh geometry={UNIT_CYL} material={mat} position={mid} quaternion={q} scale={[r, len, r]} />
      <mesh geometry={UNIT_SPH} material={mat} position={b} scale={[r, r, r]} />
    </>
  );
};

/** 2 kemikli IK: kopma olmasın diye mesafe uzunluğu aşarsa çubuk hafifçe esner (çizgi film). */
function solveTwoBone(root: THREE.Vector3, target: THREE.Vector3, len: number, hint: THREE.Vector3) {
  const d = target.clone().sub(root);
  const dist = d.length();
  const half = len / 2;
  const mid = root.clone().add(target).multiplyScalar(0.5);
  if (dist >= len * 0.999) return mid;
  const h = Math.sqrt(Math.max(0, half * half - (dist / 2) * (dist / 2)));
  const perp = new THREE.Vector3(-d.y, d.x, 0).normalize();
  if (perp.dot(hint) < 0) perp.multiplyScalar(-1);
  return mid.add(perp.multiplyScalar(h));
}

const Limb: React.FC<{
  root: THREE.Vector3;
  target: THREE.Vector3;
  len: number;
  hint: THREE.Vector3;
  r: number;
  mat: THREE.Material;
  end: "hand" | "foot";
  s: number;
}> = ({ root, target, len, hint, r, mat, end, s }) => {
  const knee = solveTwoBone(root, target, len, hint);
  return (
    <>
      <mesh geometry={UNIT_SPH} material={mat} position={root} scale={[r, r, r]} />
      <Stick a={root} b={knee} r={r} mat={mat} />
      <Stick a={knee} b={target} r={r} mat={mat} />
      {end === "hand" ? (
        <mesh geometry={UNIT_SPH} material={mat} position={target} scale={[r * 2.1, r * 2.3, r * 1.6]} />
      ) : (
        <mesh
          geometry={UNIT_SPH}
          material={mat}
          position={[target.x + s * r * 1.6, target.y + r * 0.4, target.z]}
          scale={[r * (s === 0 ? 2.6 : 3.6), r * 1.6, r * 2.2]}
        />
      )}
    </>
  );
};

// ------------------------------------------------------------ kart malzemesi
const cardMat = (tex: THREE.Texture) =>
  new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide, toneMapped: false });
const matCache = new Map<THREE.Texture, THREE.MeshBasicMaterial>();
const getMat = (tex: THREE.Texture) => {
  let m = matCache.get(tex);
  if (!m) {
    m = cardMat(tex);
    matCache.set(tex, m);
  }
  return m;
};
const INK_MAT = new THREE.MeshBasicMaterial({ color: INK, toneMapped: false });
const SHADOW_MAT = new THREE.MeshBasicMaterial({ color: "#1d1a30", transparent: true, opacity: 0.32, depthWrite: false });
const DISC = new THREE.CircleGeometry(1, 32);
const PLANE = new THREE.PlaneGeometry(1, 1);

export const CharacterRig: React.FC<{
  spec: CharacterSpec;
  state: ActorState;
  cam: Vec3;
  frame: number;
  silhouette?: boolean;
}> = ({ spec, state, cam, frame, silhouette = false }) => {
  if (state.visible === false) return null;
  const { view, s, bb } = selectTurnView(state.yaw, state.pos, cam);
  const flip = s < 0 ? -1 : 1;
  const headTex = headTexture(spec, view, state.expr, silhouette);
  const torsoTex = torsoTexture(spec, view, silhouette);
  const profile = view === "side" || view === "q";

  // --- bacaklar ve kalça yüksekliği
  const L = spec.legLen;
  let hipY = L * 0.98;
  const hipX = profile ? 0.05 : spec.torsoW * 0.2;
  const feet: [THREE.Vector3, THREE.Vector3] = [new THREE.Vector3(-hipX, 0.02, -0.02), new THREE.Vector3(hipX, 0.02, 0.02)];
  const legHint = profile ? new THREE.Vector3(s, 0, 0) : new THREE.Vector3(1, 0, 0);
  const ph = state.phase ?? 0;
  switch (state.legs) {
    case "walk": {
      if (profile) {
        feet[0].set(-0.04 + s * 0.24 * L * Math.sin(ph), 0.02 + Math.max(0, Math.cos(ph)) * 0.16 * L, -0.03);
        feet[1].set(0.04 + s * 0.24 * L * Math.sin(ph + Math.PI), 0.02 + Math.max(0, Math.cos(ph + Math.PI)) * 0.16 * L, 0.03);
      } else {
        feet[0].y += Math.max(0, Math.sin(ph)) * 0.18 * L;
        feet[1].y += Math.max(0, Math.sin(ph + Math.PI)) * 0.18 * L;
      }
      hipY -= Math.abs(Math.sin(ph)) * 0.04 * L;
      break;
    }
    case "brace":
      if (profile) {
        feet[0].set(-s * 0.55 * L, 0.02, -0.03);
        feet[1].set(s * 0.05 * L, 0.02, 0.03);
        hipY = L * 0.86;
      }
      break;
    case "pull":
      if (profile) {
        feet[0].set(s * 0.5 * L, 0.02, -0.03);
        feet[1].set(-s * 0.05 * L, 0.02, 0.03);
        hipY = L * 0.86;
      }
      break;
    case "sit":
      hipY = spec.limbR * 2 + 0.1;
      feet[0].set((profile ? s : 0) * L * 0.9 - (profile ? 0 : hipX * 1.6), 0.05, -0.03);
      feet[1].set((profile ? s : 0) * L * 0.85 + (profile ? 0 : hipX * 1.6), 0.05, 0.03);
      break;
    case "crouch":
      hipY = L * 0.62;
      feet[0].x = -hipX * 1.5;
      feet[1].x = hipX * 1.5;
      break;
    case "dangle": {
      const sw = Math.sin(frame * 0.35) * 0.05;
      feet[0].set(-hipX * 0.8 + sw, hipY - L * 0.96, -0.02);
      feet[1].set(hipX * 0.8 + sw * 0.7, hipY - L * 0.93, 0.02);
      break;
    }
    default:
      break;
  }
  if (state.legs === "sit" && !profile) {
    // önden oturuş: dizler kameraya doğru
    feet[0].z = feet[1].z = 0.25;
  }

  // --- üst gövde dönüşümü (eğilme + ezilme)
  const sq = state.squash;
  const sx = 1 / Math.sqrt(sq);
  const leanZ = -(profile ? s : 0) * state.lean;
  const upper = new THREE.Matrix4().compose(
    new THREE.Vector3(0, hipY, 0),
    new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), leanZ),
    new THREE.Vector3(sx, sq, 1),
  );
  const outer = new THREE.Matrix4().compose(
    new THREE.Vector3(...state.pos),
    new THREE.Quaternion().setFromAxisAngle(Y, bb),
    new THREE.Vector3(1, 1, 1),
  );
  const worldToUpper = outer.clone().multiply(upper).invert();

  const tW = spec.torsoW;
  const tH = spec.torsoH;
  const shY = tH * 0.84;
  const shX = profile ? (view === "q" ? tW * 0.24 : 0.04) : tW * (spec.kind === "hero" ? 0.26 : 0.42);
  const shoulders = [new THREE.Vector3(-shX, shY, profile ? -0.05 : 0.04), new THREE.Vector3(shX, shY, 0.06)];
  const A = spec.armLen;
  let hands: THREE.Vector3[];
  let armHints = [new THREE.Vector3(-1, -0.3, 0), new THREE.Vector3(1, -0.3, 0)];
  const wob = Math.sin(frame * 0.9) * 0.04;
  switch (state.arms) {
    case "hips":
      hands = [new THREE.Vector3(-tW * 0.4, tH * 0.42, 0.06), new THREE.Vector3(tW * 0.4, tH * 0.42, 0.06)];
      armHints = [new THREE.Vector3(-1, 0.2, 0), new THREE.Vector3(1, 0.2, 0)];
      break;
    case "push":
      hands = profile
        ? [new THREE.Vector3(s * A * 0.92, shY - 0.02, -0.05), new THREE.Vector3(s * A * 0.95, shY - 0.1, 0.06)]
        : [new THREE.Vector3(-shX * 0.7, shY - 0.1, 0.3), new THREE.Vector3(shX * 0.7, shY - 0.1, 0.3)];
      armHints = [new THREE.Vector3(0, -1, 0), new THREE.Vector3(0, -1, 0)];
      break;
    case "up":
      // Kollar başın dışından kalksın (büyük kafa yüzü kapatmasın).
      hands = [new THREE.Vector3(-shX - A * 0.66, shY + A * 0.7, 0.05), new THREE.Vector3(shX + A * 0.66, shY + A * 0.7, 0.06)];
      armHints = [new THREE.Vector3(-1, 0, 0), new THREE.Vector3(1, 0, 0)];
      break;
    case "wave":
      hands = [
        new THREE.Vector3(-shX - 0.05, shY - A * 0.9, 0.05),
        new THREE.Vector3(shX + A * 0.35 + wob * 3, shY + A * 0.8, 0.06),
      ];
      armHints = [new THREE.Vector3(-1, 0, 0), new THREE.Vector3(1, 0, 0)];
      break;
    case "flail": {
      const a = Math.sin(frame * 1.3) * 0.25;
      hands = [
        new THREE.Vector3(-shX - A * 0.55, shY + A * (0.55 + a), 0.05),
        new THREE.Vector3(shX + A * 0.55, shY + A * (0.55 - a), 0.06),
      ];
      armHints = [new THREE.Vector3(-1, -0.4, 0), new THREE.Vector3(1, -0.4, 0)];
      break;
    }
    case "target": {
      // El kilidi: dünya hedefini üst gövde yerel uzayına çevir.
      const tg = state.hands ?? [state.pos, state.pos];
      hands = tg.map((p, i) => {
        const v = new THREE.Vector3(...p).applyMatrix4(worldToUpper);
        v.z = i === 0 ? -0.05 : 0.07;
        return v;
      });
      armHints = [new THREE.Vector3(-s || -1, -1, 0), new THREE.Vector3(-s || 1, -1, 0)];
      // Baş üstüne uzanan kollar büyük kafanın arkasından geçsin (yüzü kapatmasın).
      if (hands.every((h) => h.y > shY + 0.15)) {
        hands.forEach((h) => (h.z = -0.04));
        shoulders.forEach((sh) => (sh.z = -0.04));
      }
      break;
    }
    default: {
      const hx = profile ? shX + 0.02 : tW * 0.5 + 0.04;
      const sway = Math.sin(frame * 0.08) * 0.02;
      hands = [
        new THREE.Vector3(-hx + sway, shY - A * 0.97, profile ? -0.05 : 0.05),
        new THREE.Vector3(hx + sway, shY - A * 0.97, 0.06),
      ];
    }
  }

  // --- kart boyutları
  const headSize = spec.headD / ((2 * HEAD_R) / 512);
  const headCenterY = tH + spec.headD * 0.4;
  const headPlaneY = headCenterY + ((HEAD_CY - 256) / 512) * headSize;

  const torsoMat = getMat(torsoTex);
  const headMat = getMat(headTex);
  const limbMat = INK_MAT;
  const hipJoints = feet.map((_, i) => new THREE.Vector3(i === 0 ? -hipX : hipX, hipY + 0.03, i === 0 ? -0.03 : 0.03));

  // zemin gölgesi (dünya uzayında)
  const lift = state.pos[1];
  const shadowR = tW * 0.55 * (state.legs === "sit" ? 1.5 : 1) * Math.max(0.4, 1 - lift * 0.3);

  return (
    <>
      <mesh
        geometry={DISC}
        material={SHADOW_MAT}
        position={[state.pos[0], 0.012, state.pos[2]]}
        rotation={[-Math.PI / 2, 0, 0]}
        scale={[shadowR, shadowR * 0.5, 1]}
        renderOrder={1}
      />
      <group position={state.pos} rotation={[0, bb, 0]}>
        {/* bacaklar (gövdenin arkasında) */}
        {feet.map((f, i) => (
          <Limb
            key={`leg${i}`}
            root={hipJoints[i]}
            target={f}
            len={L}
            hint={state.legs === "sit" ? new THREE.Vector3(0, 1, 0) : legHint}
            r={spec.limbR * 1.15}
            mat={limbMat}
            end="foot"
            s={profile ? s : 0}
          />
        ))}
        <group position={[0, hipY, 0]} rotation={[0, 0, leanZ]} scale={[sx, sq, 1]}>
          <mesh geometry={PLANE} material={torsoMat} position={[0, tH / 2, 0]} scale={[tW * flip, tH, 1]} />
          <mesh geometry={PLANE} material={headMat} position={[0, headPlaneY, 0.02]} scale={[headSize * flip, headSize, 1]} />
          {hands.map((h, i) => (
            <Limb
              key={`arm${i}`}
              root={shoulders[i]}
              target={h}
              len={A}
              hint={armHints[i]}
              r={spec.limbR}
              mat={limbMat}
              end="hand"
              s={0}
            />
          ))}
        </group>
      </group>
    </>
  );
};

/** Çizimde kullanılan sabitleri de dışa açalım (sahne yönetmeni el kilidi için). */
export const rigMetrics = (spec: CharacterSpec) => ({
  shoulderY: spec.legLen * 0.98 + spec.torsoH * 0.84,
  reach: spec.legLen * 0.98 + spec.torsoH * 0.84 + spec.armLen * 0.92,
});
