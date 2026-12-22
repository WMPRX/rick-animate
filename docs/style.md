# Stil rehberi

Bu dil beş referans filmden ve bu depoda üretilen **Doğru Açı** filminden (`stories/kolera`) ölçülerek çıkarıldı. Çalışan en kısa örnek `examples/toon`, araçlar `engine.toon` içindedir. Filmlerin tek tek sahne notları [referans rehberinde](references.md).

## Ölçüler

Değerler `python -m engine rhythm VIDEO` ile alındı. Sert kesme sayısı otomatiktir. Toplam değişim, yumuşak geçişler ve kamera dalışları da gözle sayılarak bulundu, bu yüzden yaklaşıktır.

| Film | Süre | Sert kesme | Toplam değişim | Değişim aralığı | Altyazı ekranda | Altyazı genişliği | Ses |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 · Egzoz | 74,0 sn | 16 | ~20 | ~3,6 sn | %99 | %30 | −14,0 LUFS |
| 2 · Miso çorbası | 77,5 sn | 25 | ~41 | ~1,9 sn | %95 | %37 | −16,3 LUFS |
| 3 · Ağaçtaki mektup | 66,2 sn | 6 | ~37 | ~1,8 sn | %95 | %29 | −14,0 LUFS |
| 4 · Karanlıktaki çan | 68,0 sn | 23 | ~33 | ~2,1 sn | %98 | %34 | −13,5 LUFS |
| 5 · Direksiyondaki diken | 60,2 sn | 7 | ~25 | ~2,4 sn | %95 | %22 | −14,2 LUFS |
| Doğru Açı | 94,6 sn | 54 | ~55 | ~1,7 sn | %96 | %58 | −14,0 LUFS |

Hedef olarak kullan:

- Ortalama 2 saniyede bir yeni görüntü. Gülünç eylemi veya mekânı okutacak planlar 4–6 saniye sürebilir. Art arda gelen dört beş tepki 1 saniyenin altına iner.
- Kamera neredeyse hiç durmaz. Planların çoğu yavaşça yaklaşır (1. filmde 17 planın 13'ü, 2. filmde 22'nin 17'si, 4. filmde 24'ün 13'ü). Uzaklaşma bir şeyi açığa çıkarmak içindir.
- Altyazı 1–3 kelime, beyaz, kalın, koyu konturlu. Taban çizgisi yüksekliğin %71'i. Harf yüksekliği %2,1–3,6. Yüz veya ipucu tam oradaysa 2. ve 4. film o planda yazıyı %80–88'e indirir.
- Ses −14 LUFS, tepe −1 dBTP altında. Müzik hafif ve muzip, efektler temas anında.

## Karakter

- Baş krem ya da kırık beyaz, yuvarlak ve figürün yaklaşık üçte biri. Gövde küçük bir fasulye, kollar ve bacaklar ince ve koyu. Eller top ya da eldiven.
- Kalın koyu mürekkep kontur, baş genişliğinin %3–4'ü. Gölge sert kenarlı ve morumsu. Yüzde hilal biçiminde durur.
- Gözler nokta veya kısa çizgi, kaşlar çok konuşkan, ağız küçücük. Büyük duygu için yüz tamamen değişir: `shock`, `panic`, `smug`, `yuck`.
- Her kişiyi **tek bir silüet işareti** ayırır: bir şapka, bir bıyık, bir gözlük. Kalabalıkta aynı gövde kullanılır, şapka ve bıyık değişir.
- **Kafa boşuna sallanmaz.** Bekleyen kişinin kafası sabit durur, yalnızca göğsü nefes alır. Kafa bir nedenle döner, 0,2 saniyede yerine varır ve durur. Bunun için `glance(t, .16, 1.2, seed=i)` kullan, sürekli `sin(t)` kullanma.
- Bakış yönü oyunculuğun yarısıdır. `gaze=(x, y)` ile önce gözü, sonra başı, en son elleri oynat.

```python
from engine.toon import who, act, stride
bekci = who("Bekçi", "coat", "#2c5d72", "#e6d2a0", "#8a4526", "#24343c", "#e9b13c", hat="flat", hair="short", beard="stub", gear="glasses")
act(m, t, bekci, V(0, 0, 0), yaw=.2, mood="panic", hands=[(-.7, 2.7, .3), (.7, 2.7, .3)], gaze=(1, 0))
```

## Renk ve ışık

**Her mekânın tek bir ana rengi vardır.** İzleyici sesi kapatsa da nerede olduğunu renkten bilir. Açıklama bölümü gözle görülür biçimde koyulaşır.

| Film | Mekân ve renk |
| --- | --- |
| 1 | Gece mavisi kar ve sıcak farlar, finalde şafak pembesi |
| 2 | Turuncu tulum ile buz mavisi, kırmızı sokak, yeşil hücre, pembe bahar |
| 3 | Mavi gök ve turuncu çöl, yeşil kara tahta, lacivert gece, sıcak kulübe |
| 4 | Kırmızı, altın ve turkuaz salon ile siyah ve mor açıklama |
| 5 | Turkuaz bina, sarı taksi, kırmızı araba, açık gündüz, lacivert gece |

`look(m, mist, grade, lamp, ink)` bir planın sisini, renk ayarını, sıcak lambasını ve kontur kalınlığını birlikte kurar. Işıklar: `morning`, `sunset`, `moonlit`, `parlor`, `dawn`, `noon`, `dusk`, `night`, `alpine`. Arka plan yumuşak odakta kalır, dekorun kenarları da mürekkeplidir. Havada toz veya kar süzülür.

## Geçişler

Kare kare ölçüldü. Geçiş bir anlam taşımalı. Çoğu plan yine düz kesmeyle bağlanır.

| Geçiş | Ölçülen süre | Ne zaman | Kod |
| --- | --- | --- | --- |
| Dalış: tek renkli yüzeye gir, aynı renkten çık | Ekranı dolduran bölüm 6–9 kare | Aynı kişi veya fikirle mekân değiştirirken | `dive()` ve `emerge()` |
| Camdan veya kapıdan içeri uçuş | ~10 kare, kesme yok | Açılışta dışarıdan içeri | Tek `Shot`, üç anahtar |
| Kısa erime | 3–4 kare | İki kadraj aynı düzendeyken | `Transition("dissolve", t, 4)` |
| Normal erime | 7–10 kare | Zaman geçerken | `Transition("dissolve", t)` |
| Uzun hayalet erime | ~15 kare | Saatler geçerken, saatle birlikte | `Transition("dissolve", t, 15)` |
| Patlama: ışınlar, ikinci karede renkler ters | 2 kare | Tek bir kelimenin darbesi | `Transition("burst", t)` |
| Beyaz çakma | 3–4 kare | Patlamanın ardından ya da fotoğraf | `Transition("flash", t)` |
| İki renkli baskı | 3 kare | "Fark etme" anı | `Transition("stencil", t)` |

Patlama ve baskı kareleri filmde bir iki kez kullanılırsa çalışır. Işığa duyarlı izleyiciler için arka arkaya çakma dizme.

Dalışta iki yüzeyin rengi tutmalı. Noktayı düğme, dikiş ve gömlek üzerine değil düz kumaşa koy.

```python
Shot("dukkan", 2, dive(anahtarlar, 5.0, gogus, (0, 0, 1)), sd=.06)
Shot("sokak", 5, emerge(digerleri, 5.0, palto, (0, 0, 1)), sd=.06)
```

## Kurgu iskeleti

Beş filmin ortak yapısı:

1. **0–3 sn, garip eylem.** Biri mantıksız bir şey yapıyor. Açıklama yok. 5. film çelişkili bir cümleyle açılır.
2. **Alay.** Komşu, gardiyan veya kalabalık güler. İzleyicinin düşüncesini onlar söyler.
3. **Tekrar eden işaret.** Bir sayı, saat, ilan ya da sayaç. 1: 12.00→3.00. 2: "ESCAPED 2→3→4". 3: ağaç ve sayılar. 5: "DAYS SINCE LAST CRASH" 0→30. Kadraj aynı kalır, yalnızca değer değişir.
4. **Yükseliş.** İki üç başarısız deneme ya da giderek ciddileşen tepkiler.
5. **"Gördün mü" açıklaması, filmin %60–75'i.** Kesit, röntgen ya da makro çekim. Görünmeyen neden fiziksel bir şey olarak hareket eder.
6. **Açılıştaki eşyaya dönüş.** Son cümle aynı nesneyi yeni anlamıyla gösterir. Kısa ve kuru bir şaka.

Açıklama için `with xray(m):` içine alınan her şey camlaşır, içindekiler görünür kalır. Sayaç için `counter()`, tabela için `Atlas.plate()` kullan. Türkçe harfler doğru yazılır.

## Mekanizma örnekleri

- **Yanlış anlama** (3): İzleyici doğrusunu bilir, karakterler masum sayıları casusluk sanır. Belgeyi bir kez tam ekran okut.
- **Geri sarma** (5): Açıklama, önceki bütün denemeleri aynı sırayla ve ters sonuçla yeniden gösterir.
- **Perdelenen ipucu** (4): Bilgi karanlıkta gerçekleşir. Sonuç yalnızca elde kalan izle anlaşılır.
- **Yönetmenin vinci** (5): Kamera sayaçtan aşağı, kalabalığa iner. Sayı ve sonucu tek planda birleşir.
- **Doğru açı** (Doğru Açı): Dağınık parçalar yalnızca tek noktadan bakınca şekle dönüşür.

## Teslimden önce

`python -m engine rhythm out/film.mp4` çalıştır ve yukarıdaki tabloyla karşılaştır. Şunları gözle ayrıca denetle: ilk kare tek başına merak uyandırıyor mu, her mekân renginden tanınıyor mu, altyazı yüzü veya ipucunu örtüyor mu, son plan ilk plana bağlanıyor mu.

Ölçülerin bir filmi iyi yapacağı garanti değildir. Bunlar başlangıç noktasıdır.
