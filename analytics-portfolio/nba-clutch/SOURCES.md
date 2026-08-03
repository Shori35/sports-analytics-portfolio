# Veri Kaynakları ve Referanslar — NBA 2025-26 Clutch

## Birincil Veri Kaynağı
- **stats.nba.com**, `nba_api` Python paketi ile.
  - `leaguedashplayerclutch` (Clutch = **Last 5 Minutes**, point_diff **5**), Base / Totals →
    `data/clutch_totals.csv` (492 oyuncu).
  - `leaguedashplayerstats` Base / Totals → tam-maç bazlığı için `data/overall_totals.csv` (582).
- Clutch tanımı, stats.nba.com'un standart "Clutch" filtresidir (maçın son 5 dakikası ve skor
  farkının ≤5 olduğu anlar).

## Metrik Tanımları
- **TS% (True Shooting):** `PTS / (2 × (FGA + 0.44 × FTA))`. Serbest atış ve 3'lük değerini
  içeren gerçek skorlama verimi. Hem clutch hem tam-maç için hesaplandı.
- **Clutch 36-dk sayı:** `clutch PTS / clutch MIN × 36` → prime zamanda topu ne kadar
  üstlendiğinin (hacim) göstergesi.
- **Artış/azalış (ts_delta):** `clutch TS% − tam-maç TS%`. Pozitif = prime zamanda daha verimli.
- **Qualifier:** ≥40 clutch FGA (istikrarlı bir clutch TS% için yeterli hacim) → 45 oyuncu.

## Analiz Yöntemi
- Clutch ve tam-maç tabloları PLAYER_ID üzerinden birleştirildi.
- Çeyrekler: clutch hacim (medyan) × clutch TS% (lig ort. %58.1) ile 2×2. Bucket'lar:
  gerçek clutch (yüksek-yüksek), hacim ama verimsiz (yüksek hacim / düşük TS), verimli ama
  ikincil (düşük hacim / yüksek TS), sessiz (düşük-düşük).
- Yükselen/küçülen: en yüksek/en düşük ts_delta'lar.

## Önemli Sınır: küçük örneklem = varyans
Clutch dakikaları çok az (oyuncu başına toplam ~1-3 saat). Tek sezonluk clutch verimi **büyük
ölçüde şans/varyans** taşır; "X clutch, Y değil" ifadeleri nedensel değil betimleyicidir.
Yıldan yıla clutch performansı zayıf tekrarlanır (literatür). Tek sezon.

## Referanslar
- stats.nba.com Clutch tanımı; nba_api: https://github.com/swar/nba_api
- TS% metodolojisi: Basketball-Reference (True Shooting Percentage).
