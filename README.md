# Animation Engine v2 · Türkçe başlangıç

Bu sürüm İnce Buz’un 3B karakterlerini, renklerini, konturlarını ve kapak düzenini kullanır. Yeni hareket ve kurgu seçenekleri 1.mp4, 2.mp4 ve 4.mp4 analizlerinden gelir. Uygulama sırasında kaynak videolar gerekmez.

## Hemen izle

- [Kayıp Anahtar](onizleme/Kayip-Anahtar.mp4) altı saniyede kürekle itişi, anahtarı iki elle göstermeyi ve üç tanığın art arda şaşırmasını gösterir.
- [İnce Buz hareketleri](onizleme/Hareketler.mp4) yürüyüş, koşu, tepki, suya düşüş, sürünme, iple çekme ve yuvarlanmayı gösterir.
- [Kapak seçimi](onizleme/Kapak-Secimi.jpg) aynı karakterlerle beş farklı kadraj sunar.

İki MP4 de sessiz hareket örneğidir. [Referans rehberinde](docs/references.md) çekim zamanları, efektler, oyunculuk ve doldurulabilir plan tablosu bulunur.

## Kurulum

ZIP’i kalıcı bir klasöre açın. İçindeki **animation-engine** klasörünü çalışma klasörü yapın. Python 3.10 veya daha yeni bir sürüm ve OpenGL 3.3 gerekir. İlk kurulumda paketlerin indirilmesi için internet bağlantısı gerekir.

| Sistem | Proje klasöründe çalıştırılacak komut |
| --- | --- |
| Windows PowerShell | `powershell -ExecutionPolicy Bypass -File install.ps1` |
| macOS veya Linux | `bash install.sh` |

Kurucu .venv ortamını oluşturur ve kullanıcı dizinindeki Codex ile Claude Code beceri kayıtlarını bu klasöre yönlendirir. Daha önce aynı isimle kişiselleştirdiğiniz bir beceri varsa yüklemeden önce kopyasını alın. Klasörü taşırsanız kurulumu yeniden çalıştırın. Sadece proje içinde çalışmak için kendi sanal ortamınızda `python -m pip install -r requirements.txt` çalıştırıp kökteki SKILL.md dosyasını kullanabilirsiniz.

Yeni oturumda Codex’e ya da Claude Code'a aşağıdaki gibi bir istek verin.

> animation-engine becerisini kullan. İnce Buz tarzında dikey bir animasyon hazırla. Karakter önce karda bir iz bulsun. Aynı kapı her göründüğünde duvardaki anahtar sayısı bir azalsın. Son ipucunda bekçi irkilsin, diğerleri sırayla dönsün. El temaslarını ve yüzleri farklı açılardan göster. Türkçe altyazıları bir ile üç kelimelik gruplar halinde ver. Önce sessiz bir hareket denemesi hazırla.

## Yerel deneme

Kurulumdan sonra Python olarak Windows’ta `.venv\Scripts\python.exe`, macOS ve Linux’ta `.venv/bin/python` kullanın. Sanal ortam etkinse aşağıdaki komutları doğrudan çalıştırın.

```bash
python -m engine doctor
python -m unittest discover -s tests -v
python motion_preview.py --references --stills
python motion_preview.py --references
python motion_preview.py
```

Önizlemeler `examples/references/out/` ve `examples/motion/out/` altına yazılır. Bu denemeler API anahtarı gerektirmez. Yeni seslendirmede ElevenLabs istenirse İnce Buz için kullanılan George ve eleven_v4 ayarları SKILL.md içinde yer alır. Hizmetin model erişimi hesaba bağlıdır. Anahtarı yalnızca kendi ortamınıza ELEVENLABS_API_KEY olarak ekleyin. Bu arşivde gizli anahtar yoktur.

## Dosya rehberi

- [SKILL.md](SKILL.md) ajan talimatlarını içerir. Kurucu aynı metnin proje içindeki kopyalarını kullanır.
- [Hareketler](docs/motion.md) ve [örnek sahne](examples/references/scene.py) 3B gövde, kavrama, göz yönü ve zamanlama örneklerini içerir.
- [İnce Buz projesi](PROJE.md) önceki sahnenin kodunu, mevcut seslendirmesini, kelime zamanlarını ve kapak ayarlarını kullanır. Tam boy film bu pakete eklenmedi.
- [Lisans](LICENSE), [atıflar](NOTICE) ve [yazı tipi lisansı](engine/fonts/OFL.txt) paketin parçasıdır.
