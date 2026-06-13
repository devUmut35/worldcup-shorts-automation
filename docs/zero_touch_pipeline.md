# Sifir Temas Shorts Uretim Mimarisi

Amaç: Kullanici fiziksel olarak video duzenlemesin. Sistem fikirden yayina kadar ilerlesin. Ancak YouTube politikalarina uygun kalmak icin her video ozgun, kaynakli ve editorial deger tasiyan bir paket olsun.

## Modul 1: Trend ve Fikir Toplama

Girdiler:

- FIFA resmi fikstur/scores sayfasi
- Takim ve oyuncu istatistik kaynaklari
- YouTube trend aramalari
- Google Trends
- Kanalin onceki analytics verisi

Cikti:

- `content_queue.csv`
- her konu icin `topic`, `angle`, `source_url`, `urgency`, `rights_risk`

## Modul 2: Arastirma ve Dogrulama

Kurallar:

- En az 1 resmi veya guvenilir kaynak olmadan video uretilmez.
- Canli mac/son skor gibi degisen bilgiler icin yayin oncesi tekrar kontrol gerekir.
- Iddia kesin degilse baslik kesin dille yazilmaz.

Cikti:

- kaynak listesi
- 3 veri noktasi
- 1 hikaye acisi
- 1 yorum sorusu

## Modul 3: Script ve Hikaye

Sistem ayni sablonu ezbere basmayacak. Her videoda 4 ozellik degisecek:

- hook yapisi
- anlatim tonu
- sahne ritmi
- kapanis sorusu

Hedef:

- 35-55 saniye
- 90-130 kelime
- 3-5 kelimelik altyazi parcalari
- ilk 1.5 saniyede net merak

## Modul 4: Gorsel ve Animasyon

Kullanilacak gorsel tipleri:

- animated map
- pitch diagram
- statistic card
- timeline
- country color wave
- ball path animation
- stadium silhouette
- licensed stock crowd ambience

Kullanilmayacak gorsel tipleri:

- TV yayini
- resmi mac klibi
- deepfake oyuncu
- gercekci sahte mac sahnesi
- resmi FIFA logosu veya marka kilidi

## Modul 5: Seslendirme

TTS kurali:

- tekduze robot sesi yok
- cumle aralarinda 180-320 ms duraklama
- vurgu kelimeleri sahne notundan gelir
- enerji seviyesi her videoda farkli secilir: calm, tense, excited, documentary

AI disclosure:

- Kendi sesini klonlarsan YouTube orneklerinde bunun her zaman disclosure gerektirmeyebilecegi belirtiliyor.
- Gercekci AI muzik veya gercekci sentetik sahne varsa disclosure gerekir.

## Modul 6: Render

Teknik hedef:

- 1080x1920
- 30 fps
- 45-58 saniye
- altyazi safe area: alt 220 px bosluk
- maksimum 2 font agirligi
- telifsiz muzik veya YouTube Audio Library

Render araclari:

- Python + MoviePy veya Remotion
- FFmpeg final encoding
- SRT + burned captions

## Modul 7: Yukleme

YouTube Data API ile:

- title
- description
- tags
- category
- privacy/schedule
- madeForKids
- selfDeclaredMadeForKids

AI use disclosure alaninin API destek durumu degisebilir; destek yoksa YouTube Studio adimi gerekir. Sistem production packet icinde "AI use: Yes/No" kararini net yazar.

Yayin oncesi zorunlu kontrol:

```powershell
python .\scripts\check_policy_gate.py --strict
```

Strict modda kaynak eksigi veya politika bloklayici risk varsa yayin akisina devam edilmez.

## Modul 8: Analytics Dongusu

Toplanacak metrikler:

- views
- engaged views
- swipe-away orani
- average view duration
- retention 0-2 sn, 3-10 sn, 10-30 sn
- yorum orani
- abone donusumu

Karar:

- ilk 2 saniye zayifsa hook degisir
- retention 10 saniyede dusuyorsa sahne degisimi hizlanir
- yorum yoksa kapanis sorusu degisir
- iyi format varsa ayni konu degil, ayni mekanik cogaltilir

## Tam Otomasyon Komutu

Su anki lokal ilk adim:

```powershell
python .\scripts\generate_production_packets.py
python .\scripts\check_policy_gate.py
```

Sonraki baglanti:

```powershell
py -m pip install -r requirements.txt
py .\scripts\render_short.py --packet output\production_packets\001.json
python .\scripts\upload_short.py --video output\renders\001.mp4
```

Render dosyasi eklendi. Upload dosyasi henuz eklenmedi; once YouTube OAuth ve kanal secimi gerekir.
