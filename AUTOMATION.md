# Dunya Kupasi Shorts Otomasyon Plani

## Kanal Mantigi

Tek bir genel kanal yerine 3-5 mikro kanal daha iyi test edilir:

1. `World Cup Facts TR`: Turkce hizli bilgi, rekorlar, oyuncu hikayeleri
2. `Kupaya 60 Saniye`: Mac oncesi/sonrasi ozet anlatim, fikstur, grup senaryolari
3. `Football Maps`: Ulke, sehir, stadyum, yolculuk ve tarih odakli gorsel shorts
4. `Underdog Stories`: Surpriz takimlar, eski turnuva hikayeleri, dramatik donusler
5. `Quiz Cup`: Yorum aldirmaya odakli test/quiz videolari

## Guvenli Icerik Kaynaklari

Kullan:

- Resmi fikstur ve skor kaynaklari
- Kamuya acik istatistikler
- Kendi yazdigin metin
- Kendi olusturdugun grafikler, tablolar, haritalar
- Lisansli stok video/fotograf
- Yapay zeka ile uretilmis arka plan/gorsel

Kacin:

- TV yayinindan alinmis mac goruntusu
- FIFA resmi klipleri ve logolari
- Spiker sesi, taraftar yayini, sosyal medyadan izinsiz video
- Baska kanallarin shortlarini yeniden kesmek

## Uretim Hatti

1. Fikir toplama
   - `content_queue.csv` icine konu eklenir.
   - Her satir bir video fikridir.

2. Brief uretimi
   - `scripts/generate_short_briefs.py` calisir.
   - Her fikir icin hook, 45-55 saniyelik metin, sahne listesi, baslik ve aciklama taslagi uretilir.

3. Uretim paketi
   - `scripts/generate_production_packets.py` calisir.
   - Seslendirme metni, animasyon yonergeleri, altyazi ritmi, gorsel promptlari, music/SFX notlari ve yayin metadata taslagi uretilir.
   - Her videoya `authenticity_fingerprint` atanir. Bu alan videonun diger videolardan nasil farkli oldugunu gosterir.

4. Kontrol
   - Kaynak dogrulugu kontrol edilir.
   - Telifli gorsel/klip kullanilmadigi kontrol edilir.
   - Video iddiasi abartiliysa baslik yumusatilir.
   - Gercekci AI sahne varsa YouTube Studio'da AI use disclosure "Yes" secilir.
   - Sadece animasyon/infografik/uretim yardimi varsa disclosure gerekmeyebilir, ama kaynak ve lisans notu tutulur.

5. Video render
   - Sonraki surumde otomatik TTS, altyazi ve FFmpeg render adimi eklenecek.
   - Onerilen format: 1080x1920, 30 fps, 45-58 saniye. 60 saniyenin ustune cikilacaksa 1-3 dakika Shorts kurallarinda Content ID riski ayrica kontrol edilir.

6. Yukleme
   - YouTube Studio veya YouTube Data API ile yuklenir.
   - Baslik, aciklama ve etiketler brief dosyasindan alinir.
   - `madeForKids=false`, telif/AI bilgileri ve schedule bilgileri otomasyon tarafindan set edilir.

7. Performans dongusu
   - Ilk 2 saat izlenme, retention ve yorum orani takip edilir.
   - Iyi calisan formatlar cogaltilir.
   - YouTube 2025 sonrasi Shorts gorunum sayisini baslama/tekrar oynatma olarak sayar; para kazanma ve YPP esikleri icin "engaged views" takip edilir.

## Video Formulleri

### 1. Bilgi Soklamasi

- 0-3 sn: sasirtici hook
- 3-15 sn: baglam
- 15-40 sn: 3 hizli veri
- 40-55 sn: ters kose veya yorum sorusu

### 2. Mac Oncesi Senaryo

- 0-3 sn: "Bu mac sadece 3 puan degil"
- 3-20 sn: grup/eleme senaryosu
- 20-45 sn: kilit oyuncu ve risk
- 45-55 sn: tahmin degil, soru

### 3. Quiz

- 0-2 sn: soru
- 2-35 sn: 3 ipucu
- 35-45 sn: cevap
- 45-55 sn: yorum cagrisi

## Otomasyonun Sonraki Parcalari

Bu ilk kurulumdan sonra eklenebilecek moduller:

- `data_fetch`: fikstur/skor/istatistik cekme
- `script_ai`: AI ile daha dogal metin varyasyonlari
- `tts`: Turkce/Ing seslendirme
- `subtitle`: otomatik SRT ve yanik altyazi
- `render`: FFmpeg ile dikey video cikarma
- `upload`: YouTube API ile planli yukleme
- `analytics`: YouTube performans verisini CSV'ye cekme

## AI Gibi Gozukmemesi Icin Uretim Kurallari

Buradaki hedef AI kullanimini gizlemek degil; dusuk kaliteli, tek tip ve sahte gorunen uretimden kacmak.

- Her videoda yeni bir soru, yeni veri, yeni dramatik aci olacak.
- Ayni hook 3 videodan fazla tekrar edilmeyecek.
- Gorseller fotogercekci sahte mac sahnesi yerine editorial animasyon, harita, tablo, top izi, takim renkleri ve stadyum silueti kullanacak.
- Gercek futbolcu yuzleri AI ile uretilmeyecek; gerekiyorsa lisansli fotograf veya soyut siluet kullanilacak.
- TTS sesi tekduze olmayacak: vurgu, duraklama, cumle uzunlugu ve enerji seviyesi sahneye gore degisecek.
- Altyazi ekrani doldurmayacak; 3-5 kelimelik parcalar halinde ritimli akacak.
- Her videoda kaynak notu tutulacak, iddia kesin degilse "olabilir", "tarihsel olarak", "istatistiklere gore" gibi daha dogru dil kullanilacak.

## Minimum Gunluk Akis

- Sabah: 20 fikir topla
- Ogle: 10 brief uret
- Aksam: 3-5 video renderla/yukle
- Ertesi gun: en iyi 2 formati cogalt
