// Seslendirme olmadığı için kelime zamanları senaryodaki satır aralıklarından üretilir.
// Gerçek bir seslendirme eklenirse bu dosyanın yerine ElevenLabs/WhisperX hizalama çıktısı konur;
// aynı biçimde (line, word, occurrence, start, end) olduğu sürece tüm sahne kendini yeniden hizalar.
import { readFileSync, writeFileSync } from "node:fs";
const lines = JSON.parse(readFileSync(new URL("../src/timing/script.json", import.meta.url)));
const out = [];
for (const l of lines) {
  const words = l.text.split(/\s+/).filter(Boolean);
  const weights = words.map((w) => w.replace(/[^\p{L}\p{N}]/gu, "").length + 2);
  const total = weights.reduce((a, b) => a + b, 0);
  const gap = 0.05;
  const span = l.end - l.start - gap * (words.length - 1);
  let t = l.start;
  const seen = {};
  words.forEach((w, i) => {
    const d = (span * weights[i]) / total;
    const key = w.replace(/[^\p{L}\p{N}]/gu, "").toLocaleLowerCase("tr-TR");
    seen[key] = (seen[key] ?? 0) + 1;
    out.push({ line: l.line, word: w, occurrence: seen[key], start: +t.toFixed(3), end: +(t + d).toFixed(3) });
    t += d + gap;
  });
}
writeFileSync(new URL("../src/timing/timestamps.json", import.meta.url), JSON.stringify(out, null, 1));
console.log(`${out.length} kelime yazıldı`);
