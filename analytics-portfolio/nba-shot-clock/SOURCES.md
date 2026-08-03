# Veri Kaynakları ve Referanslar — NBA Shot-Clock Usage

## Birincil Veri Kaynağı
- **stats.nba.com** (tracking), `nba_api`:
  - `leaguedashteamptshot` ve `leaguedashplayerptshot`, `shot_clock_range_nullable` parametresiyle
    her band için ayrı çekildi (2024-25 Regular Season).
  - 6 band: `24-22`, `22-18 Very Early`, `18-15 Early`, `15-7 Average`, `7-4 Late`, `4-0 Very Late`.
  - `data/team_shotclock.csv` (30×6), `data/player_shotclock.csv`.

## Metrik Tanımları
- **Şut-saati index'i:** her bandın orta saniyesiyle (23 / 20 / 16.5 / 11 / 5.5 / 2) ağırlıklı
  ortalama = şut anında ortalama **kalan saniye**. Yüksek = erken, düşük = geç.
- **Geç-atış payı:** 7-4 + 4-0 bantlarındaki FGA oranı. **Erken pay:** 24-22 + 22-18.
- **Yıldız eşiği:** toplam FGA ≥ 700 (yüksek hacimli şutörler).
- FG% band bazında (takım FGM/FGA toplamı).

## Önemli Sınırlar
- Index bir **yaklaşımdır**: band orta noktası kullanılır, band-içi dağılım göz ardı edilir.
- Yalnız **FGA**; faul çektiren driscler (and-1), toplar ve pas dağıtımı dahil değil → topa hâkim
  bir yaratıcının etkisini tam yansıtmaz.
- Transition'ın kolay sayıları erken bandın FG%'sini yukarı çeker → "erken her zaman daha iyi" değil.
- Tek sezon, betimleyici.

## Referanslar
- nba_api: https://github.com/swar/nba_api ; NBA Stats tracking (Second Spectrum) shot-clock splits.
