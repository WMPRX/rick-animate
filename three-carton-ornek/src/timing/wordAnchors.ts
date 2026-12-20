import stampsJson from "./timestamps.json";
import scriptJson from "./script.json";

export interface WordStamp {
  line: string;
  word: string;
  occurrence?: number;
  start: number; // saniye
  end: number; // saniye
}

export interface ScriptLine {
  line: string;
  start: number;
  end: number;
  text: string;
}

// Türkçe harfler (ç, ğ, ı, ö, ş, ü) silinmesin diye Unicode sınıfı kullanılır.
export const cleanWord = (w: string) => w.toLocaleLowerCase("tr-TR").replace(/[^\p{L}\p{N}]/gu, "");

export function createWordClock(stamps: WordStamp[], fps = 30) {
  const findStamp = (word: string, line?: string, occurrence = 1): WordStamp => {
    const clean = cleanWord(word);
    const matches = stamps.filter((s) => cleanWord(s.word) === clean && (line ? s.line === line : true));
    const hit = matches[occurrence - 1];
    if (!hit) {
      throw new Error(`Word anchor not found: "${word}" (line=${line ?? "any"}, occ=${occurrence})`);
    }
    return hit;
  };

  return {
    stamp: findStamp,
    /** Kelimenin başladığı kare (+ ofset saniye). */
    frameAt(word: string, line?: string, offsetSec = 0, occurrence = 1): number {
      const s = findStamp(word, line, occurrence);
      return Math.round((s.start + offsetSec) * fps);
    },
    /** Kelimeden başlayan, durationSec süren 0..1 ilerleme. */
    progress(frame: number, word: string, durationSec: number, line?: string, offsetSec = 0): number {
      const startFrame = this.frameAt(word, line, offsetSec);
      const durFrames = Math.max(1, Math.round(durationSec * fps));
      return Math.min(1, Math.max(0, (frame - startFrame) / durFrames));
    },
    /** İki kelime arasındaki 0..1 ilerleme. */
    between(frame: number, a: [string, string, number?], b: [string, string, number?]): number {
      const fa = this.frameAt(a[0], a[1], a[2] ?? 0);
      const fb = this.frameAt(b[0], b[1], b[2] ?? 0);
      return Math.min(1, Math.max(0, (frame - fa) / Math.max(1, fb - fa)));
    },
  };
}

export const FPS = 30;
export const STAMPS = stampsJson as WordStamp[];
export const SCRIPT = scriptJson as ScriptLine[];
export const clock = createWordClock(STAMPS, FPS);
export type WordClock = ReturnType<typeof createWordClock>;
