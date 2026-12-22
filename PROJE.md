# İnce Buz

92 saniye, 45 plan, 30 kare/sn. Hikâye kurgusaldır. Acil durumlarda profesyonel destek alın. Buzun güvenli olup olmadığı yalnızca temas basıncından anlaşılamaz.

## Ses ve altyazı

ElevenLabs Eleven v4 ile George (Warm, Captivating Storyteller) kullanıldı. Ses hızı 1.05 olarak ayarlandı. stories/buz/voice.mp3 özgün ses kaydıdır. words.json dosyasında aynı istekte alınan 190 kelimenin başlangıç ve bitiş zamanları yer alır. captions.py altyazıları kısa gruplar halinde gösterir. Yeniden işleme için API anahtarı gerekmez.

## Kurgu

- scene.py gölü, köyü, ilk planları ve karakterleri kurar.
- actors.py özel hareketleri ve kurtarma sahnelerini, second.py kameraları ve basınç görselleştirmesini tanımlar.
- ice.glsl buzun rengini, kırıkları, dalgaları ve temas alanını üretir.
- audio.py ses olaylarını sıralar. Motorun ses modülü özgün müziği, efektleri ve miksajı oluşturur.
- 3D kareler 576 × 1024 pikselde hazırlanır. Video 1080 × 1920 piksele büyütülür ve yazılar bu çözünürlükte eklenir.
- Hareket ve kapak örnekleri onizleme klasöründe yer alır.

## Yeniden üretme

Arşivi ayrı bir klasöre açın. Linux üzerinde Python 3.12, FFmpeg ve OpenGL 3.3 destekleyen EGL sürücüsü gerekir. Proje dizininden aşağıdaki komutları çalıştırın. Çıktılar üst dizine yazılır. Sahne veya ışık değiştiğinde kareleri yeniden üretmek için FIX=1 seçeneğini koruyun.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python mix.py
python captions.py
INNER=576 FIX=1 python frames.py 0-92
python exportfilm.py draft
python exportfilm.py main
```

## Kaynak

https://github.com/WMPRX/animation-engine — 6f31782

Motor bu proje için değiştirildi. Değişiklikler EGL ile çevrimdışı görüntüleme, örnekleme, gölge ve kenar ışığı, kostüm, ayakkabı, karakter geometrisi, ses sentezi, HTTP istemcisi ve altyazı düzenlemelerini içerir. Özgün lisans ve bildirimler LICENSE, NOTICE ve engine/fonts/OFL.txt dosyalarında bulunur.

## Kapaklar ve stil tercihi
Yeni filmlerin varsayılan görünümü artık docs/style.md dosyasındaki toon tarzıdır. İnce Buz istendiğinde bu projedeki kaynaklar kullanılır. Kapaklar için aynı sahneye ait kamera ve başlıklar stories/buz/covers.json dosyasındadır. Proje dizininde etkin Python ortamıyla çalıştırın.

```bash
python -m engine.covers stories/buz --draft
INNER=1620 python -m engine.covers stories/buz
```

İkinci komut beş adet 1080 × 1920 PNG ve numaralı karşılaştırmayı stories/buz/out/covers dizinine yazar. Ses ve video dosyaları değişmez.

## Hareket modülü

Karakter hareketlerinin temel kitaplığı İnce Buz için yazıldı ve yeni filmlerde de geçerlidir. Bu tercihi kökteki ve iki kayıt klasöründeki SKILL.md dosyalarına ekledik. Yeni sahneler için örnekleri docs/motion.md ve examples/motion/scene.py dosyalarında bulabilirsiniz. Hareketler engine/animation/motion.py içindedir. Karakter özellikleri veya zamanlama değiştiğinde kütüphane yeniden kullanılabilir.

Yürüyüş, koşu, kalabalık tepkileri, suya düşüş, yüzüstü yatış, sürünme, uzanma, iple çekme ve yuvarlanma aynı üç boyutlu gövde ve eklem yapısını kullanır. Özgün 92 saniyelik video dosyası değişmedi.

Proje dizinindeki etkin sanal ortamda aşağıdaki komutlarla testleri ve sessiz hareket örneğini çalıştırabilirsiniz.

```bash
python -m unittest discover -s tests -v
python motion_preview.py
```
