# Veri Kaynakları ve Referanslar — Lakers Şut Profili & Savunma

## Birincil Veri Kaynağı
- **stats.nba.com** (`nba_api` üzerinden), 2025-26 sezonu, tüm 30 takım.
  - Endpoint: `leaguedashteamshotlocations` — `distance_range="By Zone"`, `per_mode_detailed="PerGame"`.
  - `measure_type_simple="Base"` → **ofans** (takımın attığı şutlar, bölge bazlı FGM/FGA/FG%).
  - `measure_type_simple="Opponent"` → **savunma** (rakibe verilen şutlar, OPP_FGM/FGA/FG%).
  - Lakers TEAM_ID = 1610612747.

## Bölgeler
Restricted Area (rim), In The Paint (Non-RA), Mid-Range, Left/Right Corner 3 (→ Corner 3),
Above the Break 3. Backcourt analiz dışı. "Pay" = 5 bölge toplamına oran.

## Metrik Tanımları
- **Şut diyeti (pay %):** bölge FGA / 5-bölge toplam FGA.
- **Verim (ofans):** bölge FG%; **Verim (savunma):** rakip FG% (düşük = iyi).
- **Rim/Mid/3P oranı:** rim = Restricted Area; 3P = Corner 3 + Above the Break 3; mid = Mid-Range.
- **Lig ortalaması:** 30 takım ortalaması (pay için takım-paylarının ortalaması; FG% için FGA-ağırlıklı).
- **Sıralama:** 30 takım içinde.

## Ana Bulgular (özet)
- Ofans: rim %26.8 (22.), 3P %39.4 (22.) — lig-altı hacim; ama rim FG% %74.4 (elit).
- Savunma: rakip rim FG% %72.0 (lig %67.0) — zayıf rim koruması; dış çizgi idare eder.

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/lal_offense_shotloc.csv` | 30 takım ofans şut bölgeleri |
| `data/lal_defense_shotloc.csv` | 30 takım savunma (rakip) şut bölgeleri |
| `data/results_shots.json` | Hesaplanan sonuçlar (rapor girdisi) |
| `fig/fig1-5_*.png` | Ofans diyet/FG%, savunma diyet/FG%, özet |
| `report/lakers_shot_profile_report.pdf` | ✅ Japonca rapor (4 sayfa) |

## Sınırlamalar
Bölge FG% şut zorluğunu/savunucu mesafesini içermez; serbest atış hariç; takım toplamı
(lineup düzeltmesiz); tek sezon. Betimleyici analiz — nedensel değil.

> Veri: stats.nba.com (nba_api), erişim 2026-08. Atıf: **NBA / stats.nba.com**.
