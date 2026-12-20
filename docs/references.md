# Üç referansla sahne yönetimi

Bu rehber yeni bir hikâye için plan ve oyunculuk seçmeye yarar. Karakter oranları, kontur, ışık ve hareket sürekliliği için İnce Buz temel alınır. Yeni hikâyenin geçtiği yer, renk vurgusu, kostüm ve ana nesne yeniden tasarlanır. Kaynak filmlerden alınan görüntü, logo, müzik veya ses gerekmez.

## 1.mp4 · Tehlikeyi görünür kıl

Yaklaşık 74 saniye. Gece mavi kar, sıcak farlar ve turuncu yelek bakışı işçiye götürüyor. İlk saniyelerde savrulan kamyonun arkasından mesafeyi görürüz. 8. saniyede ters yönden araçlar ve saat, 16–24 arasında karda kürek açan işçi, 32 civarı camdan bakan yüzler, 40 civarı tekrar işçi görülür. Kamera yaklaşık 48'de egzoza yaklaşır. 56 civarı mavi kesit gazın yolunu gösterir. 64'te içerideki yolcuların tepkisi açıklamayı tamamlar. 72 civarı aynı kürek gün ışığında tekrar görünür.

**Yeni sahnede** önce tehlikenin kaynağı ile etkilenen kişileri aynı kadrajda konumlandır. Karakterin beklenmedik eylemine kes. İzleyicinin anlaması için hareketi en az bir kez baştan sona göster. El veya aletin değdiği yüzeyi yakından göster. Görünmeyen bir neden varsa aynı kamera ekseninde kısa bir kesite geç. Fiziksel akışı kaynağından sonucuna ilerlet. Normal görünüme dönünce değişen davranışı göster. Bilimsel iddiaları doğrula, temsili renkleri gerçek ölçüm gibi sunma.

**Oyunculuk ve ses** Ayakları sabitle, gövde öne gelirken küreği it, sapı kaldırırken gövdeyi doğrult. Kar temasla ayrılsın ve bir yay çizerek düşsün. Kazıma sesi yüzeye ilk değdiği anda başlasın. İç ve dış mekân geçişinde rüzgârın seviyesini değiştir. Kesiti işlerken anlatımı anlaşılır tut. İnce Buz'daki temas alanı görselleştirmesi için `stories/buz/ice.glsl` içindeki `pressure` kullanımına bak.

## 2.mp4 · Tekrarla, tek bir ayrıntıyı değiştir

Yaklaşık 78 saniye. Açılıştaki karlı cezaevi yerleşimi tanıtıyor. 8 civarı ilandaki kaçış sayısı iki. 16–24 arasında turuncu kostüm ve kolların duruşu, 32 civarı boşalan mekân, 40–48 arasında yeniden karakter ve yürüyüş görülüyor. 56 civarı bahar sokağında ilandaki sayı üç. 64 civarı yakındaki görevlinin yüzüne, 72 civarı masadaki etkileşime geçiliyor.

**Yeni sahnede** geçen zamanı gösterecek bir sayaç, eksilen nesne ya da değişen işaret belirle. Örneğin aynı duvardaki anahtar askısını önce üç, sonra iki anahtarla göster. Tek bir durum değişkeni kullan. Sahne dekoru ve sayacın gösterdiği bilgi aynı anda değişsin. Tekrarda kadrajı ve nesnenin ekrandaki yerini koru. Çevrenin, mevsimin ya da karakterin tutumunun değişmesine izin ver. Son tekrarın ardından yakın yüzle sonucu okut.

**Oyunculuk ve ses** Kâğıt veya levhayı gösterirken önce nesneye bak, iki kolla kaldır, kısa bir duruştan sonra karşıdakine bak. Yürürken kesme yapılırsa adım evresini koru. Boş mekâna geçtiğinde önceki adımların kuyruğu kısa süre duyulabilir. Aynı işaretin her dönüşünde tek bir tanınabilir ses kullan.

## 4.mp4 · İpucunu göster, tepkileri sırala

Yaklaşık 68 saniye. Soğuk karanlıkta sandıkla başlayan olay, 7 civarı sıralanmış kişiler ve 14 civarı çan detayıyla tanıtılıyor. 21 civarı sıcak ışıklı kalabalık salonu, 29–36 arasında çanı çevreleyen perdeyi görürüz. 43 civarı kendinden emin yüz ifadesi, 50 civarı havadaki iki el ve çevredeki şaşkınlıkla değişiyor. 57 civarı karanlık bir detay planında elin konumu açıklanıyor. 64 civarı omuz arkasından salona dönülüyor.

**Yeni sahnede** ipucunu önce ortamında, sonra bir el ile ilişkili olarak göster. Sırrı erken açığa çıkaracak detayı bir nesneyle perdele. Açıklamada aynı hareketi yakın açıdan göster ve yalnızca önemli farkı aydınlat. Sonucu ilk planın mekânında doğrula. Kimin ne gördüğü ve hangi elle dokunduğu kesmeler boyunca değişmesin.

**Oyunculuk ve ses** Önce baş döner, göz kırpılır, omuzlar geri çekilir, iki el farklı zamanlarda yükselir ve gövde durulur. Tanıklar aynı karede aynı ifadeyi yapmasın. İlk tanık işareti, ikincisi ilk tanığı görsün. Nesneye özgü kısa ses ilk temasta duyulsun. Asıl ipucunun duyulması gereken yerde müziği azalt.

## Ritim ve altyazı

Üç kaynak da 720 × 1280 ve 30 kare/sn. Yeni teslim varsayılanı 1080 × 1920 ve 30 kare/sn. İlk karede eylem, anlatımda ilk cümlede tehlike veya merak yer alsın. Süreyi seslendirme belirler.

Kaynakların üst 810 pikselini 64 × 72 boyutuna küçültüp ardışık karelerin ortalama mutlak kanal farkını ölçtük. 255 üzerinden 35 üzerindeki değişimleri, 10 kare yakınındaki daha güçlü değişimlere öncelik vererek seçtik. Bu olaylar arasındaki ortanca süre, başlangıç ve bitiş de hesaba katıldığında, sırayla 5,90 / 1,38 / 1,60 saniyeydi. Bunlar **görsel değişim** aralıklarıdır. Kamera savrulması da eşik aşabilir, yumuşak bir kesme eşiğin altında kalabilir. Bunları sabit plan süresi olarak kullanma.

- Mekânı ve fiziksel nedeni anlamak için takip planını uzat. Tekrar veya ipucu için kısa detaylara geç. Her kesme yeni bilgi versin.
- Yeni Türkçe sahnede `Scene(..., caption_words=3)` seç. Kelimeler en fazla üçlü gruplar halinde, yazım ve zamanlar korunarak gösterilir. Noktalama, 0,24 saniye veya daha uzun ara, 19 karakter ya da 1,16 saniye sınırı grubu böler. Tek uzun kelime kesilmez. `words.json` aynen kalır. Özel vurgu için `caption_words=1` eski gösterimi korur.
- Kalın, beyaz, koyu konturlu yazıyı ekran yüksekliğinin yaklaşık %70'ine yerleştir. El, göz ve ipucu yazının altında kalıyorsa önce kadrajı düzelt. Fısıltıyı ve ana fiili telefonda dinle.
- Kapak için eylemin en net silüetini, işaretin belirgin olduğu anı ve duygunun değiştiği yüzü aday göster. Sonucu saklamak gerekiyorsa ipucunun tam açığa çıkışından önceki kareyi kullan.

## Uygulamalı örnek · Kayıp Anahtar

`python motion_preview.py --references` komutu beş planlık sessiz bir 3B örnek üretir. `--stills` eklenirse temas ve tepki karelerinden bir tablo hazırlar. Klasör `examples/references/out/`. Komut ses servisine bağlanmaz. Anahtarın kaldırıldığı çekime bilinçli bir zaman atlamasıyla geçilir.

| Zaman | Eylem ve kamera | Kontrol |
| --- | --- | --- |
| 0–1 | Yandan itiş, yaklaşan kamera | İki el sapta, iki ayak yerde |
| 1–2 | Üstten kar ve anahtar | İlk planın hareket saati kesintisiz sürer |
| 2–3 | Anahtarı kaldırma | Baş önce aşağı bakar, nesne iki elde yükselir |
| 3–4,1 | Anahtara yaklaşma | Tutma noktaları korunur |
| 4,1–6 | Ters açı, üç tanık | Tepkiler 0,14 / 0,33 / 0,52 saniye gecikmeyle başlar |

Yeni bir plan yazarken aşağıdaki satırı her plan için doldur. Karakterlerin başlangıç ve bitiş pozlarını kesmenin iki yanında karşılaştır.

| Ses kelimesi ve saniye | Kim ne istiyor | Başlangıç → temas → bitiş | El, ayak ve nesne | Kamera ve bakış | Ses | Görsel kontrol |
| --- | --- | --- | --- | --- | --- | --- |
| “kaldırdı”, örnek 2,6 sn | Hasan bulduğunu göstermek istiyor | Önüne bakar → anahtar yükselir → gözlerini kaldırır | İki uç ve iki el aynı dönüşü izler | Bel planından nesneye yaklaş | Hafif metal sesi | Anahtarın iki ucu da kadrajda |
