# Veri Kaynakları ve Referanslar — MLB League Trends Forecast

## Birincil Veri Kaynağı
- **MLB Stats API** (resmi): `teams/stats?season=YYYY&group=hitting&stats=season&sportId=1`
  → 30 takım toplanarak lig totali (strikeOuts, baseOnBalls, homeRuns, atBats, hits,
  plateAppearances). Sezonlar 2000-2025 → `data/league_trends.csv` (26 sezon).

## Metrik Tanımları
- **Strikeout oranı (k_rate):** SO/PA. **Walk (bb_rate):** BB/PA. **HR oranı (hr_rate):** HR/PA.
- **Batting average:** hits/atBats. **TTO oranı:** (SO+BB+HR)/PA (savunmasız vuruşlar).

## Yöntem: ARIMA
- Strikeout oranına ARIMA uyduruldu; düzen (p,d,q) birkaç aday arasından **AIC** ile seçildi
  (statsmodels `ARIMA`). Seçilen: ARIMA(1,1,1).
- 3 adımlık tahmin + %95 tahmin aralığı (`get_forecast`, `conf_int`).

## Önemli Sınırlar
- **26 noktalı kısa yıllık seri:** hem düzen seçimi hem tahmin belirsizliği yüksek; tahmin aralığı
  geniş.
- ARIMA **mevcut eğilimin sürdüğünü** varsayar; yapısal kırılmaları (kural değişiklikleri —
  2023 shift yasağı/pitch clock gibi) ekstrapolasyonla öngöremez.
- Lig toplamı; takım/oyuncu heterojenliğini göstermez.

## Referanslar
- Box-Jenkins ARIMA metodolojisi; statsmodels tsa.
- "Three True Outcomes" kavramı (sabermetrics). MLB Stats API: https://statsapi.mlb.com/
