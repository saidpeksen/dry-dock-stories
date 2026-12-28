# Shorts şablonu (Remotion)

Dry Dock Stories Shorts'ları için sabit görünüm: 1080×1920, 30 fps, soğuk renk ayarı, bölümler arası kısa
geçiş, sol üstte "DRY DOCK STORIES" filigranı, alt üçte birde kelime kelime vurgulu altyazı (konuşulan kelime
turuncu). Harita blokları `araclar/harita` bileşeniyle aynı videoda çizilir. Her şey bulutta çalışır, ücretsizdir.

## Kullanım

```
bash araclar/kur.sh                                   # ses modeli, paketler (harita ve şablon dahil)
python3 -I araclar/sablon/kurgu.py spec.json out      # → out/video.mp4, out/rapor.json
python3 -I araclar/sablon/kurgu.py spec.json out --still 30,300   # yalnız önizleme kareleri
```

`spec.json`, `make_short.py` ile aynıdır (`voice`, `blocks`: `image` ya da `map` + `image`, `text`).
Ses, seslendirme aralıkları ve ses düzeyi `make_short.py`'deki işlevlerle üretilir; yalnız görüntü şablondan gelir.
Şablon hata verirse `kurgu.py` sıfırdan farklı kodla çıkar; yalnız geleneksel görsel/harita işi ise zamanlanmış görev `make_short.py` ile devam eder. Karma video veya blok etiketi varsa yedek hatta düşülmez; hatayı düzelt, yeniden dene.

## İlk kare başlığı ve köşe etiketi (isteğe bağlı)

`spec.json`'a üç alan eklenebilir. Hiçbiri yoksa çıktı önceki sürümle bayt bayt aynıdır.

```json
{"voice": "am_michael", "headline": "CUT IN HALF", "label": true, "blocks": [ … ]}
```

| Alan | Değer | Ne yapar |
|---|---|---|
| `headline` | 2–4 kelime | İlk kareden itibaren 1,5 saniye, blok 1 görselinin üstünde büyük yazı. Büyük harfe çevrilir. |
| `headline_y` | sayı (piksel), varsayılan 480 | Başlığın orta yüksekliği. Başlık görselin ana konusunu kapatıyorsa kaydırmak için. |
| `label` | `true` ya da metin | Sağ üstte, filigranla aynı hizada küçük yazı; video boyunca. `true` → "AI reconstruction". |
| `blocks[].say` | metin (isteğe bağlı) | Seslendirilen metin. Varsa ses bundan üretilir, `text` yalnız altyazıda görünür (ör. say "the tenth of August, sixteen twenty-eight", text "10 August 1628"). Cümle sayıları aynı olmalı. Yedek hat (make_short.py) bu alanı bilmez. |

- Başlık en çok üç satıra bölünür. Yazının gerçek genişliği ölçülür; 940 piksele sığan en büyük boyut seçilir
  (en çok 150 px). 120 px'e ulaşan en az satırlı bölme tercih edilir.
- Başlık 190–1150 piksel bandında kalır: filigran ve etiketin altında, altyazının üstünde. `headline_y` başlığı bu
  bandın dışına çıkaramaz.
- İlk karede tam görünür (giriş geçişi yoktur), son 0,2 saniyede söner.
- Kelime sayısı 2–4 dışındaysa ya da alan bozuksa kurgu durmaz; `rapor.json`'da `uyarilar` listesine yazılır.
  Çizilen başlık ve etiket `rapor.json`'da `baslik` ve `etiket` olarak görünür.
- Yedek hat (`make_short.py`) bu alanları kabul eder ama çizmez; `rapor.json`'da `uyarilar`'a yazar.
- İlk kareye bakmak için: `--still 0,20,44`.

## Karma kurgu: gerçek çekim + AI canlandırma

`kurgu.py` tek videoda yerel video kesitleri (`video`) ve görselleri (`image`) destekler. Gerçek çekimin
kullanılacağı anlatım bloğunda `video_start` ile saniye olarak başlangıç seç; isteğe bağlı `video_end` kaynakta
geçilmemesi gereken son sınırdır. Kesit anlatımın hesaplanan blok süresi kadar, 30 fps'e dönüştürülür. Kesit
kısa kalırsa hata verilir; hızlandırma, tekrar, yapay dondurma veya görsele sessizce düşme yapılmaz.
Ayrı kaynak video parçalarını ilk önce doğru sırayla birleştirip kaynak manifestindekilerle toplam boyut ve SHA-256
bakımından doğrula. Kullanım hakkı ve görsel içerik denetlenmeden `Actual footage` etiketini vermeyin.

```json
{
  "headline": "SHIP ON A SHIP",
  "blocks": [
    {"image": "1.jpg", "label": true, "text": "A whole ship is sitting on another."},
    {"video": "yukleme.mp4", "video_start": 3.0, "video_end": 19.0,
     "video_fit": "contain", "label": "Actual footage", "text": "Watch the two vessels align."},
    {"image": "3.jpg", "label": "AI reconstruction", "text": "The deck then rises."}
  ]
}
```

- `video` bir yerel dosya yoludur; `image` veya `map` ile aynı blokta bulunamaz. `video_start` varsayılanı 0;
  `video_end` belirtilmezse kaynak dosyanın sonu sınırdır. Kaynak sesi silinir, mevcut anlatım ve altyazı kalır.
- `video_fit`: `contain` (varsayılan, kadraj korunur, boşluklar koyu renktir) veya `cover` (merkez kırpma; ana
  konu kaybolmadığını karelerle doğrula). Gerekirse uygun kesiti önce kadrajla, kaynak dosyaya dokunma.
- **Video içeren spec'te her blokta `label` zorunlu.** `true` veya `"AI reconstruction"` canlandırma,
  `"Actual footage"` gerçek çekim. Video bloğunun etiketi bu iki ifadeden biri olmalı; harita/şema için kısa
  bir açıklama kullanılabilir. Gerçek görüntü için AI etiketi kullanılmaz; tüm videoya eski `label: true` verme.
- Video giriş/çıkışı ve farklı etiketler arasında sert kesim uygulanır, eski görüntü yeni etiket altında görünmez.
  Görsel-görsel ve aynı etiketli bölümlerde eski geçiş/marka görünümü korunur. `label` hiç olmayan eski
  işler aynı örüntü ile çalışır. Yalnız blok etiketi kullanan (videosuz) işler de desteklenir.
- Raporda `video_kesitleri` ile kullanılan dosya, kaynak aralığı, kare sayısı ve kadraj; `blok_etiketleri` ile
  her bloğun etiket ve kare sınırları görülür. Sınırdan bir önceki ve ilk kareyi, hareketi, özgün sesin
  yokluğunu, anlatım ve altyazıyı kontrol edin. Kısa kaynak/etiket hatasında yayınlanabilir çıktı saymayın.
- #14: DVIDS 556751 yükleme/hizalama çekimini yalnız anlatıma uyan kesitte kullan; 572874 boşaltma çekimini yükleme
  diye kullanma. Gövdede yazı/numara, tanınan kişi veya gömülü yazı olan kesitler mevcut siparişe uygun değilse
  seçilmesin. Geçişte AI canlandırma açıkça etiketli kalır. Açıklamada gerçek çekim kaynağı ve DoD desteği
  olmadığına dair not yer alsın. Tam karma kurgu için ayrı yayın onayı gerekir.

## Kelime zamanlaması

Kokoro modeli kelime süresi vermez. Her kelime fonemlerine ayrılır (ünlüler daha uzun sayılır), cümlenin gerçek
süresi bu ağırlıkla paylaştırılır; cümle içindeki virgül ve noktalar sesteki gerçek duraklamaya sabitlenir.
24 Kasım ölçümünde sapma çoğunlukla 0,1 sn civarı, en çok yaklaşık 0,25 sn.

## Dosyalar

| Dosya | İş |
|---|---|
| `kurgu.py` | Ses, kelime zamanları, altyazı parçaları, şablon girdisi (`sablon.json`), son kodlama |
| `render.mjs` | Remotion paketleme ve üretim (Chrome; `HARITA_CHROME` ile başka yol) |
| `src/Shorts.jsx` | Görünüm: görsel, harita, geçiş, renk katmanı, filigran, altyazı, ilk kare başlığı, köşe etiketi |
| `public/fonts/` | Montserrat (SIL Open Font License 1.1, `OFL.txt`) |

## Süre

2 çekirdekte 44 saniyelik video (bir harita bölümüyle) yaklaşık 5–6 dakika.

## Kabul testi (24 Kasım 2026)

Temiz klondan, bulut oturumunda, Ever Given örneğiyle (`araclar/harita/ornek-ever-given.json`): süre, çözünürlük,
ses düzeyi ve altyazı denetlendi. Sonuç `SABLON.md`'nin sonunda.

### Sonuç: geçti

- Temiz klon (cb18369), `kur.sh` 10 sn (harita ve şablon paketleri kuruldu), `kurgu.py` 6 dk.
- Video: 44,1 sn; 1080×1920; 30 fps; H.264 yuv420p (standart aralık); AAC 48 kHz.
- Ses düzeyi: −15,2 LUFS (hedef −17 ile −13), tepe −4,4 dBFS.
- Altyazı: 29 parça, 119 kelime; karelerde okunuyor, konuşulan kelime vurgulu, alt üçte birde. Filigran sol üstte.
- Harita bölümü (blok 2) şablonun içinde çizildi.

## Kabul testi: ilk kare başlığı ve köşe etiketi (26 Kasım 2026)

04'ün PAKET metni ve görselleriyle (köprü, `04-air-pocket`), bulut oturumunda, 2 çekirdekte.

### Sonuç: geçti

- Alan yokken çıktı aynı: değişiklikten önceki kodla (4a3626c) ve yeni kodla üretilen `video.mp4` bayt bayt aynı
  (sha256 `01e3d962…a77ff0`, 32,8 MB). Şablon girdisi (`sablon.json`) ve ses de aynı.
- Başlıklı deneme (`"headline": "Trapped underwater", "label": true`): 39,6 sn; 1080×1920; 30 fps; H.264 yuv420p
  (standart aralık); AAC 48 kHz; 33,2 MB; `kurgu.py` 3 dk.
- Ses düzeyi: −15,4 LUFS (hedef −17 ile −13), tepe −4,3 dBFS.
- Altyazı: 27 parça, 102 kelime; alt üçte birde, konuşulan kelime vurgulu.
- Başlık: 0. karede tam görünüyor (iki satır), 44. karede yok. Filigran, etiket ve altyazıyla çakışmıyor;
  `headline_y` 0 ve 5000 verildiğinde de bandın içinde kalıyor.
- Etiket: her bloktan alınan karede sağ üstte. 600. karede başlıksız kareden tek fark etiketin kutusu
  (x 787–1027, y 96–126).
- Bölme denemeleri (ilk kare): CUT IN HALF ve SUNK tek satır; A HAND MOVED, TRAPPED UNDERWATER ve CAPSIZED AT THE
  PIER iki satır; sekiz kelimelik metin üç satır. Hiçbiri taşmadı.
- Yedek hat: aynı spec ile `make_short.py` hatasız bitti (1 dk 20 sn); başlık ve etiket çizilmedi, `rapor.json`'da
  uyarı var. Videosu eski kodun alansız çıktısıyla bayt bayt aynı.

## Kanal sesi (16 Aralık 2026'dan itibaren)

Ses ve hız `araclar/ses.json` dosyasından gelir (`af_heart`, 1.05). spec.json'da eski ses (`am_michael`) yazsa da
araç kanal sesini kullanır ve çıktıda `ses: …` satırıyla bildirir. Eski sesi bilerek kullanmak için spec'e
`"voice_lock": true` yaz. Şablon ve yedek hat (make_short.py) aynı ayarı kullanır.

### Karma şablon denetimi (28 Aralık 2026)

`python3 araclar/sablon/test_karma.py` ve `node --test araclar/sablon/test_shorts_timeline.mjs`:
6 kontrol geçti. Video kesitinde kare sayısı, sesin çıkarılması, kısa/geçersiz kaynakların reddi, etiket sınırı ve eski
şablon geçişi doğrulandı. Webpack/Remotion paketlemesi başarılı. #14'ün özgün DVIDS 556751 yükleme kaynağı beş
parçadan toplam SHA-256 `01a8c68b9aaf9c6083ad361c77a1e073870483d553f5fba9d1eb7ad2faa84e72` ile birleştirildi;
2,5–11,0 sn arasındaki 255 kare 1080×1920, 30 fps, sessiz çıktı. Bu kesit teknik denemedir, yayın dosyası değildir.
Yerel test ortamı Chrome çalıştırmada OS izin engeli verdi; nihai Remotion karelerinin gerçek üretim ortamında
`--still` ile kaynak geçişlerinde, ardından tam kurgu ile denetlenmesi gerekir. Başarısız karma üretim otomatik
görsel yedeğe düşmesin.
