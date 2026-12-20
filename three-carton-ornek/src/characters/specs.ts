// Karakterler küçük veri nesneleridir. Bir alanı değiştirmek yeni bir arka plan karakteri üretir;
// çizgi kalınlığı ve oranlar aynı kalır. Görsel kaynak: assets/characters/*-turnaround-ref.jpg
export type Kind = "captain" | "blacksmith" | "hero";
export type Expr = "neutral" | "strain" | "shock" | "happy" | "confident" | "angry" | "dazed";

export interface CharacterSpec {
  id: string;
  kind: Kind;
  role: "hero" | "crowd" | "rival";
  legLen: number;
  torsoW: number;
  torsoH: number;
  headD: number;
  armLen: number;
  limbR: number;
  outfitColor: string; // ana kıyafet
  accentColor: string; // kuşak / önlük
  stripeColor?: string;
  faceTone: string;
}

export const FACE = "#fcfbf7";
export const INK = "#141414";

/** Liman Kaptanı — harbor-captain-turnaround-ref.jpg */
export const CAPTAIN: CharacterSpec = {
  id: "captain",
  kind: "captain",
  role: "rival",
  legLen: 0.8,
  torsoW: 1.42,
  torsoH: 1.05,
  headD: 0.78,
  armLen: 0.98,
  limbR: 0.034,
  outfitColor: "#f3f1ea",
  stripeColor: "#24345c",
  accentColor: "#c8403a",
  faceTone: FACE,
};

/** Aynı veri, tek alan farkıyla ikinci kaptan (bordo çizgili, yeşil kuşaklı). */
export const CAPTAIN_2: CharacterSpec = {
  ...CAPTAIN,
  id: "captain2",
  stripeColor: "#6b2537",
  accentColor: "#3f7d4f",
  legLen: 0.74,
  torsoW: 1.3,
};

/** Demirci Kadın — blacksmith-woman-turnaround-ref.jpg */
export const BLACKSMITH: CharacterSpec = {
  id: "blacksmith",
  kind: "blacksmith",
  role: "crowd",
  legLen: 0.62,
  torsoW: 1.02,
  torsoH: 0.98,
  headD: 0.76,
  armLen: 0.86,
  limbR: 0.033,
  outfitColor: "#e9dcc0",
  accentColor: "#6e4526",
  faceTone: FACE,
};

/** Kahraman Çırak — hero-apprentice-turnaround-ref.jpg (yetişkinlerin ~yarısı boyunda) */
export const HERO: CharacterSpec = {
  id: "hero",
  kind: "hero",
  role: "hero",
  legLen: 0.36,
  torsoW: 0.58,
  torsoH: 0.48,
  headD: 0.6,
  armLen: 0.44,
  limbR: 0.024,
  outfitColor: "#2f6fe0",
  accentColor: "#f2b632",
  faceTone: FACE,
};

export const CAST = [CAPTAIN, CAPTAIN_2, BLACKSMITH, HERO];
