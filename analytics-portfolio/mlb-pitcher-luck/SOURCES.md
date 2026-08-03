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
| `data/results_pitcher.json` | Şans/elit listeleri + korelasyonlar |
| `fig/fig1-4_*.png` | ERA-xERA haritası, şans/şanssız, gerçek-elit, sürücü |
| `report/mlb_pitcher_luck_report.pdf` | ✅ Japonca rapor (5 sayfa) |

## Sınırlamalar
xERA top-kalitesi temelli; sıralama/savunma/park/sakatlık tam yansımaz; 2026 **sezon ortası**;
korelasyon ≠ nedensellik; bip≥120; starter/reliever ayrımı yok.

> Veri: Baseball Savant / MLB Statcast, erişim 2026-08. Atıf: **Baseball Savant / MLB Statcast**.
