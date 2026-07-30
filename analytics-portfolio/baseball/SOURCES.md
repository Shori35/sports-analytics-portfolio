# Veri Kaynakları ve Referanslar — Baseball Modülü

## Birincil Veri Kaynağı
- **MLB Statcast / Baseball Savant** — MLB'nin resmi izleme (tracking) sistemi.
  Her vuruşun çıkış hızı, açısı vb. ölçümlerinden beklenen istatistikler hesaplanır.
  - https://baseballsavant.mlb.com/
  - Leaderboard (Expected Statistics): https://baseballsavant.mlb.com/leaderboard/expected_statistics
  - Leaderboard (Exit Velocity & Barrels): https://baseballsavant.mlb.com/leaderboard/statcast

## Veri Erişim Aracı
- **pybaseball** (açık kaynak Python kütüphanesi) — Baseball Savant / FanGraphs /
  Baseball-Reference verilerini çeker.
  - https://github.com/jldbc/pybaseball
  - Kullanılan fonksiyonlar:
    - `statcast_batter_expected_stats(2025, minPA="q")` → wOBA, xwOBA, sapma
    - `statcast_batter_exitvelo_barrels(2025, minBBE=100)` → Barrel%, çıkış hızı, hard-hit%

## Metrik Tanımları (MLB.com Glossary)
- **wOBA (Weighted On-Base Average / Ağırlıklı Sayıya Ulaşma):**
  https://www.mlb.com/glossary/advanced-stats/weighted-on-base-average
- **xwOBA (Expected wOBA / Beklenen wOBA):**
  https://www.mlb.com/glossary/statcast/expected-woba
- **Barrel (Bariyel):**
  https://www.mlb.com/glossary/statcast/barrel
- **Exit Velocity (Çıkış Hızı):**
  https://www.mlb.com/glossary/statcast/exit-velocity

## Kavramsal Referans
- **Regression to the Mean (Ortalamaya Geri Dönüş)** — sabermetrikte tek sezonluk
  sapmaların sonraki sezonda küçülme eğilimi. xwOBA − wOBA sapması bu dönüşün
  yaygın bir öngörü göstergesidir.

## Üretilen Dosyalar (bu analizden)
| Dosya | İçerik |
|-------|--------|
| `data/expected_stats_2025.csv` | Ham beklenen istatistik tablosu (Savant, 2025) |
| `data/exitvelo_barrels_2025.csv` | Ham çıkış hızı / barrel tablosu (Savant) |
| `data/expected_stats_2026.csv` | 2026 doğrulama verisi (Savant) |
| `data/analysis_table_2025.csv` | Birleştirilmiş, sapmaya göre sıralı analiz tablosu |
| `data/validation_2025_vs_2026.csv` | 2025→2026 eşleşmiş doğrulama tablosu |
| `figures/*.png` | Grafikler (fig1–fig5) |
| `report/baseball_xwoba_report.pdf` | Nihai Japonca rapor (7 sayfa) |

> Tüm veriler **kamuya açık**tır ve kod ile birebir yeniden üretilebilir.
> Erişim tarihi: 2026-07 (2025 tam sezon; 2026 devam eden sezon).
