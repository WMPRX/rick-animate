# İnce Buz karakter hareketleri

Yeni sahnelerde `from engine.animation import motion` kullanın. Kod `engine/animation/motion.py` içindedir. İşlevler doğrudan sahnenin `animate(m, t)` çağrısında üç boyutlu karakteri çizer. Saat saniye, açı radyan, yukarı yön +Y ve sıfır açıda ileri yön +Z'dir. Yeni hikâyede oyuncuları, sahne koordinatlarını ve replik sürelerini yeniden belirleyin. Aşağıdaki hareketleri hikâyenin gerektirdiği yerlerde seçin.

| İşlev | Kullanım |
| --- | --- |
| `motion.stand` | Sabit ayaklar, gövde salınımı, çömelme, bakış ve mimik. `bob` yükseklik, `lean` eğilme, `nod` baş eğimi ve `turn` bakış açısı. |
| `motion.walk` | Karşı kol ve bacak salınımı. `stride` adım boyu, `cadence` saniyedeki adım sayısı ve `wave` el sallama miktarı. |
| `motion.run` | 0,83 birim adım, saniyede 3,2 adım, öne eğim ve ayakların yerden birlikte kesildiği kısa evre. |
| `motion.react` | Şaşırma ve bağırma. Kalabalıkta `phase` değerlerini değiştirin. `both=True` iki eli yüze kaldırır. |
| `motion.prone` | `progress` ile çömelmeden yüzüstü yatışa, `wide` ile kolları açmaya, `reach` ile uzanmaya geçin. Üç değer 0 ile 1 arasındadır. `grip` sağ elin dünya konumudur. |
| `motion.crawl` | `lower` yere inme süresidir. Ardından `speed` hızında ilerler. Kollar sırayla öne, dizler gövdeye gelir. |
| `motion.swim` | `fall` desteğin kaybolmasından bu yana geçen süredir. 0,57 saniyelik varsayılan düşüşten sonra karakter su yüzeyinde çırpınır. `water_y` yüksekliği ve `hold` el hedefini belirler. Su, buz ve sıçramalar sahneye aittir. |
| `motion.pull` | Karakteri başlangıçtan bitişe ön kolları üzerine çıkarır. `u` 0 ile 1 arasında çekiş ilerlemesidir. `grip` ile ipin ucunu aynı noktaya bağlayın. `yaw` varsayılan olarak π'dir. |
| `motion.rope` | İki dünya konumu arasında ip çizer. Çekişte `sag` değerini azaltın. Standart malzeme 14, buz sahnesinin özel ip malzemesi 80'dir. |
| `motion.roll_sideways` | Omurga etrafında yuvarlanma. `duration` süre, `turns` tur sayısıdır. Varsayılan yol karakter boyuyla orantılıdır. Birlikte yuvarlananlar için ortak `distance` kullanın. |

## Zaman ve temas

Aynı hareket farklı çekimlere bölünse bile eylem başlangıcını sabit tutun. Yürüyüş, koşu ve sürünmede başlangıç konumunu kare başına değiştirmeyin. Aynı karakteri tekrar çizerken ayakta ve adım halinde ayrı `id` değerleri verin. Ölçeği yürüyüşte, koşuda, tepkide, sürünmede ve yuvarlanmada `scale`, yüzüstü pozda, suda ve çekişte `sc` ile ayarlayın. `detail(m, spec, head, axes)` özel bıyık veya ponpon gibi parçaları her karede başa bağlar.

```python
from engine.animation import motion
from engine.characters.presets import pip
from engine.core import V, ease

def animate(m, t):
    # Yat, ilerle, kollarını aç ve uzan. Sağ el aynı zamanda ipin ucudur.
    hands, head, axes = motion.crawl(
        m, t, pip, V(0, 0, -4), lower=1.1, speed=.42,
        wide=ease(1.2, 2.1, t) * (1 - ease(2.3, 3.1, t)),
        reach=ease(2.3, 3.1, t),
    )
    motion.rope(m, hands[1], V(.8, .06, -6), sag=.12)
    m.air.breath(head, axes, t)
```

## Denetim ve örnek

- Çalışan yedi plan `examples/motion/scene.py` dosyasındadır. Örnek, İnce Buz'un dekorunu ve oyuncularını kullanır. Hareket modülü başlı başına kullanılabilir.
- Proje kökünde `python motion_preview.py` 16 saniyelik sessiz örneği `examples/motion/out/Hareketler.mp4` olarak üretir. `--stills` ile pozları inceleyin. Bu işlemler API çağrısı yapmaz.
- `python -m unittest discover -s tests -v` ile adım teması, ölçek, tutuş ve süre kontrollerini çalıştırın. Çekimin başlangıcını, en geniş pozunu ve bitişini ayrıca izleyin. Ayak kayması, boşa uzanan el, donuk bakış ve ani poz sıçraması varsa önce hareketi düzeltin.

## Yeni oyunculuk hareketleri

`from engine.animation import performance` ile çağırın. Her işlev karakteri çizer. `p` ayakların ortası, `yaw` gövde dönüşü, `scale` boyut katsayısı, `detail` isteğe bağlı kostüm işlevidir. Dönen konumlar dünya koordinatlarındadır. [Sahne yönetimi ve örnek planlar](references.md) ile birlikte kullanın.

- `hands, socket, B = performance.shovel(m, t, actor, p, period=2)` küreği de çizer. Hareket döngüsünün %42'sinde itiş biter, %70'inde kaldırma zirveye gelir. Bıçağa bağlı parçacıkları serbest bırakana kadar sokete ve B eksenlerine bağlayın.
- `hands, center, B = performance.present(m, t, actor, p, span=.86, duration=.75)` nesnenin orta noktasını ve dönüş matrisini verir. Levha için `m.box(center, (.86,.52,.04), 31, R=B)` ekleyin. Farklı ölçeklerde levha boyutunu da aynı katsayıyla çarpın. Her karede nesneyi bu merkezden üretin.
- `hands = performance.reveal(m, t, actor, p, delay=.2, side=-1)` göz kırpma, irkilme, el kaldırma ve durulmayı sıraya koyar. Bakış yönü için `side` değerini −1 ya da 1 seçin. Her tanığa ayrı gecikme verin. Sürekli kalabalık hareketi için `motion.react` kullanılabilir.

## Kafa durur, sonra bakar

`act`, `stand` ve `pose` kafayı kendiliğinden oynatmaz. Bekleyen birine hayat vermek için `turn=glance(t, .16, 1.2, seed)` kullanın: kafa kısa sürede döner, orada kalır, sonra başka yere bakar. Bitmeyen yavaş bir `sin(t)` izleyiciye sallanan kafa olarak görünür. `python -m engine check` bunu `sway` satırında yakalar.
