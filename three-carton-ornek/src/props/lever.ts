// Kahraman nesne: gerçek kaldıraç. Tüm hareket ilerleme değerinden (0..1) deterministik hesaplanır.
//
//   moment dengesi:  F_çırak × L_uzun  =  F_taş_kenarı × L_kısa
//   35 kg × 3,2 m  =  140 kg × 0,8 m   (oran 4:1)
//   Taş 280 kg; uzak alt kenarı üstünde devrildiği için yakın kenarı ağırlığın yarısını (140 kg) taşır.
export const STONE = {
  massKg: 280,
  w: 1.6,
  h: 1.3,
  d: 1.2,
  nearX: 0.8, // yakın (sol) alt kenar
  farX: 2.4, // dönme ekseni (sağ alt kenar)
};
export const HERO_KG = 35;
export const BARREL = { x: 0.21, r: 0.17, len: 0.5 };
export const PLANK = { len: 4.0, thick: 0.08, depth: 0.26, short: 0.8, long: 3.2 };
export const FULCRUM: [number, number, number] = [BARREL.x, BARREL.r * 2 + PLANK.thick / 2, 0];

// Başlangıç: kısa uç zeminde (taşın altında). Bitiş: uzun uç zemine değiyor.
export const ALPHA_START = Math.asin((FULCRUM[1] - PLANK.thick / 2) / PLANK.short);
export const ALPHA_END = -Math.asin((FULCRUM[1] - PLANK.thick / 2 - 0.02) / PLANK.long);

export interface LeverState {
  alpha: number; // + = uzun uç yukarıda
  rotZ: number; // kalas grubunun z dönüşü
  center: [number, number, number]; // kalas merkezinin dünya konumu
  longEnd: [number, number, number];
  shortEnd: [number, number, number];
  grip: (alongFromLongEnd: number) => [number, number, number]; // kalasın üst yüzünde nokta
  stoneLift: number; // taşın yakın kenarının yükselmesi (m)
  stoneTilt: number; // taşın uzak kenar etrafındaki dönüşü (rad)
}

export function solveLever(effortProgress: number): LeverState {
  const p = Math.min(1, Math.max(0, effortProgress));
  const alpha = ALPHA_START + (ALPHA_END - ALPHA_START) * p;
  const [fx, fy, fz] = FULCRUM;
  const c = Math.cos(alpha);
  const s = Math.sin(alpha);
  const longEnd: [number, number, number] = [fx - c * PLANK.long, fy + s * PLANK.long, fz];
  const shortEnd: [number, number, number] = [fx + c * PLANK.short, fy - s * PLANK.short, fz];
  const off = (PLANK.long - PLANK.short) / 2; // merkez uzun tarafa doğru kayık
  const center: [number, number, number] = [fx - c * off, fy + s * off, fz];
  const grip = (d: number): [number, number, number] => [
    longEnd[0] + c * d - s * (PLANK.thick / 2),
    longEnd[1] - s * d + c * (PLANK.thick / 2),
    fz,
  ];
  // Kısa ucun üst yüzü taşın yakın kenarını kaldırır.
  const tipTop = shortEnd[1] + PLANK.thick / 2;
  const tipTop0 = FULCRUM[1] - Math.sin(ALPHA_START) * PLANK.short + PLANK.thick / 2;
  const stoneLift = Math.max(0, tipTop - tipTop0);
  const stoneTilt = Math.asin(Math.min(0.9, stoneLift / STONE.w));
  return { alpha, rotZ: -alpha, center, longEnd, shortEnd, grip, stoneLift, stoneTilt };
}

/** Moment kontrolü (diyagram ve test için). */
export const torqueCheck = () => ({
  heroTorque: HERO_KG * PLANK.long,
  edgeLoadKg: STONE.massKg / 2,
  stoneTorque: (STONE.massKg / 2) * PLANK.short,
});
