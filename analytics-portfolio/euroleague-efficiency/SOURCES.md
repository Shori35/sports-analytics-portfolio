# Veri Kaynakları ve Referanslar — EuroLeague Team Efficiency

## Birincil Veri Kaynağı
- **EuroLeague resmi API**, `euroleague_api` paketi (season=2024 → 2024-25 sezonu):
  - `TeamStats.get_team_stats_single_season(endpoint='traditional', PerGame)` → maç başına
    2P/3P/FT made+attempted, offensive/defensive rebounds, turnovers, points, vb.
  - `... endpoint='advanced'` → eFG%, TS%, OREB%, DREB%, turnoversRatio, freeThrowsRate, 3P rate.
  - `Standings.get_standings(season=2024, round_number=34)` → position, gamesWon, pointsFor,
    pointsAgainst (savunma verimi için gerekli).
  - `team.code` ↔ `club.code` ile birleştirildi. 18 takım. → `data/*.csv`.

## Metrik Tanımları
- **Possession (poss):** `2PA + 3PA − OREB + TO + 0.44×FTA` (Dean Oliver formülü, maç başına).
- **Offensive Rating (ORtg):** `(pointsFor/maç) / poss × 100`.
- **Defensive Rating (DRtg):** `(pointsAgainst/maç) / poss × 100` (rakip poss ≈ kendi poss varsayımı).
- **Net Rating:** ORtg − DRtg.
- **Four Factors (advanced):** eFG%, turnoversRatio (TOV%), OREB%, freeThrowsRate (FT%).
- Türk takımı bayrağı: takım adında "Fenerbah" veya "Efes" geçenler.

## 🆕 v2: Four Factors Regresyonu (hangi faktör kazandırıyor?)
- **Model:** `ORtg ~ eFG + TOV + OREB + FTr`, tüm değişkenler z-skorla standartlaştırılmış → katsayılar
  **standardize β** (doğrudan göreli önem). `statsmodels.api.OLS`.
- **Neden ORtg (Net değil):** bu veride yalnız takımın **hücum** Four Factors'ı var; dolayısıyla
  hedef hücum verimi (ORtg). Savunma versiyonu (rakibin faktörleri) API'de ayrı gelmiyor.
- **Sonuç:** R²=0.94; β(eFG)=+0.75 (p<0.001), β(TOV)=−0.44 (p<0.001), β(OREB)=+0.16 (p=0.055),
  β(FTr)=+0.14 (p=0.099). Sıralama Dean Oliver'ın 40/25/20/15 ağırlıklarıyla uyumlu.
- n=18 az → 95% CI geniş, alt 2 faktör sınırda anlamlı. Net↔win% r=0.93 (yapı geçerliliği).

## Önemli Sınırlar
- Possession **tahmindir**; savunma verimi için rakip possession'ı kendi possession'ına eşit
  varsaydık (sezon boyunca makul yaklaşım, ama tam değil).
- Yalnız **regular season** (playoff/Final Four hariç). Tek sezon.
- Verim, rakip kalitesi ve fikstür zorluğunu tam kontrol etmez.

## Referanslar
- Dean Oliver, "Basketball on Paper" (Four Factors, possession formülü).
- euroleague_api: https://github.com/giasemidis/euroleague_api ; EuroLeague resmi feed.
