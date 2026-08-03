# ⚾ MLB 2026 Atış Cephanesi / "Stuff"

Hangi atış tipleri bat kaçırıyor (whiff), ne kadar kullanılıyor, ve en ölümcül bireysel
atışlar hangileri — Statcast pitch-arsenal verisiyle.

## 📌 Ana Bulgular
- **Bat kaçırmak = breaking/offspeed işi:** splitter %35, slider %34, sweeper %33, changeup %32
  whiff; fastball'lar temas topu (4-seam %22 ama kullanımın %37'si, sinker %13.5).
- **Sweeper'ın yükselişi:** yeni球種, %7 kullanım / %33 whiff ile yerleşti.
- **En ölümcül tekil atış:** Miller slider (~%56 whiff), ardından elit slider/splitter/changeup.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-pitch-arsenal\01_fetch_data.py   # Savant pitch-arsenal-stats
.venv\Scripts\python.exe mlb-pitch-arsenal\02_analyze.py      # → fig/fig1-4, results_arsenal.json
.venv\Scripts\python.exe mlb-pitch-arsenal\03_report.py       # → report/mlb_pitch_arsenal_report.pdf
```

## ⚠️ Sınırlamalar
whiff% sonuç-tabanlı (hız/hareket dahil değil); lig ort. kullanım-ağırlıklı; 2026 sezon ortası;
bireysel atışlar ≥250 atış. *Veri: Baseball Savant. Detay: SOURCES.md*
