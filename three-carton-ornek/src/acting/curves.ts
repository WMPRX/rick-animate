// Tüm eğriler deterministiktir: yalnızca t (0..1) veya kare numarası alır.
export const clamp01 = (t: number) => Math.min(1, Math.max(0, t));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: number[], b: number[], t: number): [number, number, number] => [
  lerp(a[0], b[0], t),
  lerp(a[1], b[1], t),
  lerp(a[2], b[2], t),
];
export const easeInOut = (t: number) => {
  const x = clamp01(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const easeOut = (t: number) => 1 - Math.pow(1 - clamp01(t), 3);
export const easeIn = (t: number) => Math.pow(clamp01(t), 3);
/** Sönümlü yay: çarpma sonrası oturma. */
export const settle = (t: number, freq = 3, decay = 5) =>
  Math.sin(clamp01(t) * Math.PI * 2 * freq) * Math.exp(-decay * clamp01(t));

/** Beceri: 3 vuruşlu efor eğrisi (dip -> slam -> tremble). */
export function threeBeatEffort(t: number): { lean: number; squash: number; jitter: number } {
  const clamped = clamp01(t);
  if (clamped < 0.2) {
    const p = clamped / 0.2;
    return { lean: -0.18 * Math.sin(p * Math.PI * 0.5), squash: 1 - 0.08 * p, jitter: 0 };
  }
  if (clamped < 0.45) {
    const p = (clamped - 0.2) / 0.25;
    const e = 1 - Math.pow(1 - p, 3);
    return { lean: -0.18 + 0.63 * e, squash: 0.92 + 0.12 * e, jitter: 0 };
  }
  const p = (clamped - 0.45) / 0.55;
  const jitter = Math.sin(p * Math.PI * 18) * 0.035 * (1 - p * 0.4);
  return { lean: 0.45 + jitter, squash: 1.02 + jitter * 0.5, jitter };
}

/** Uzun süreli zorlanma titremesi (kareye bağlı). */
export const strainJitter = (frame: number, amp = 0.03, seed = 0) =>
  Math.sin(frame * 2.1 + seed) * amp * 0.6 + Math.sin(frame * 3.7 + seed * 2.3) * amp * 0.4;

/** Arka plan karakterleri için nefes alma. */
export const breathe = (frame: number, seed = 0) => 1 + 0.018 * Math.sin(frame * 0.11 + seed);

export function mulberry32(seed: number) {
  return () => {
    let t = (seed += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export interface Placement {
  x: number;
  z: number;
  scale: number;
  rotY: number;
  r: number;
}

export function plant(
  count: number,
  seed: number,
  bounds: { minX: number; maxX: number; minZ: number; maxZ: number },
  isAllowed: (x: number, z: number) => boolean,
): Placement[] {
  const rand = mulberry32(seed);
  const items: Placement[] = [];
  let guard = 0;
  while (items.length < count && guard < count * 20) {
    guard++;
    const x = bounds.minX + rand() * (bounds.maxX - bounds.minX);
    const z = bounds.minZ + rand() * (bounds.maxZ - bounds.minZ);
    if (!isAllowed(x, z)) continue;
    items.push({ x, z, scale: 0.8 + rand() * 0.45, rotY: rand() * Math.PI * 2, r: rand() });
  }
  return items;
}
