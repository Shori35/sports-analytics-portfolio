# Veri Kaynakları ve Referanslar — EuroLeague Player Value

## Birincil Veri Kaynağı
- **EuroLeague resmi API**, `euroleague_api.player_stats.PlayerStats` (season=2024 → 2024-25):
  - `traditional` PerGame → PIR, sayı, ribaund, asist, steal, turnover, dakika, oyuncu/takım adı.
  - `advanced` PerGame → trueShootingPercentage, possesions vb.
  - `player.code` ile birleştirildi. Filtre: ≥15 maç & ≥15 dk/maç → 146 oyuncu. → `data/*.csv`.

## Metrik Tanımları
- **PIR:** (sayı+ribaund+asist+steal+blok+alınan faul) − (kaçan şut+kaçan FT+top kaybı+yenen blok+
  yapılan faul) — EuroLeague resmi toplam katkı indeksi.
- **PIR/40:** `pir / dakika × 40` (zaman-başına verim).
- **points/40:** sayı/dakika×40. **TS%:** true shooting yüzdesi.
- Türk kulübü bayrağı: takım adında "Fenerbah" veya "Efes".

## Önemli Sınırlar
- PIR bir **çıktı toplamıdır**; savunma etkisi, topsuz hareket, screen/spacing gibi katkıları tam
  yansıtmaz. Dakikaya bağlıdır (bu yüzden PIR/40 eklendi).
- TS%/possesions per-game türevi. Regular season, tek sezon.

## Referanslar
- EuroLeague PIR tanımı (resmi). euroleague_api: https://github.com/giasemidis/euroleague_api
