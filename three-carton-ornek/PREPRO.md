# PREPRO: Küçük Çırak ve Koca Taş

- **Süre:** 30 sn (900 kare @ 30 fps), sessiz. Anlatım ekranda altyazı olarak akar.
- **Format:** 1080x1920 (9:16 dikey)
- **Gerçek numara:** Kaldıraç (moment dengesi). 35 kg × 3,2 m = 140 kg × 0,8 m
- **Kare 0:** Üç dev taşa omuz vermiş, zorlanarak itiyor (hareket zaten sürüyor).
- **Oyuncular:** Liman Kaptanı ×2 (biri lacivert, biri bordo çizgili), Demirci Kadın, Kahraman Çırak. Beş açılı referans sayfalarına göre çizildiler.

Zamanlar `src/timing/timestamps.json` dosyasındaki kelime zamanlarından gelir. Sabit saniye kullanılmaz.

| Satır | Ne Duyuyoruz (altyazı) | Ne Görüyoruz | İndiği Kelime |
| :--- | :--- | :--- | :--- |
| L1 | Üç dev, koca taşa omuz verdi. | S01 çapraz geniş: üçü taşı itiyor, eller taş yüzüne kilitli, dip/slam/tremble eforu | *(kare 0)* |
| L1b | (aynı satır) | S02 yakın: kaptanın ter döken, dişlerini sıkan yüzü | `omuz` |
| L2 | Taş bir milim bile kıpırdamadı. | S03 alçak açı: botlar geriye kayıyor, taş yerinde | `Taş` |
| L2b | (aynı satır) | S04 orta: taş kıpırdamıyor, üçü titriyor | `kıpırdamadı` |
| L3 | Halat gerildi… ve koptu! | S05 geniş: halata asılıp geriye yaslanıyorlar | `Halat` |
| L3b | (aynı satır) | S06 orta: halat gerilip titriyor | `gerildi` |
| L3c | (aynı satır) | S07 geniş: halat kopuyor, kollar savruluyor, popo üstü oturuyorlar, toz | `koptu` |
| L4 | Sonra küçük çırak öne çıktı. | S08 alçak açı: çırak kalası belinde taşıyarak giriyor | `çırak` |
| L5 | Elinde uzun bir kalas vardı. | S09 orta: kameraya döner, kalası kaldırıp gösterir | `kalas` |
| L6 | Kalası bir fıçının üstüne yatırdı. | S10 çapraz geniş: kalası fıçıya taşır | `Kalası` |
| L6b | (aynı satır) | S11 yakın: kalas fıçıya oturur, ucu taşın altına girer, toz | `üstüne` |
| L6c | (aynı satır) | S12 orta: çırak uzun uca geri yürür | `yatırdı` |
| L7 | Zıpladı… ucuna asıldı… | S12 devam: çömelir (dip), zıplar (slam) ve kalasın ucunu yakalar | `Zıpladı` |
| L7b | (aynı satır) | S13 çapraz geniş: asılı çırak zorlanır, kaldıraç iner | `asıldı` |
| L8 | …ve dev taş yerden kalktı! | S14 alçak açı: taş uzak kenarı üstünde devrilip kalkar | `taş` → `kalktı` |
| L9 | Devlerin ağzı açık kaldı. | S15 yüzler sersem, ardından ağızlar açılır | `Devlerin` / `açık` |
| L10 | Sır kaldıraçta: uzun kol, küçük kuvvet. | S16 yan görünüş diyagramı: dayanak, 3,2 m / 0,8 m, kuvvet okları, eşitlik | `Sır` / `kaldıraçta` / `uzun` / `küçük` |
| L11 | Bana bir dayanak verin, dünyayı yerinden oynatayım. | S17 final: devler kalkıp sevinir, çırak kalasın ucunda eller belinde durur ve el sallar | `Bana` / `dünyayı` |

## Fizik notu

Taş 280 kg ağırlığında. Uzak alt kenarı üstünde devrildiği için yakın kenar yükün yarısını, yani 140 kg'ı taşır. Kalasın uzun kolu 3,2 m, kısa kolu 0,8 m olduğundan oran 4'e 1'dir. Bu yüzden 35 kg'lık çırak yeterlidir. Kaldıraç açısı, uç noktalar, taşın kalkma miktarı ve eğimi `src/props/lever.ts` içinde aynı ilerleme değerinden hesaplanır. Çırağın elleri kalas üzerindeki dünya noktalarına kilitlidir.

## Ses

Bu örnek istek üzerine sessizdir. Seslendirme eklenecekse `timestamps.json` yerine ElevenLabs veya WhisperX hizalaması konur. Biçim aynı kaldıkça bütün çekimler ve hareketler yeni zamanlara kendiliğinden kayar.
