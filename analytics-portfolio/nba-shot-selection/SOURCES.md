# Kaynaklar — NBA Şut Seçimi & 3-Sayı Devrimi

## Veri Kaynağı
- **stats.nba.com** (`nba_api`):
  - `leaguedashteamshotlocations` (Base, By Zone, PerGame) — 2025-26 **ve** 2013-14, 30 takım.
  - `leaguedashteamstats` (Advanced) — 2025-26 OFF_RATING (verimlilik korelasyonu için).

## Metrikler
- **Şut diyeti:** 5 bölge (rim/paint/mid/köşe-3/above-break-3) FGA payı.
- **rim+3 oranı:** rim + köşe-3 + above-break-3 payı ("moreyball" göstergesi).
- **ORtg:** 100 possession başına sayı. Korelasyon: Pearson r.

## Ana Sayılar
- Lig 3P payı 25.7% → 41.5%; mid 26.9% → 10.0% (2013-14 → 2025-26).
- rim+3 ↔ ORtg r=0.01; mid ↔ ORtg r=-0.04 (2025-26).

## Üretilen Dosyalar
`data/shotloc_2025_26.csv`, `shotloc_2013_14.csv`, `team_adv_2025_26.csv`, `results_shotsel.json`;
`fig/fig1-4_*.png`; `report/nba_shot_selection_report.pdf`.

## Sınırlamalar
İki-kesit karşılaştırma; ORtg çok-faktörlü (korelasyon nedensel değil); FGA-tabanlı (FT hariç).

> Erişim 2026-08. Atıf: **NBA / stats.nba.com**.
