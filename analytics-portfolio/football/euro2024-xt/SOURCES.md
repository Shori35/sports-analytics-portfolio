# Veri Kaynakları ve Referanslar — EURO 2024 Expected Threat (xT)

## Birincil Veri Kaynağı
- **StatsBomb Open Data**, `statsbombpy` ile. Competition 55 (UEFA Euro) / Season 282 (2024).
  51 maçın **tüm event'leri** çekildi (`01_fetch.py`).
- Üretilen dosyalar:
  | Dosya | İçerik |
  |-------|--------|
  | `data/moves.parquet` | başarılı pas + Carry: takım, oyuncu, tip, başlangıç/bitiş (x,y) — 89,531 |
  | `data/shots.csv` | her şut: takım, kaleci (savunan), xG, sonuç, period, shot_type — 1,340 |
  | `data/losses.csv` | top kaybı event'leri (başarısız pas, miscontrol, dispossessed, başarısız dribbling) — 11,185 |
  | `../euro2024-goalkeeper/data/keeper_shots.csv` | kaleci analizi için aynı şut tablosu (paylaşımlı) |

## Yöntem: xT'yi veriden hesaplama (Markov zinciri)
Karun Singh'in "Expected Threat" modelini **bu turnuvanın kendi verisinden** kurduk (hazır dış
grid değeri kullanılmadı → tam tekrar üretilebilir):
1. Saha **12×8 = 96 bölge**ye ayrılır (StatsBomb 120×80; her takım x=120'ye hücum eder —
   veri yön-normalize).
2. Her bölge `z` için, o bölgeden yapılan aksiyonlar üç sonuca ayrılır:
   **şut (s)**, **başarılı taşıma/pas ve topu koru (m)**, **top kaybı (L)** — `s+m+L=1`.
3. `E[gol|şut]` = o bölgeden atılan şutların ortalama xG'si.
4. Geçiş matrisi `T(z→z')` = bölge `z`'den yapılan hareketlerin bittiği bölge dağılımı.
5. Özyineleme: `xT(z) = s(z)·E[gol|şut] + m(z)·Σ_z' T(z→z')·xT(z')`, yakınsayana dek yinelenir
   (80 iterasyon). Top kaybı **soğurucu** durumdur (değer 0) → değerin savunma bölgesinde
   sıfıra doğru sönümlenmesini sağlar (gerçekçi gradyan için kritik).
6. Oyuncu xT'si = başarılı her pas/taşıma için `xT(bitiş bölge) − xT(başlangıç bölge)` toplamı.
   Pas ve Carry ayrı toplanır (stil kırılımı).

## Metrik Tanımları
- **Toplam xT:** oyuncunun tüm başarılı hareketlerinin bölge-değer artışı toplamı (turnuva).
- **100-aksiyon başına xT:** verim (hacimden bağımsız).
- Şut değeri kalibrasyonunda **penaltı seansı (period 5)** hariç tutuldu.

## 🆕 v2: Doğrulama & Belirsizlik
- **Model doğrulama:** takım toplam xT (moves) ile takımın gerçek **gol** ve **xG** toplamı
  (shots, attack_team bazında) arasında Pearson korelasyonu → xT'nin dış geçerliliği.
  Sonuç: r(xT, xG) = 0.93, r(xT, gol) = 0.72 (24 takım).
- **Bootstrap %95 CI (cluster/maç-bazlı):** her top oyuncunun (maç × xT) matrisi üzerinden,
  maçlar yerine konarak 3,000 kez yeniden örneklenip toplam xT'nin dağılımı → %2.5–97.5 CI.
  Maç-bazlı (bağımsız gözlem = maç) olduğu için tek-turnuva belirsizliğini doğru yansıtır.
- **Yakınsama tanısı:** her iterasyonda `max|Δ xT|` kaydedilir; 80 iterasyonda ~1e-7'ye iner
  → çözümün tek noktaya yakınsadığı (sabit nokta) gösterilir.

## Önemli Sınırlar
- xT sadece 51 maçlık örneklemle kalibre edildi → az veri olan bölgelerde tahmin gürültülüdür.
- Model top **konum geçişine** dayanır: pasın zorluğunu, baskıyı, alıcının durumunu ölçmez.
- Savunma aksiyonları ve top-dışı hareket (koşu) değerlenmez. Betimleyici.

## Referanslar
- Karun Singh, "Introducing Expected Threat (xT)": https://karun.in/blog/expected-threat.html
- StatsBomb Open Data: https://github.com/statsbomb/open-data ; statsbombpy.
