# Veri Kaynakları ve Referanslar — MLB wOBA Forecast (Signature)

## Birincil Veri Kaynağı
- **Baseball Savant (MLB Statcast)**, `pybaseball` ile:
  - `statcast_batter_expected_stats(year, minPA=100)` → pa, ba/est_ba, slg/est_slg, woba, est_woba
    (xwOBA), est_woba_minus_woba_diff.
  - `statcast_batter_exitvelo_barrels(year, minBBE=30)` → avg_hit_speed, ev95percent (hard-hit%),
    brl_percent (barrel%), brl_pa, anglesweetspotpercent.
  - Sezonlar 2021-2026, `player_id` ile birleştirilip `data/hitter_seasons.csv` (4,330 oyuncu-sezon).

## Yöntem
- **Çiftler (N→N+1):** her iki sezon da ≥250 PA olan oyuncular; özellikler yıl N'den, hedef
  wOBA yıl N+1'den → 1,106 çift.
- **Özellikler:** est_woba, woba, est_woba−woba farkı, est_slg, est_ba, brl_percent,
  avg_hit_speed, ev95percent, anglesweetspotpercent.
- **Zaman-bazlı bölme (sızıntısız):** train = N≤2023 (hedef 2022/23/24), test = N=2024 (hedef
  2025), live = N=2025 (hedef 2026, devam eden).
- **Modeller:** Naif (bu sezon wOBA), xwOBA baz, Ridge (StandardScaler + α=3), Gradient Boosting
  (300 ağaç, derinlik 3, lr 0.03). scikit-learn.
- **Metrikler:** RMSE, MAE, R² (tutulan set). %80 tahmin aralığı = |artık|'ların %80 persentili.
- **Yapışkanlık:** her sinyalin yıl-yıl (N, N+1) korelasyonu — düşük wOBA yapışkanlığı =
  regression-to-mean'in kaynağı.

## Metrik Tanımları
- **wOBA:** weighted On-Base Average (sonuç; şans içerir). **xwOBA (est_woba):** top hızı/açısına
  dayalı beklenen wOBA (implicit skill). **Barrel%:** ideal hız+açı kombinasyonu oranı.
- **RMSE (×1000):** wOBA ~0.3xx ölçeğinde olduğundan 1000 ile ölçeklendi (ör. 28 = 0.028 wOBA).

## Önemli Sınırlar
- **Hayatta kalma yanlılığı:** yalnız iki sezon da ≥250 PA olanlar; kötü gidip oyun kaybedenler düşer.
- Yaş, pozisyon, park faktörü, sakatlık **kullanılmadı** (bilinçli sadelik; genişletme alanı).
- Birey-tek-yıl tahmini yüksek varyanslıdır (R² ılımlı); değer sistematik edge + göreli sıralamadadır.
- Tek zaman-bazlı holdout (2024→2025); daha sağlam için çoklu-kat zaman serisi CV eklenebilir.
- 2026 tahminleri **devam eden sezon** içindir → sonuç değil, tahmindir.

## Referanslar
- Baseball Savant / Statcast xwOBA metodolojisi; pybaseball: https://github.com/jldbc/pybaseball
- Regression to the mean & "skill vs luck": sabermetrics (ör. Tango, "The Book").
