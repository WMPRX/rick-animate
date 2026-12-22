# Animation Engine v3 · Türkçe başlangıç

Dikey, 3B, mürekkep konturlu çizgi animasyon Shorts filmleri üretir. Görünüm ve kurgu dili beş referans videonun kare kare ölçülmesinden ve bu depoda üretilen **Doğru Açı** filminden gelir. Uygulama sırasında kaynak videolar gerekmez.

## Hemen izle

- [Fıçıdaki Ekmek](onizleme/Fici.mp4) on bir saniyede yeni dilin bütün araçlarını gösterir: camdan içeri uçuş, kumaşın içinden geçiş, patlama ve baskı kareleri, röntgen, dönen sayaç. Müziği ve efektleri var, anlatıcısı yok.
- [Kayıp Anahtar](onizleme/Kayip-Anahtar.mp4) kürekle itişi, anahtarı göstermeyi ve üç tanığın art arda şaşırmasını gösterir.
- [İnce Buz hareketleri](onizleme/Hareketler.mp4) yürüyüş, koşu, tepki, suya düşüş, sürünme, iple çekme ve yuvarlanmayı gösterir.
- [Kapak seçimi](onizleme/Kapak-Secimi.jpg) aynı karakterlerle beş farklı kadraj sunar.

![Fıçıdaki Ekmek kareleri](onizleme/Fici.jpg)

Önce [stil rehberini](docs/style.md), sonra [beş referansın sahne notlarını](docs/references.md) okuyun.

## Kurulum

ZIP’i kalıcı bir klasöre açın. İçindeki **animation-engine** klasörünü çalışma klasörü yapın. Python 3.10 veya daha yeni bir sürüm ve OpenGL 3.3 gerekir. İlk kurulumda paketlerin indirilmesi için internet bağlantısı gerekir.

| Sistem | Proje klasöründe çalıştırılacak komut |
| --- | --- |
| Windows PowerShell | `powershell -ExecutionPolicy Bypass -File install.ps1` |
| macOS veya Linux | `bash install.sh` |

Kurucu .venv ortamını oluşturur ve kullanıcı dizinindeki Codex ile Claude Code beceri kayıtlarını bu klasöre yönlendirir. Daha önce aynı isimle kişiselleştirdiğiniz bir beceri varsa yüklemeden önce kopyasını alın. Klasörü taşırsanız kurulumu yeniden çalıştırın. Sadece proje içinde çalışmak için kendi sanal ortamınızda `python -m pip install -r requirements.txt` çalıştırıp kökteki SKILL.md dosyasını kullanabilirsiniz.

Yeni oturumda Codex’e ya da Claude Code'a aşağıdaki gibi bir istek verin.

> animation-engine becerisini kullan. Aşağıdaki metinden dikey bir Short hazırla. İlk üç saniyede garip bir eylem göster. Tekrar eden bir sayaç kullan, açıklamayı kesitle yap, sonunda ilk eşyaya dön. Önce en zor planı göster.

## Yerel deneme

Kurulumdan sonra Python olarak Windows’ta `.venv\Scripts\python.exe`, macOS ve Linux’ta `.venv/bin/python` kullanın. Sanal ortam etkinse aşağıdaki komutları doğrudan çalıştırın.

```bash
python -m engine doctor
python -m unittest discover -s tests -v
python -m engine still examples/toon --at 0.1 1.9 3.5 5.9 6.8 9.3
python -m engine film examples/toon --width 540
python -m engine rhythm examples/toon/out/film.mp4
python motion_preview.py --references --stills
python motion_preview.py --references
python motion_preview.py
```

Önizlemeler ilgili örneğin `out/` klasörüne yazılır. Bu denemeler API anahtarı gerektirmez. Yeni seslendirmede ElevenLabs istenirse George ve eleven_v4 ayarları SKILL.md içinde yer alır. Hizmetin model erişimi hesaba bağlıdır. Anahtarı yalnızca kendi ortamınıza ELEVENLABS_API_KEY olarak ekleyin. Bu arşivde gizli anahtar yoktur.

## Dosya rehberi

- [SKILL.md](SKILL.md) ajan talimatlarını içerir. Kurucu aynı metnin proje içindeki kopyalarını kullanır.
- [Stil rehberi](docs/style.md) ölçüleri, geçişleri ve kurgu iskeletini, [sahne API'si](engine/SCENE_API.md) komutları içerir.
- `engine/toon` karakterleri, dekorları ve sayaçları, `engine/audio/studio.py` müzik ve efektleri üretir.
- `stories/kolera` Doğru Açı filminin tam kaynağıdır. `python -m engine film stories/kolera --name Dogru-Aci` ile yeniden üretilir.
- [Hareketler](docs/motion.md) ve [örnek sahne](examples/references/scene.py) 3B gövde, kavrama, göz yönü ve zamanlama örneklerini içerir.
- [İnce Buz projesi](PROJE.md) önceki sahnenin kodunu, mevcut seslendirmesini, kelime zamanlarını ve kapak ayarlarını kullanır. Tam boy film bu pakete eklenmedi.
- [Lisans](LICENSE), [atıflar](NOTICE) ve [yazı tipi lisansı](engine/fonts/OFL.txt) paketin parçasıdır.
