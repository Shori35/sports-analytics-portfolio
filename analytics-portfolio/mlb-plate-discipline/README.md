# ⚾ MLB 2026 Plate Discipline (Chase & Contact)

Kim strike zone'u kontrol ediyor (chase/O-Swing + contact) ve *"sallamamak/temas etmek"*
üretime dönüşüyor mu — Statcast pitch-level'dan hesaplandı.

## 📌 Ana Bulgular
- **Chase ↔ xwOBA r=−0.28:** ボール球を振らない (az chase) üretime yardımcı.
- **Contact ↔ xwOBA r=−0.11 (zayıf negatif!):** saf temas değer değil — Arraez/Kwan gibi
  temas ustaları güçten feda ediyor. **Kontak ≠ üretim.**
- **Elit = ikisi + güç:** Alvarez, Soto, Trout, Freeman (düşük chase + iyi temas + xwOBA).
- En seçici Ward (%14 chase); en çok temas Arraez (%92).

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-plate-discipline\01_fetch_data.py  # statcast pitch-level → per-batter (yavaş)
.venv\Scripts\python.exe mlb-plate-discipline\02_analyze.py     # + Savant xwOBA → fig/, results_disc.json
.venv\Scripts\python.exe mlb-plate-discipline\03_report.py      # → report/mlb_plate_discipline_report.pdf
```

## ⚠️ Sınırlamalar
Statcast pitch-level'dan hesap (zone 1-9=strike); 2026 sezon ortası; disiplin üretimin bir bileşeni
(güç/hız da önemli); ≥750 atış. *Veri: Statcast + Savant. Detay: SOURCES.md*
