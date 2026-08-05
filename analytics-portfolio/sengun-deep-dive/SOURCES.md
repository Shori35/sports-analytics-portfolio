# Kaynaklar — Alperen Şengün 2025-26 Derinlemesine

## Veri Kaynağı
- **stats.nba.com** (`nba_api`), 2025-26:
  - `leaguedashplayerstats` (Base + Advanced, PerGame) — profil, percentil, kıyas.
  - `teamplayeronoffdetails` (Houston, Advanced) — Şengün on/off (ORtg/DRtg/NetRtg).
  - 🆕 `playergamelog` (Şengün, 72 maç) — percentil sıralamalarına bootstrap CI için.
- Şengün PLAYER_ID = 1630578; Rockets TEAM_ID = 1610612745.

## Metrikler
- Percentil: 主力 (GP≥40 & MIN≥24, 166 oyuncu) içinde.
- On/off: takım rating'i Şengün sahada (ON) vs bench (OFF).

## 🆕 v2: Veri-Güdümlü Comps + Belirsizlik
- **kNN benzerlik:** 主力 oyuncular [PTS, AST, REB, STL, BLK, USG%, AST%, TS%] üzerinde z-skorla
  standartlaştırılır; Şengün'e **öklid mesafesi** en küçük 6 oyuncu = veri-güdümlü comps
  (el-seçimi Jokić/Sabonis yerine). Sonuç: Barnes 1.54, Flagg 1.71, LeBron 2.01, J. Johnson,
  Banchero, Avdija — point-forward kümesi.
- **Bootstrap %95 CI:** Şengün'ün 72 maçlık logu 10,000 kez yeniden örneklenir; her örnekte
  sezon ortalaması ve **lig içindeki percentil sırası** yeniden hesaplanır → CI. Yalnız box-score'dan
  hesaplanabilen metrikler (PTS/AST/REB/STL/BLK ve PTS,FGA,FTA'dan TS%). USG%/AST% (advanced rate)
  için nokta tahmini korunur.

## Ana Sayılar
20.4/6.2/8.9; USG %25.9, AST% %28.2, TS% %56.9. On +3.4 Net (OFF 117.1/DEF 113.7);
Off +8.2 Net (OFF 113.4/DEF 105.2). Jokić AST% 46, Sabonis 21.

## Üretilen Dosyalar
`data/league_base.csv`, `league_adv.csv`, `rox_oncourt.csv`, `rox_offcourt.csv`, `results_sengun.json`;
`fig/fig1-4_*.png`; `report/sengun_deep_dive_report.pdf`.

## Sınırlamalar
On/off birlikte-oynayan/rakip/örnekleme bağımlı (nedensel değil); tek sezon; percentil 主力 içinde.

> Erişim 2026-08. Atıf: **NBA / stats.nba.com**.
