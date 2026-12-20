// Yönetmen: her karede tüm oyuncu ve nesne durumlarını kelime saatinden hesaplar.
// Hiçbir yerde sabit saniye yoktur; her olay bir kelimeye (ve küçük bir ofsete) bağlıdır.
import { ActorState, Vec3 } from "../characters/CharacterRig";
import { BLACKSMITH, CAPTAIN, CAPTAIN_2, CharacterSpec, HERO } from "../characters/specs";
import {
  breathe,
  clamp01,
  easeIn,
  easeInOut,
  easeOut,
  lerp,
  lerp3,
  settle,
  strainJitter,
  threeBeatEffort,
} from "../acting/curves";
import { FPS, clock } from "../timing/wordAnchors";
import { ALPHA_START, FULCRUM, LeverState, PLANK, STONE, solveLever } from "../props/lever";
import { PlankPose } from "../props/Props";

const T = (w: string, line: string, off = 0) => clock.stamp(w, line).start + off;
const between = (s: number, a: number, b: number) => clamp01((s - a) / Math.max(1e-3, b - a));

export const K = {
  omuz: T("omuz", "L1"),
  tas: T("Taş", "L2"),
  kipir: T("kıpırdamadı", "L2"),
  halat: T("Halat", "L3"),
  gerildi: T("gerildi", "L3"),
  koptu: T("koptu", "L3"),
  cirak: T("çırak", "L4"),
  elinde: T("Elinde", "L5"),
  kalas: T("kalas", "L5"),
  kalasi: T("Kalası", "L6"),
  ficinin: T("fıçının", "L6"),
  ustune: T("üstüne", "L6"),
  yatirdi: T("yatırdı", "L6"),
  zipladi: T("Zıpladı", "L7"),
  asildi: T("asıldı", "L7"),
  tasL8: T("taş", "L8"),
  kalkti: T("kalktı", "L8"),
  devlerin: T("Devlerin", "L9"),
  acik: T("açık", "L9"),
  sir: T("Sır", "L10"),
  kaldirac: T("kaldıraçta", "L10"),
  uzun: T("uzun", "L10"),
  kucuk: T("küçük", "L10"),
  bana: T("Bana", "L11"),
  dunyayi: T("dünyayı", "L11"),
};

const metrics = (spec: CharacterSpec) => ({
  hip: spec.legLen * 0.98,
  shoulder: spec.legLen * 0.98 + spec.torsoH * 0.84,
  hangOffset: spec.legLen * 0.98 + spec.torsoH * 0.84 + spec.armLen * 0.9,
});

export interface Scene {
  actors: { spec: CharacterSpec; state: ActorState }[];
  plank: PlankPose;
  lever: LeverState;
  stoneTilt: number;
  stoneJitter: number;
  ropes: Vec3[][];
  dust: { at: Vec3; t: number; spread: number; seed: number }[];
  leverProgress: number;
}

// ------------------------------------------------------------------ kaldıraç ilerlemesi
export function leverProgress(s: number) {
  const grab = K.zipladi + 0.32;
  let p = 0.05 * easeOut(between(s, grab, grab + 0.2));
  const u = between(s, K.asildi, K.kalkti + 0.08);
  if (u > 0) {
    // zorlanma (yavaş) -> kalkış (hızlı, "kalktı" kelimesine iner)
    const slow = 0.22 * easeInOut(Math.min(1, u / 0.62));
    const fast = u > 0.62 ? 0.73 * easeOut((u - 0.62) / 0.38) : 0;
    p = 0.05 + slow + fast;
    if (u < 0.62) p += strainJitter(s * FPS, 0.008, 1);
  }
  if (s > K.kalkti + 0.08) p = 1 - 0.035 * Math.abs(settle(between(s, K.kalkti + 0.08, K.kalkti + 0.7), 2.5, 4));
  return clamp01(p);
}

// ------------------------------------------------------------------ üçlü (kaptanlar + demirci)
const TRIO = [
  { spec: CAPTAIN, push: [3.22, 0, -0.32] as Vec3, rope: [3.75, 0, 0.05] as Vec3, seed: 0 },
  { spec: BLACKSMITH, push: [3.05, 0, 0.22] as Vec3, rope: [4.6, 0, 0.3] as Vec3, seed: 1.7 },
  { spec: CAPTAIN_2, push: [3.18, 0, 0.72] as Vec3, rope: [5.45, 0, 0.55] as Vec3, seed: 3.1 },
];
const ROPE_A: Vec3 = [STONE.farX + 0.03, 0.85, 0.2];
const ROPE_B: Vec3 = [6.5, 1.22, 0.6];
const ropeAt = (x: number): Vec3 => {
  const u = (x - ROPE_A[0]) / (ROPE_B[0] - ROPE_A[0]);
  return lerp3(ROPE_A, ROPE_B, u);
};

function trioState(i: number, s: number, f: number): ActorState {
  const { spec, push, rope, seed } = TRIO[i];
  const m = metrics(spec);
  const facingStone = -Math.PI / 2;
  const jit = strainJitter(f, 0.03, seed);

  if (s < K.halat) {
    // İtme: eller taşın yüzüne kilitli.
    const eff = threeBeatEffort(between(s, -0.4 + seed * 0.05, 0.9 + seed * 0.05));
    const slip = 0.18 * easeInOut(between(s, K.tas, K.tas + 0.5)) + 0.08 * easeInOut(between(s, K.tas + 0.9, K.tas + 1.2));
    const pos: Vec3 = [push[0] + slip, 0, push[2]];
    const handY = m.shoulder * 0.93;
    return {
      pos,
      yaw: facingStone,
      lean: Math.max(0.15, eff.lean * 0.75) + jit,
      squash: eff.squash * (1 + jit * 0.3),
      expr: s < K.omuz - 0.6 ? "angry" : "strain",
      arms: "target",
      hands: [
        [STONE.farX + 0.02, handY + 0.06, push[2] - 0.12],
        [STONE.farX + 0.02, handY - 0.08, push[2] + 0.12],
      ],
      legs: "brace",
    };
  }
  if (s < K.koptu) {
    // Halat çekme: geriye yaslanma, eller halata kilitli.
    const eff = threeBeatEffort(between(s, K.halat - 0.1, K.gerildi + 0.3));
    const pos: Vec3 = [rope[0], 0, rope[2]];
    return {
      pos,
      yaw: facingStone,
      lean: -0.12 - Math.max(0, eff.lean) * 0.6 + jit,
      squash: 1 + jit * 0.3,
      expr: "strain",
      arms: "target",
      hands: [ropeAt(rope[0] - 0.45), ropeAt(rope[0] - 0.7)].map((p) => [p[0], p[1], p[2]] as Vec3) as [Vec3, Vec3],
      legs: "pull",
    };
  }
  const sitPos: Vec3 = [rope[0] + 0.6, 0, rope[2]];
  if (s < K.bana) {
    // Kopma: geriye savrulma ve popo üstü oturma.
    const u = between(s, K.koptu, K.koptu + 0.32);
    const landed = s >= K.koptu + 0.32;
    const pos: Vec3 = [lerp(rope[0], sitPos[0], easeOut(u)), landed ? 0 : Math.sin(u * Math.PI) * 0.12, rope[2]];
    const bounce = settle(between(s, K.koptu + 0.32, K.koptu + 0.95), 2, 4.5);
    const shocked = s >= K.acik;
    const pop = shocked ? settle(between(s, K.acik, K.acik + 0.5), 2, 5) : 0;
    return {
      pos,
      yaw: facingStone,
      lean: landed ? -0.12 + 0.05 * Math.sin(f * 0.07 + seed) : lerp(-0.4, -0.95, u),
      squash: landed ? 1 + bounce * 0.16 + pop * 0.12 : 1,
      expr: !landed ? "shock" : shocked ? "shock" : "dazed",
      arms: landed ? (shocked ? "up" : "hang") : "flail",
      legs: landed ? "sit" : "pull",
    };
  }
  // Ayağa kalkıp sevinme.
  const u = between(s, K.bana + i * 0.08, K.bana + 0.45 + i * 0.08);
  const standing = u >= 0.5;
  const hop = standing ? 0.07 * Math.max(0, Math.sin(f * 0.32 + seed * 2)) : 0;
  return {
    pos: [lerp(sitPos[0], sitPos[0] - 0.6, u), (u > 0 && u < 1 ? Math.sin(u * Math.PI) * 0.22 : 0) + hop, sitPos[2]],
    yaw: lerp(facingStone, -0.6 + i * 0.25, easeInOut(u)),
    lean: 0,
    squash: (standing ? 1 + 0.12 * settle(between(s, K.bana + 0.45, K.bana + 1.0), 2, 5) : 0.9) * breathe(f, seed),
    expr: "happy",
    arms: standing ? "up" : "hang",
    legs: standing ? "stand" : "sit",
  };
}

// ------------------------------------------------------------------ çırak (kahraman)
const HERO_Z = 0.2;
const CARRY_Y = 0.5;

function heroState(s: number, f: number, lever: LeverState): ActorState {
  const m = metrics(HERO);
  const hidden: ActorState = { pos: [-12, 0, HERO_Z], yaw: Math.PI / 2, lean: 0, squash: 1, expr: "confident", arms: "hang", legs: "stand", visible: false };
  const walkIn0 = K.cirak - 0.35;
  const walkIn1 = K.elinde + 0.35;
  if (s < walkIn0) return hidden;

  const carryHands = (cx: number, cy: number): [Vec3, Vec3] => [
    [cx - 0.2, cy + PLANK.thick / 2, 0],
    [cx + 0.2, cy + PLANK.thick / 2, 0],
  ];

  if (s < K.kalasi) {
    // Yürüyerek gelir, kalası başının üstünde taşır; "kalas" kelimesinde kaldırıp gösterir.
    const u = between(s, walkIn0, walkIn1);
    const x = lerp(-7.8, -3.2, u);
    const walking = u < 1;
    const hoist = threeBeatEffort(between(s, K.kalas - 0.15, K.kalas + 0.55));
    const hoistY = s > K.kalas - 0.15 ? Math.max(0, hoist.lean) * 0.5 : 0;
    const y = CARRY_Y + hoistY + (walking ? Math.abs(Math.sin(u * 22)) * 0.03 : 0);
    return {
      pos: [x, 0, HERO_Z],
      yaw: walking ? Math.PI / 2 : lerp(Math.PI / 2, 0.45, easeInOut(between(s, walkIn1, walkIn1 + 0.35))),
      lean: walking ? 0.08 : 0,
      squash: s > K.kalas - 0.15 ? hoist.squash : 1,
      expr: "confident",
      arms: "target",
      hands: carryHands(x, y),
      legs: walking ? "walk" : "stand",
      phase: u * 22,
    };
  }
  const setX = FULCRUM[0] - Math.cos(ALPHA_START) * ((PLANK.long - PLANK.short) / 2) - 0.05;
  if (s < K.yatirdi) {
    // Kalası fıçının üstüne taşır ve yatırır.
    const u = between(s, K.kalasi, K.ficinin + 0.15);
    const x = lerp(-3.2, setX, easeInOut(u));
    const pl = plankPose(s, lever);
    const c = pl.center;
    const hands: [Vec3, Vec3] = [
      [c[0] - 0.15 * Math.cos(pl.rotZ), c[1] - 0.15 * Math.sin(pl.rotZ) - 0.04, 0],
      [c[0] + 0.15 * Math.cos(pl.rotZ), c[1] + 0.15 * Math.sin(pl.rotZ) - 0.04, 0],
    ];
    return {
      pos: [x, 0, HERO_Z],
      yaw: Math.PI / 2,
      lean: u < 1 ? 0.1 : 0.25 * easeOut(between(s, K.ficinin + 0.15, K.ustune + 0.12)),
      squash: 1,
      expr: "confident",
      arms: "target",
      hands,
      legs: u < 1 ? "walk" : "brace",
      phase: u * 10,
    };
  }
  const grip0 = lever.grip(0.22);
  const jumpX = solveLever(0).grip(0.27)[0];
  if (s < K.zipladi) {
    // Uzun uca geri yürür, sonra çömelir (dip).
    const u = between(s, K.yatirdi, K.zipladi - 0.22);
    const x = lerp(setX, jumpX, easeInOut(u));
    const dip = between(s, K.zipladi - 0.22, K.zipladi);
    return {
      pos: [x, 0, HERO_Z],
      yaw: u < 1 ? -Math.PI / 2 : 0,
      lean: 0,
      squash: 1 - 0.18 * easeOut(dip),
      expr: "confident",
      arms: dip > 0 ? "up" : "hang",
      legs: u < 1 ? "walk" : dip > 0 ? "crouch" : "stand",
      phase: u * 9,
    };
  }
  // Eller başın üstünde kavrasın: kısa kollar çizgi film gibi esner (baş, kol boyundan uzun).
  const hangOffset = m.shoulder + HERO.headD * 1.25;
  const hangPos = (): Vec3 => [grip0[0] - 0.02, Math.max(0, grip0[1] - hangOffset), HERO_Z];
  const hopOn = K.kalkti + 0.3;
  if (s < hopOn) {
    // Zıplar (slam), uca asılır, ağırlığıyla kaldıracı indirir (tremble).
    const u = between(s, K.zipladi, K.zipladi + 0.32);
    const hp = hangPos();
    const y = u < 1 ? lerp(0, hp[1], easeOut(u)) + Math.sin(u * Math.PI) * 0.18 : hp[1];
    const caught = u >= 0.75;
    const straining = s >= K.asildi - 0.1 && s < K.kalkti;
    const jit = straining ? strainJitter(f, 0.04, 2) : 0;
    return {
      pos: [lerp(jumpX, hp[0], u), y, HERO_Z],
      yaw: 0,
      lean: 0,
      squash: (u < 1 ? 1 + 0.15 * Math.sin(u * Math.PI) : 1) + jit,
      expr: s >= K.kalkti ? "happy" : straining ? "strain" : "confident",
      arms: caught ? "target" : "up",
      hands: [lever.grip(0.14), lever.grip(0.3)],
      legs: y > 0.04 ? "dangle" : "crouch",
    };
  }
  // Kaldıracın ucuna çıkar, eller belde: ağırlığı kaldıracı aşağıda tutar.
  const top = lever.grip(0.28);
  const u = between(s, hopOn, hopOn + 0.35);
  const hp = hangPos();
  const wave = s >= K.dunyayi;
  return {
    pos: [lerp(hp[0], top[0], u), lerp(hp[1], top[1], easeOut(u)) + Math.sin(u * Math.PI) * 0.25, HERO_Z * (1 - u) + 0.02],
    yaw: lerp(0, 0.25, u),
    lean: 0,
    squash: (u >= 1 ? 1 + 0.1 * settle(between(s, hopOn + 0.35, hopOn + 0.9), 2, 5) : 1) * breathe(f, 4),
    expr: s >= K.sir ? "confident" : "happy",
    arms: wave ? "wave" : "hips",
    legs: "stand",
  };
}

// ------------------------------------------------------------------ kalas pozu
export function plankPose(s: number, lever: LeverState): PlankPose {
  const walkIn0 = K.cirak - 0.35;
  if (s < walkIn0) return { center: [-20, 0, 0], rotZ: 0, visible: false };
  if (s < K.kalasi) {
    const u = between(s, walkIn0, K.elinde + 0.35);
    const x = lerp(-7.8, -3.2, u);
    const hoist = threeBeatEffort(between(s, K.kalas - 0.15, K.kalas + 0.55));
    const hoistY = s > K.kalas - 0.15 ? Math.max(0, hoist.lean) * 0.5 : 0;
    const y = CARRY_Y + hoistY + (u < 1 ? Math.abs(Math.sin(u * 22)) * 0.03 : 0);
    return { center: [x, y + 0.04, 0], rotZ: 0.03 * Math.sin(s * 5), visible: true };
  }
  const start = solveLever(0);
  const setX = start.center[0] - 0.05;
  const carry = between(s, K.kalasi, K.ficinin + 0.15);
  const drop = between(s, K.ficinin + 0.15, K.ustune + 0.12);
  if (drop <= 0) {
    return { center: [lerp(-3.2, setX, easeInOut(carry)), CARRY_Y + 0.04, 0], rotZ: 0.02 * Math.sin(s * 6), visible: true };
  }
  if (drop < 1) {
    const e = easeIn(drop);
    return {
      center: lerp3([setX, CARRY_Y + 0.04, 0], start.center, e),
      rotZ: lerp(0, start.rotZ, e),
      visible: true,
    };
  }
  // Fıçıya oturdu: artık kaldıraç çözümü belirler (+ küçük oturma sekmesi).
  const bounce = 0.05 * settle(between(s, K.ustune + 0.12, K.ustune + 0.7), 2.5, 4.5);
  return { center: lever.center, rotZ: lever.rotZ + bounce * (s < K.zipladi ? 1 : 0), visible: true };
}

// ------------------------------------------------------------------ halat
function ropes(s: number, f: number, actors: ActorState[]): Vec3[][] {
  if (s < K.halat) return [];
  const n = 12;
  if (s < K.koptu) {
    const tension = between(s, K.gerildi - 0.15, K.gerildi + 0.25);
    const amp = 0.012 + 0.03 * tension;
    const pts: Vec3[] = [];
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      const p = lerp3(ROPE_A, ROPE_B, u);
      const sag = (1 - tension) * 0.12 * Math.sin(u * Math.PI);
      p[1] += -sag + amp * Math.sin(u * Math.PI) * Math.sin(f * 2.6 + u * 9);
      pts.push(p);
    }
    return [pts];
  }
  // Koptu: taş tarafı sarkar, çekenler tarafı yere düşer.
  const u = between(s, K.koptu, K.koptu + 0.35);
  const brk = lerp3(ROPE_A, ROPE_B, 0.16);
  const a: Vec3[] = [ROPE_A, [ROPE_A[0] + 0.12, lerp(ROPE_A[1] - 0.15, 0.25, u), ROPE_A[2]], [brk[0], lerp(brk[1], 0.04, easeIn(u)), brk[2]]];
  const lap = actors.slice(0, 3).map((st) => [st.pos[0] - 0.35, Math.max(0.05, st.pos[1] + 0.35 * (1 - u) + 0.25), st.pos[2]] as Vec3);
  const b: Vec3[] = [[brk[0] + 0.35 + u * 0.3, lerp(brk[1], 0.04, easeIn(u)), brk[2]], ...lap, [ROPE_B[0] + 0.3, lerp(ROPE_B[1], 0.04, u), ROPE_B[2]]];
  return [a, b];
}

// ------------------------------------------------------------------ sahne
export function direct(frame: number): Scene {
  const s = frame / FPS;
  const p = leverProgress(s);
  const lever = solveLever(p);
  const trio = [0, 1, 2].map((i) => trioState(i, s, frame));
  const hero = heroState(s, frame, lever);
  const plank = plankPose(s, lever);
  const landT = between(s, K.ustune + 0.12, K.ustune + 0.8);
  const fallT = between(s, K.koptu + 0.3, K.koptu + 1.0);
  const stoneLandT = between(s, K.kalkti + 0.05, K.kalkti + 0.7);
  return {
    actors: [
      { spec: CAPTAIN, state: trio[0] },
      { spec: BLACKSMITH, state: trio[1] },
      { spec: CAPTAIN_2, state: trio[2] },
      { spec: HERO, state: hero },
    ],
    plank,
    lever,
    stoneTilt: lever.stoneTilt,
    stoneJitter: s < K.halat ? strainJitter(frame, 0.0015, 0) : 0,
    ropes: ropes(s, frame, trio),
    dust: [
      { at: [lever.shortEnd[0], 0.02, 0.2], t: landT, spread: 0.9, seed: 3 },
      ...trio.map((st, i) => ({ at: [st.pos[0], 0.02, st.pos[2] + 0.2] as Vec3, t: fallT, spread: 1.1, seed: 10 + i })),
      { at: [STONE.nearX + 0.2, 0.02, 0.5], t: stoneLandT, spread: 0.7, seed: 21 },
    ],
    leverProgress: p,
  };
}
