# Veri Kaynakları ve Referanslar — MLB wOBA Forecast (Signature)

## Birincil Veri Kaynağı
- **Baseball Savant (MLB Statcast)**, `pybaseball` ile:
  - `statcast_batter_expected_stats(year, minPA=100)` → pa, ba/est_ba, slg/est_slg, woba, est_woba
    (xwOBA), est_woba_minus_woba_diff.
  - `statcast_batter_exitvelo_barrels(year, minBBE=30)` → avg_hit_speed, ev95percent (hard-hit%),
    brl_percent (barrel%), brl_pa, anglesweetspotpercent.
  - Sezonlar 2021-2026, `player_id` ile birleştirilip `data/hitter_seasons.csv` (4,330 oyuncu-sezon).
- **🆕 Yaş:** MLB Stats API (`statsapi.mlb.com/api/v1/people`) `birthDate` → 1 Temmuz konvansiyonuyla
  sezon yaşı. %100 kapsama (1,635/1,635 oyuncu).

## Yöntem (v2)
- **Çiftler (N→N+1):** her iki sezon da ≥250 PA; özellikler yıl N'den, hedef wOBA + PA yıl N+1'den → 1,106 çift.
- **Özellikler:** est_woba, woba, est_woba−woba farkı, est_slg, est_ba, brl_percent,
  avg_hit_speed, ev95percent, anglesweetspotpercent, **age**.
- **🆕 Walk-forward CV (sızıntısız):** hedef yıl T için train = N≤T-2, test = N==T-1; T∈{2023,2024,2025}.
  Skorlar 3 katın ortalaması + yıl-yıl yayılım. live = N=2025 (hedef 2026, devam eden).
- **🆕 PA-ağırlıklı eğitim:** Ridge/GBM `sample_weight = pa_next` (düşük-PA hedef daha gürültülü → az ağırlık).
- **Modeller:** Naif (bu sezon wOBA), xwOBA baz, Ridge (StandardScaler + α=3), Gradient Boosting
  (300 ağaç, derinlik 3, lr 0.03). scikit-learn.
- **Metrikler:** RMSE, MAE, R² (3-yıl ort.). %80 PI = katlar arası havuzlanan |artık|'ların %80 persentili.
- **🆕 Yaş ablasyonu:** base vs base+age walk-forward RMSE farkı → yaşın marjinal katkısı.
- **🆕 Survivorship ölçümü:** ≥250 PA olup ertesi yıl çift kuramayanların oranı ve wOBA'sı.
- **Yapışkanlık:** her sinyalin yıl-yıl (N, N+1) korelasyonu — düşük wOBA yapışkanlığı = RTM kaynağı.

## Metrik Tanımları
- **wOBA:** weighted On-Base Average (sonuç; şans içerir). **xwOBA (est_woba):** top hızı/açısına
  dayalı beklenen wOBA (implicit skill). **Barrel%:** ideal hız+açı kombinasyonu oranı.
- **RMSE (×1000):** wOBA ~0.3xx ölçeğinde olduğundan 1000 ile ölçeklendi (ör. 28 = 0.028 wOBA).
- **Yaş (1 Temmuz):** sezon − doğum yılı, doğum 1 Temmuz'dan sonraysa −1.

## Önemli Sınırlar
- **Hayatta kalma yanlılığı (nicelleştirildi):** iki sezon da ≥250 PA şartı; 2024'te uygun olanların
  ~%31'i ertesi yıl düşüyor ve düşenlerin wOBA'sı daha düşük (0.296 vs 0.323) → hata iyimser sapabilir.
- **Yaş redundant:** modele katkısı ~0 (−%0.1); xwOBA/top-kalitesi yaşı zaten içeriyor. Yorumlanabilirlik
  için tutuldu. Pozisyon/park/sakatlık kullanılmadı (genişletme alanı).
- Birey-tek-yıl tahmini yüksek varyanslıdır (R² ılımlı); değer sistematik edge + göreli sıralamadadır.
- 2026 tahminleri **devam eden sezon** içindir → sonuç değil, tahmindir.

## Referanslar
- Baseball Savant / Statcast xwOBA metodolojisi; pybaseball: https://github.com/jldbc/pybaseball
- Walk-forward (rolling-origin) validation: zaman serisi tahmininde standart. MLB Stats API (yaş).
- Regression to the mean & "skill vs luck": sabermetrics (ör. Tango, "The Book").
