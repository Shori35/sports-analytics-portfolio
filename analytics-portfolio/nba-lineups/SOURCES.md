# Veri Kaynakları ve Referanslar — NBA Lineup Optimization

## Birincil Veri Kaynağı
- **stats.nba.com**, `nba_api` (`leaguedashlineups`):
  - `group_quantity=5`, `measure_type='Advanced'`, `per_mode='Totals'`, 2024-25 Regular Season.
  - Sütunlar: GROUP_NAME (5 oyuncu), TEAM_ABBREVIATION, GP, MIN, OFF/DEF/NET_RATING, PACE, TS_PCT.
  - `data/lineups.csv` (2,000 birim). Filtre: MIN ≥ 100 → 104 birim.

## Metrik Tanımları
- **Net Rating:** 100 possession başına (hücum rating − savunma rating) = birimin averajı.
- **Off/Def Rating:** 100 poss başına üretilen / yenilen sayı.
- **Az kullanılan cevher:** NET ≥ +8 ve süre < medyan (154 dk). **Fazla kullanılan:** NET ≤ −5 ve
  süre ≥ medyan.

## Önemli Sınırlar
- **Küçük örneklem:** ≥100 dk bile yalnız birkaç yüz possession → net rating **yüksek varyanslı**;
  tek maçlık patlamalar sıralamayı bozabilir.
- Rakip kalitesi, çöp-zaman (garbage time), maç bağlamı **kontrol edilmedi**.
- "Az kullanılan cevher"in az oynaması sakatlık, matchup veya yorgunluk kaynaklı olabilir →
  "daha çok kullan" önerisi bağlamsız verilmemeli.
- Tek sezon, betimleyici.

## Referanslar
- nba_api: https://github.com/swar/nba_api ; NBA Stats lineup data.
- Lineup/net rating yaklaşımı: Cleaning the Glass, PBP Stats gibi kaynaklarda standarttır.
