# ⚾🇯🇵 NPB 2024 Style — Small-ball (Central vs Pacific, NPB vs MLB)

Japon beyzbolu "small-ball" (bant, ilerletme, temas) ile bilinir. Bu analiz NPB'nin iki ligini
(Central/Pacific) kıyaslar ve NPB'yi MLB ile karşılaştırıp bu farkı **sayıyla** gösterir.

## 📌 Ana Bulgular
- **Bant MLB'nin ~8 katı:** feda buntı/maç NPB 0.77 vs MLB 0.09 — send bunt NPB'nin simgesi, MLB'de
  neredeyse yok.
- **Güç düşük:** HR/maç NPB ~0.57 vs MLB 1.12 (yaklaşık yarısı).
- **Temas yüksek:** strikeout oranı NPB ~%19 vs MLB %23 — daha az üçe bir.
- **Sürpriz — çalma MLB'de daha çok:** SB/maç MLB 0.74 > NPB (2023 MLB kural değişimi çalmayı
  artırdı) → NPB'nin "small-ball"ı artık esasen **bunt** demek.
- **Seri vs Pasifik:** Pasifik (DH) biraz daha çok sayı/çalma; Seri biraz daha çok bant.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe npb-league-style\01_fetch.py     # MLB 2024 referans (MLB Stats API)
.venv\Scripts\python.exe npb-league-style\02_analyze.py   # → fig/fig1-3 + results_style.json
.venv\Scripts\python.exe npb-league-style\03_report.py    # → report/npb_league_style_report.pdf
```
> NPB verisi paylaşımlı: `../npb-team-efficiency/data/npb_teams_2024.csv`.

## 📊 Grafikler
1. **fig1_cen_pac** — Seri vs Pasifik stil metrikleri (log eksen).
2. **fig2_npb_vs_mlb** — feda bunt/maç + çalma/maç (NPB vs MLB).
3. **fig3_power_speed** — HR/maç × SB/maç (takım; ★=MLB ort.).

## ⚠️ Sınırlamalar
Lig-toplamı kıyası (saha/top/DH/143-162 maç farkı tam normalize edilemez; per-game yardımcı olur).
Tek sezon (2024). *Detay: SOURCES.md*
