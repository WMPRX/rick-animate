# three-carton örneği: "Küçük Çırak ve Koca Taş" (30 sn)

**three-carton** becerisiyle yapılmış sessiz bir dikey kısa film. Three.js ve Remotion kullanır. Çözünürlük 1080x1920, kare hızı 30 fps.

- Video: [`video/three-carton-ornek-30s.mp4`](video/three-carton-ornek-30s.mp4)
- Senaryo ve çekim tablosu: [`PREPRO.md`](PREPRO.md)

## Yapı

| Dosya | İş |
| --- | --- |
| `src/timing/script.json`, `scripts/make-timestamps.mjs` | Senaryo ve kelime zamanları (ses olmadığı için üretilir) |
| `src/timing/wordAnchors.ts` | `frameAt("kelime")` kelime saati (Türkçe harf uyumlu) |
| `src/characters/` | Veri olarak karakterler; 5 açılı 2B-3B kartlar; IK çubuk uzuvlar; el kilidi |
| `src/world/` | Işık önayarları (önce ışık), liman dünyası, `plant()` yerleşimi, mürekkep konturu |
| `src/props/lever.ts` | Kahraman nesne: gerçek kaldıraç hesabı |
| `src/story/director.ts` | Her karedeki oyuncu ve nesne durumu (dip, slam, tremble) |
| `src/camera/shots.ts` | Kelimeye kilitli, sakin kamera çekimleri |
| `src/overlay/` | Kelime kelime altyazı ve 3B'den izdüşürülen kaldıraç diyagramı |

Kompozisyonlar şunlardır:

- `MainShort` tam filmdir (900 kare).
- `CharacterStage` dönüş görünümlerini ve `silhouetteMode` siluet testini gösterir.
- `HeroPropTest` kaldıraç düzeneğini tek başına çalıştırır.

## Çalıştırma

```bash
npm install
npx remotion studio                       # önizleme
npx remotion render src/index.ts MainShort out/preview_10s.mp4 --frames=0-299 --gl=angle   # 10 sn kapısı
npx remotion render src/index.ts MainShort out/final.mp4 --gl=angle --codec=h264 --crf=18
```

GPU olmayan sunucularda `--gl=swangle` kullanın. Bu örnek o ayarla, `--browser-executable` ile hazır bir Chromium verilerek render edildi.
