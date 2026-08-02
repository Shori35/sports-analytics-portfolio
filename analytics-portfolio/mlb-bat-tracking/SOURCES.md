# Veri Kaynakları ve Referanslar — MLB 2026 Bat Tracking

## Birincil Veri Kaynakları
- **Baseball Savant — Bat Tracking Leaderboard** (per-batter, 2026, ≥100 competitive swing).
  - URL: `https://baseballsavant.mlb.com/leaderboard/bat-tracking?...&type=batter&csv=true`
  - Erişim: `requests` + tarayıcı User-Agent (varsayılan urllib 403 alır), CSV olarak.
  - Alanlar: `avg_bat_speed`, `swing_length`, `hard_swing_rate`, `squared_up_per_swing`,
    `blast_per_swing`, `whiff_per_swing`, `contact`, `batter_run_value` …
- **pybaseball / Statcast** (2026):
  - `statcast_batter_expected_stats(2026, minPA=100)` → `woba`, `est_woba` (xwOBA), `est_slg`.
  - `statcast_batter_exitvelo_barrels(2026, minBBE=50)` → `brl_percent` (barrel%), `avg_hit_speed`, `ev95percent`.
- Merge anahtarı: **MLBAM player id** (bat-tracking `id` = expected/exitvelo `player_id`).

## Bat Tracking Nedir?
MLB'nin 2024'ten beri yayınladığı Hawk-Eye tabanlı savırma ölçümü: **bat speed** (temas
noktası civarı savırma hızı, mph), **swing length** (savırma yolu uzunluğu, ft),
**squared-up** (potansiyel çıkış hızının ne kadarını yakaladığı = isabet kalitesi),
**blast** (hızlı **ve** squared-up = en iyi savırmalar).

## Metrik / Tanımlar
- **blast_per_swing:** savırma başına "blast" (hızlı+isabetli) oranı — en iyi swing kalitesi.
- **squared_up_per_swing:** savırma başına "ortadan yakalama" oranı.
- **whiff_per_swing:** savırma başına boş geçme.
- **barrel% (brl_percent):** ideal çıkış hızı+açısı kombinasyonu (uzun vuruş) oranı.
- **xwOBA (est_woba):** beklenen wOBA — üretim/verimlilik göstergesi.
- Korelasyonlar Pearson r (çift bazlı, eksikler atılarak).

## Ana Bulgular (özet)
- bat speed↔barrel% r=0.68 (güç); bat speed↔whiff r=0.53 (bedel); bat speed↔xwOBA r=0.34.
- **blast↔xwOBA r=0.68** (en güçlü öngörücü). Lig ort. bat speed 71.9 mph.

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/bat_tracking_2026.csv` | Savant bat-tracking LB (459 vurucu) |
| `data/expected_stats_2026.csv` | xwOBA/est_SLG (pybaseball) |
| `data/exitvelo_barrels_2026.csv` | barrel%/exit velo (pybaseball) |
| `data/results_bat.json` | Korelasyonlar + liderler + sonuçlar |
| `fig/fig1-5_*.png` | Hız→güç, hız→whiff, quadrant, liderler, öngörücüler |
| `report/mlb_bat_tracking_report.pdf` | ✅ Japonca rapor (5 sayfa) |

## Sınırlamalar
Korelasyon ≠ nedensellik; bat speed küme/count/hedefe bağlı; 2026 **sezon ortası** (değerler
kesin değil, ≥100 savırma); barrel/xwOBA batted-ball temelli; selektivite/koşu kapsam dışı.

> Veri: Baseball Savant / Statcast (MLB Advanced Media), erişim 2026-08.
> Atıf: **Baseball Savant / MLB Statcast**.
