# Veri Kaynakları ve Referanslar — MLB Pythagorean

## Birincil Veri Kaynağı
- **MLB Stats API** (resmi, ücretsiz, auth yok): `https://statsapi.mlb.com/api/v1/standings`
  `?leagueId=103,104&season=2025&standingsTypes=regularSeason`.
  - Her takım için: wins, losses, runsScored (RS), runsAllowed (RA). → `data/teams_2025.csv` (30 takım).
- **Neden bu kaynak?** pybaseball `standings(2025)` boş döndü; `schedule_and_record` ve FanGraphs
  `team_batting/team_pitching` **403/scraper hatası** verdi. MLB Stats API stabil ve resmîdir.

## Metrik Tanımları
- **Pythagorean beklenen galibiyet oranı:** `RS^k / (RS^k + RA^k)`, k=1.83 (standart).
- **Beklenen galibiyet:** oran × oynanan maç. **Şans (luck):** gerçek galibiyet − beklenen galibiyet.
- **Fit edilen k:** bu sezonun verisine en iyi uyan üstel (scipy `minimize_scalar`, en küçük kareler).
- **Averaj (run differential):** RS − RA.

## Yöntem
- 30 takım için beklenen galibiyet, şans, averaj hesaplandı.
- Averaj↔galibiyet korelasyonu (Pearson), Pythagorean ortalama mutlak hata (MAE, galibiyet).
- Averaj→galibiyet doğrusal regresyon (scipy.stats.linregress) → "~10 sayı ≈ 1 galibiyet".

## Önemli Sınırlar
- Pythagorean bir **yaklaşımdır**; üstel k skor ortamına bağlıdır (Pythagenpat: k ≈ (RS+RA/maç)^0.287).
- Tek sezon. "Şans" bileşeni yalnız tesadüf değildir — bullpen kullanımı, yakın-maç yönetimi gibi
  kısmen tekrarlanabilir öğeler de içerir; yine de yıldan yıla büyük ölçüde regrese olur.

## Referanslar
- Bill James, Pythagorean expectation; Pythagenpat (David Smyth / "US Patriot").
- MLB Stats API: https://statsapi.mlb.com/
