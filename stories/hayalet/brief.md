# En zor plan: kazın gagası (22,62 - 24,96)

**Başlangıç:** tankın köşesi solda, kaz sağdan girer, Kaptan arkada görünür. **İzlediğimiz:** gaga, sonra sönen namlu. **Bitiş:** kamera geri çekilir; sarkan tank, bakan kaz ve elini alnına koyan Kaptan aynı karededir.

| Söz | Saniye | Resim | Ses |
| --- | ---: | --- | --- |
| kalın | 22,64 | Kaz yürür, boynunu kaldırır | vak |
| kauçuktan | 23,12 | 23,16'da gaga deriye değer, yüzey içeri çöker | patlama, tıslama |
| yapılmıştı | 23,73 | Gövde çöker, namlu eğilir, müzik tankla birlikte pes olur | tıslama |
| boşluk | 24,30 | Kaptan yüzünü kapatır | iki vak |

**Başarı ölçütü:** sessiz izlendiğinde de tankın balon olduğu bu planda anlaşılmalı.

## Çalıştırma

```sh
python stories/hayalet/stills.py kareler.jpg 256 9 all
python stories/hayalet/audio.py mix.wav
python stories/hayalet/build.py frames DIR 1080 1440      # aynı anda birkaç kopya açılabilir
python stories/hayalet/build.py cut DIR 1080 mix.wav hayalet.mp4
python -m engine check stories/hayalet
```

Motor dosyaları değişmedi. Kostüm, malzeme ve gökyüzü `kit.py` içinden çalışma anında yamanır. Ses `eleven_v4`, George, hız 1,05; `voice.mp3` ve `words.json` kilitlidir. Müzik ve efektler `audio.py` içinde sentezlenir.
