# Kaynaklar — Alperen Şengün 2025-26 Derinlemesine

## Veri Kaynağı
- **stats.nba.com** (`nba_api`), 2025-26:
  - `leaguedashplayerstats` (Base + Advanced, PerGame) — profil, percentil, kıyas.
  - `teamplayeronoffdetails` (Houston, Advanced) — Şengün on/off (ORtg/DRtg/NetRtg).
- Şengün PLAYER_ID = 1630578; Rockets TEAM_ID = 1610612745.

## Metrikler
- Percentil: 主力 (GP≥40 & MIN≥24, 166 oyuncu) içinde.
- Kıyas: Şengün vs Jokić vs Sabonis (PTS/AST/REB/USG%/AST%/TS%).
- On/off: takım rating'i Şengün sahada (ON) vs bench (OFF).

## Ana Sayılar
20.4/6.2/8.9; USG %25.9, AST% %28.2, TS% %56.9. On +3.4 Net (OFF 117.1/DEF 113.7);
Off +8.2 Net (OFF 113.4/DEF 105.2). Jokić AST% 46, Sabonis 21.

## Üretilen Dosyalar
`data/league_base.csv`, `league_adv.csv`, `rox_oncourt.csv`, `rox_offcourt.csv`, `results_sengun.json`;
`fig/fig1-4_*.png`; `report/sengun_deep_dive_report.pdf`.

## Sınırlamalar
On/off birlikte-oynayan/rakip/örnekleme bağımlı (nedensel değil); tek sezon; percentil 主力 içinde.

> Erişim 2026-08. Atıf: **NBA / stats.nba.com**.
