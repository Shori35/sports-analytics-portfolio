# Veri Kaynakları ve Referanslar — MLB Pitch-Clock Effect

## Birincil Veri Kaynağı
- **MLB Stats API** (resmi, ücretsiz, auth yok):
  - Lig hitting totalleri: `/api/v1/teams/stats?season=YYYY&group=hitting&stats=season&sportId=1`
    → 30 takım toplanarak lig totali (stolenBases, caughtStealing, runs, atBats, hits, BB, HBP,
    SF, strikeOuts, plateAppearances, gamesPlayed).
  - Maç süresi: her sezon `schedule` (gameType=R) → gamePk'ler; rastgele ~55 maçın
    `/game/{pk}/boxscore` `info` alanındaki **'T'** (game time, ör. "2:20.") ayrıştırıldı.
  - Sezonlar 2021-2025 → `data/league_by_season.csv`.

## Metrik Tanımları
- **games** = gamesPlayed/2 (her maç 2 takım). **çalma/maç** = SB/games (iki takım toplamı).
- **çalma başarı** = SB/(SB+CS). **sayı/maç** = runs/gamesPlayed (takım başına ~4.4).
- **ortalama** = hits/atBats. **strikeout oranı** = SO/PA.
- **Önce** = 2021-22 ortalaması, **Sonra** = 2023-25 ortalaması.

## Yöntem Notu: doğal deney / önce-sonra
Pitch clock 2023'te tüm ligde aynı anda yürürlüğe girdi → **kontrol grubu yok**. Bu bir
**önce-sonra (interrupted time series)** karşılaştırmasıdır; kesin nedensel çıkarım için kontrol
grubu gerekir. Yine de değişimin **büyüklüğü** ve **zamanlamanın** kuralla birebir örtüşmesi,
kuralın ana etken olduğunu güçlü biçimde destekler.

## Önemli Sınırlar
- Eşzamanlı diğer kural değişiklikleri (2023 defensive shift yasağı) etkileri karışabilir.
- Top canlılığı, hava, kadro gibi yıllık varyanslar da katkı yapabilir.
- Maç süresi örneklem-tabanlıdır (yıl başına ~50 maç) → küçük örneklem hatası.

## Referanslar
- MLB 2023 kural değişiklikleri (pitch timer, bigger bases, pickoff/disengagement limits).
- MLB Stats API: https://statsapi.mlb.com/
