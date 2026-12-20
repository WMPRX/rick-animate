// Çekim listesi: her çekim bir kelimeye kilitlidir (PREPRO.md "Lands On" sütunu).
// Kamera sakin kalır: çekim içinde yalnızca yavaş doğrusal itme/kayma, sarsıntı yok.
import * as THREE from "three";
import { easeInOut, lerp3 } from "../acting/curves";
import { FPS, clock } from "../timing/wordAnchors";

type V = [number, number, number];
export interface Shot {
  id: string;
  at: [string, string, number?] | null; // null = kare 0
  from: { pos: V; target: V };
  to?: { pos: V; target: V };
  fov: number;
  note: string;
}

export const SHOTS: Shot[] = [
  { id: "S01", at: null, from: { pos: [-0.9, 2.9, 8.2], target: [2.6, 1.15, 0] }, to: { pos: [-0.5, 2.7, 7.2], target: [2.7, 1.2, 0] }, fov: 42, note: "Geniş: üç dev taşı itiyor" },
  { id: "S02", at: ["omuz", "L1"], from: { pos: [1.15, 2.25, 3.0], target: [3.0, 1.75, -0.1] }, to: { pos: [1.3, 2.2, 2.7], target: [3.0, 1.75, -0.1] }, fov: 40, note: "Yakın: kaptanın zorlanan yüzü" },
  { id: "S03", at: ["Taş", "L2"], from: { pos: [6.6, 0.55, 5.4], target: [3.0, 0.85, 0.1] }, to: { pos: [6.3, 0.55, 5.0], target: [3.0, 0.85, 0.1] }, fov: 42, note: "Alçak açı: botlar kayıyor, taş yerinde" },
  { id: "S04", at: ["kıpırdamadı", "L2"], from: { pos: [0.6, 1.7, 7.2], target: [2.6, 1.15, 0] }, to: { pos: [0.9, 1.7, 6.5], target: [2.6, 1.15, 0] }, fov: 42, note: "Orta: taş kıpırdamıyor" },
  { id: "S05", at: ["Halat", "L3"], from: { pos: [0.6, 1.9, 7.4], target: [4.3, 1.0, 0.2] }, to: { pos: [0.9, 1.8, 6.8], target: [4.3, 1.0, 0.2] }, fov: 42, note: "Geniş: halatla çekiş" },
  { id: "S06", at: ["gerildi", "L3"], from: { pos: [2.2, 1.7, 4.6], target: [3.7, 1.0, 0.2] }, to: { pos: [2.35, 1.65, 4.2], target: [3.7, 1.0, 0.2] }, fov: 40, note: "Orta: gergin halat titriyor, yüzler zorlanıyor" },
  { id: "S07", at: ["koptu", "L3"], from: { pos: [1.0, 2.0, 8.2], target: [4.7, 0.75, 0.2] }, fov: 42, note: "Geniş: halat kopar, devler düşer" },
  { id: "S08", at: ["çırak", "L4"], from: { pos: [-2.2, 0.5, 4.6], target: [-5.6, 1.15, 0] }, to: { pos: [-1.6, 0.55, 4.4], target: [-3.8, 1.15, 0] }, fov: 42, note: "Alçak açı: çırak kalasla giriyor" },
  { id: "S09", at: ["kalas", "L5"], from: { pos: [-1.9, 1.6, 5.4], target: [-3.1, 1.2, 0] }, to: { pos: [-2.1, 1.6, 5.0], target: [-3.1, 1.25, 0] }, fov: 42, note: "Orta: uzun kalası gösteriyor" },
  { id: "S10", at: ["Kalası", "L6"], from: { pos: [-5.2, 1.8, 6.2], target: [-0.6, 0.7, 0] }, to: { pos: [-4.9, 1.75, 5.8], target: [-0.6, 0.7, 0] }, fov: 42, note: "Çapraz geniş: kalası fıçıya taşıyor" },
  { id: "S11", at: ["üstüne", "L6"], from: { pos: [-0.7, 0.95, 3.3], target: [0.5, 0.38, 0] }, to: { pos: [-0.6, 0.92, 3.1], target: [0.5, 0.38, 0] }, fov: 42, note: "Yakın: kalas fıçıya oturur, ucu taşın altında" },
  { id: "S12", at: ["yatırdı", "L6"], from: { pos: [-1.2, 1.3, 5.6], target: [-2.2, 1.15, 0] }, fov: 42, note: "Orta: çırak uca yürür, çömelir, zıplar" },
  { id: "S13", at: ["asıldı", "L7"], from: { pos: [-7.5, 1.8, 6.5], target: [-0.8, 0.9, 0] }, to: { pos: [-7.1, 1.75, 6.1], target: [-0.8, 0.9, 0] }, fov: 42, note: "Çapraz geniş: tüm kaldıraç, çırak asılıyor" },
  { id: "S14", at: ["taş", "L8"], from: { pos: [3.6, 0.45, 4.4], target: [0.4, 0.8, 0] }, to: { pos: [3.45, 0.5, 4.1], target: [0.4, 0.85, 0] }, fov: 42, note: "Alçak açı: taş yerden kalkar" },
  { id: "S15", at: ["Devlerin", "L9"], from: { pos: [2.2, 1.15, 3.6], target: [5.0, 0.75, 0.3] }, to: { pos: [2.4, 1.1, 3.3], target: [5.0, 0.75, 0.3] }, fov: 42, note: "Devlerin şaşkın yüzleri" },
  { id: "S16", at: ["Sır", "L10"], from: { pos: [-0.25, 1.15, 13.4], target: [-0.25, 0.85, 0] }, fov: 42, note: "Diyagram: uzun kol / kısa kol (yan görünüş, ölçüler doğru)" },
  { id: "S17", at: ["Bana", "L11"], from: { pos: [-9.0, 2.6, 8.0], target: [0.3, 1.0, 0] }, to: { pos: [-10.2, 3.4, 9.2], target: [0.4, 1.2, 0] }, fov: 46, note: "Final: herkes kutluyor, yavaş geri çekiliş" },
];

const startFrame = (s: Shot) => (s.at ? clock.frameAt(s.at[0], s.at[1], s.at[2] ?? 0) : 0);

export function shotAt(frame: number, total: number) {
  let idx = 0;
  for (let i = 0; i < SHOTS.length; i++) if (frame >= startFrame(SHOTS[i])) idx = i;
  const shot = SHOTS[idx];
  const a = startFrame(shot);
  const b = idx + 1 < SHOTS.length ? startFrame(SHOTS[idx + 1]) : total;
  const t = easeInOut((frame - a) / Math.max(1, b - a));
  const to = shot.to ?? shot.from;
  return {
    shot,
    index: idx,
    pos: lerp3(shot.from.pos, to.pos, t),
    target: lerp3(shot.from.target, to.target, t),
    fov: shot.fov,
  };
}

/** Bindirmeler için aynı kamerayla dünya -> ekran izdüşümü. */
export function projector(cam: ReturnType<typeof shotAt>, width: number, height: number) {
  const c = new THREE.PerspectiveCamera(cam.fov, width / height, 0.1, 400);
  c.position.set(...cam.pos);
  c.lookAt(...cam.target);
  c.updateMatrixWorld();
  c.updateProjectionMatrix();
  return (p: [number, number, number]) => {
    const v = new THREE.Vector3(...p).project(c);
    return [(v.x * 0.5 + 0.5) * width, (-v.y * 0.5 + 0.5) * height] as [number, number];
  };
}

export const SHOT_FPS = FPS;
