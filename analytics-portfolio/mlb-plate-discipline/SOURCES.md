# Kaynaklar — MLB 2026 Plate Discipline

## Veri Kaynağı
- **Statcast pitch-level** (pybaseball `statcast`, 2026-03-26 → 2026-08-02, ~489k atış) →
  oyuncu bazında disiplin metrikleri hesaplandı (FanGraphs plate-discipline 403 verdiği için).
- **Baseball Savant** expected-stats (batter) → isim + xwOBA (est_woba), merge (player_id).

## Metrik Tanımları (Statcast'ten)
- **Zone:** 1-9 = strike bölgesi, 11-14 = ボール球. **Chase (O-Swing%):** zone-dışı atışlara
  salınım / zone-dışı atış. **Contact%:** (salınım − whiff) / salınım. Z-Contact%, SwStr% benzer.
- Korelasyon: Pearson r (chase/contact ↔ xwOBA).

## Ana Sayılar
Lig ort. chase %30.2, contact %75.7. chase↔xwOBA r=−0.28; contact↔xwOBA r=−0.11.
En seçici: Ward %14 chase. En çok temas: Arraez %92.

## Üretilen Dosyalar
`data/plate_discipline_2026.csv`, `results_disc.json`; `fig/fig1-4_*.png`;
`report/mlb_plate_discipline_report.pdf`.

## Sınırlamalar
Statcast pitch-level'dan; 2026 sezon ortası; disiplin üretimin bir bileşeni (korelasyon nedensel değil);
≥750 atış filtresi.

> Erişim 2026-08. Atıf: **Baseball Savant / MLB Statcast**.
