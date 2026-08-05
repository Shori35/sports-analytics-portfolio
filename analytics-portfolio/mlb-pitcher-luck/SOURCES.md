# Veri Kaynakları ve Referanslar — MLB 2026 Atıcı Şans/Regresyon (ERA vs xERA)

## Birincil Veri Kaynakları
- **Baseball Savant — Expected Statistics Leaderboard (type=pitcher), 2026.**
  - URL: `https://baseballsavant.mlb.com/leaderboard/expected_statistics?type=pitcher&year=2026&min=q&csv=true`
  - Erişim: `requests` + tarayıcı User-Agent (varsayılan urllib 403 alır), CSV.
  - Alanlar: `era`, `xera`, `era_minus_xera_diff`, `woba`, `est_woba` (xwOBA-against),
    `ba/est_ba`, `slg/est_slg`, `pa`, `bip`.
- **pybaseball / Statcast** (2026): `statcast_pitcher_exitvelo_barrels(2026, minBBE=50)` →
  `brl_percent` (被barrel%), `ev95percent` (被hard-hit%), `avg_hit_speed`.
- Merge anahtarı: **MLBAM player_id**.

## Neden Savant (FanGraphs değil)?
pybaseball `pitching_stats` (FanGraphs; ERA/FIP/xFIP/SIERA/BABIP/LOB%) şu an **HTTP hatası**
veriyor (FanGraphs sayfa yapısı değişikliği). Bu yüzden analiz **Statcast-native** kuruldu:
ERA vs **xERA** (Baseball Savant). xERA, izin verilen top-kalitesinden (被 exit velo/açı)
türetilen beklenen ERA'dır.

## 🆕 v2: Çok-Sezon Regresyon-to-Mean (2021-2026)
- **Ek veri:** aynı Savant leaderboard'u 2021-2026 için (min=100) çekilir →
  `data/pitcher_expected_multi.csv` (2,554 atıcı-sezon).
- **Çiftler:** her ardışık sezon (≥300 batter-faced) `gap_N = ERA−xERA`, `Δ = ERA_{N+1}−ERA_N`.
  555 çift, 5 sezon-çifti.
- **Regresyon eğimi (Δ ~ gap):** ~−1 ise sapmanın tamamı ertesi yıl geri döner. Sonuç −0.98
  (bootstrap 95%CI [−1.13, −0.83], 10,000 tekrar) → **~%98 geri dönüş = neredeyse saf şans**.
- **Öngörü kıyası:** r(ERA_N, ERA_{N+1})=0.24 vs r(xERA_N, ERA_{N+1})=0.35 → xERA daha öngörülü.

## Metrik / Tanımlar
- **xERA (期待ERA):** İzin verilen top-kalitesine dayalı beklenen ERA. Şansı (BABIP,
  sıralama, strand-rate) dışlar → gerçek beceriye yakın.
- **ERA − xERA:** negatif = şanslı (sonuçlar içerikten iyi, ERA'nın yükselmesi beklenir);
  pozitif = şanssız (ERA'nın düşmesi beklenir).
- **被barrel% (brl_percent allowed):** ideal çıkış hızı+açısı (uzun vuruş) izin oranı.
- Korelasyonlar Pearson r.

## Ana Bulgular (özet)
- |ERA−xERA| ort. 0.76. Şanslı: Sugano (4.47/7.22), Rodriguez, Kelly. Şanssız: Senga
  (8.66/5.27), Sterner, Perkins. Elit (düşük xERA): Misiorowski, Varland, Taylor.
- 被barrel% ↔ xERA r=0.60; xwOBA-against ↔ xERA r=0.99 (tanımsala yakın).

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/pitcher_expected_2026.csv` | Savant expected-stats (ERA/xERA/xwOBA), 366 atıcı |
| `data/pitcher_exitvelo_2026.csv` | 被barrel%/被hard-hit% (pybaseball) |
| `data/pitcher_expected_multi.csv` | 🆕 2021-2026 ERA/xERA (çok-sezon regresyon için) |
| `data/results_pitcher.json` | Şans/elit listeleri + korelasyonlar + multiseason |
| `fig/fig1-4_*.png` | ERA-xERA haritası, şans/şanssız, gerçek-elit, sürücü |
| `fig/fig5_multiseason.png` | 🆕 çok-sezon regresyon-to-mean + xERA öngörü kıyası |
| `report/mlb_pitcher_luck_report.pdf` | ✅ Japonca rapor (6 bölüm) |

## Sınırlamalar
xERA top-kalitesi temelli; sıralama/savunma/park/sakatlık tam yansımaz; 2026 **sezon ortası**;
korelasyon ≠ nedensellik; bip≥120; starter/reliever ayrımı yok.

> Veri: Baseball Savant / MLB Statcast, erişim 2026-08. Atıf: **Baseball Savant / MLB Statcast**.
