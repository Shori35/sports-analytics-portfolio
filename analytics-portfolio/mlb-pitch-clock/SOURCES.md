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

## 🆕 v2: Anlamlılık (daha ince birim + Welch t + bootstrap CI)
- **Sorun:** lig-yıl toplamı 5 nokta (2 önce + 3 sonra) → anlamlılık testi güçsüz.
- **Çözüm:** daha ince birimde veri çekildi (`01_fetch.py` genişletildi):
  - `game_times.csv` — maç-bazlı süre (~75 maç/yıl örnekleme, boxscore 'T'). n≈150 önce / 226 sonra.
  - `team_by_season.csv` — takım-sezon (30×5=150): çalma, sayı, oynanan maç.
- **Test:** öncesi(≤2022) vs sonrası(≥2023) için **Welch t-testi** + **bootstrap %95 CI** (10,000,
  fark = sonrası − öncesi). Sonuç: süre −28.8 dk [−34, −23] p<0.001; çalma/takım +0.24 [0.18, 0.30]
  p<0.001; sayı/takım +0.08 [−0.07, 0.23] p=0.31 (anlamlı değil).

## Önemli Sınırlar
- Eşzamanlı diğer kural değişiklikleri (2023 defensive shift yasağı) etkileri karışabilir
  (anlamlılık, değişimin gerçekliğini gösterir; tek-neden kanıtlamaz).
- Top canlılığı, hava, kadro gibi yıllık varyanslar da katkı yapabilir.
- Maç süresi örneklem-tabanlıdır (yıl başına ~75 maç).

## Referanslar
- MLB 2023 kural değişiklikleri (pitch timer, bigger bases, pickoff/disengagement limits).
- MLB Stats API: https://statsapi.mlb.com/
