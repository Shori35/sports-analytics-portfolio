# Kaynaklar — MLB 2026 Atış Cephanesi / Stuff

## Veri Kaynağı
- **Baseball Savant** — `pitch-arsenal-stats` leaderboard (type=pitcher, 2026), CSV
  (requests + tarayıcı User-Agent). Atıcı × atış-tipi bazında: `whiff_percent`,
  `pitch_usage`, `run_value_per_100`, `woba` (被), `pitches`.

## Metrikler
- **whiff%:** salınan atışlara karşı boş geçme oranı.
- **Lig atış-tipi değeri:** atış sayısı-ağırlıklı whiff%/被wOBA; kullanım payı = tip atış / toplam.
- **Bireysel:** ≥250 atış, whiff% ile sıralama.

## Ana Sayılar
Whiff% (yüksek→düşük): splitter 34.7, slider 34.4, curve 33.7, sweeper 32.5, changeup 32.4,
cutter 22.8, 4-seam 21.7, sinker 13.5. Kullanım: 4-seam %37, sinker %18, slider %12.

## Üretilen Dosyalar
`data/pitch_arsenal_2026.csv`, `results_arsenal.json`; `fig/fig1-4_*.png`;
`report/mlb_pitch_arsenal_report.pdf`.

## Sınırlamalar
whiff% sonuç-tabanlı (hız/hareket/spin dahil değil); 2026 sezon ortası; kullanım-ağırlıklı lig ort.

> Erişim 2026-08. Atıf: **Baseball Savant / MLB Statcast**.
