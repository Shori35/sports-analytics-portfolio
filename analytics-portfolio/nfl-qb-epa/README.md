# 🏈 NFL 2025 QB Efficiency — EPA/Dropback × CPOE

Portföyün **4. branşı: Amerikan futbolu (NFL)**. Quarterback'leri iki modern metrikle
ölçüyoruz: **EPA/dropback** (bir oyunun beklenen puan katkısı = değer) ve **CPOE**
(completion % over expected = beklenen üstü isabet = doğruluk).

## 📌 Ana Bulgular
- **Doğruluk, değerin temeli:** CPOE ↔ EPA/dropback korelasyonu **r=0.68 (R²=0.46)** →
  QB değerinin ~%46'sı "beklenen üstü isabet" ile açıklanıyor.
- **2025'in elifi:** **Drake Maye (NE)** — EPA/DB **0.296**, CPOE **+10.8**; "doğru × yüksek
  değer" sağ-üst çeyreğinde açık ara lider.
- **Doğruluğu aşan değer:** Mahomes, C. Williams gibi QB'ler CPOE'da ortalama altı olsa da
  EPA yüksek → derin pas, şema, YAC, mobilite ile "isabetin ötesinde" değer üretiyor.
- **Tehlike sinyali:** İsabetine göre değer üretemeyen QB'ler (negatif rezidü) sack/INT/kötü
  durumla verim kaybediyor.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nfl-qb-epa\01_fetch.py     # nflverse pbp → data/nfl_2025_dropbacks.csv
.venv\Scripts\python.exe nfl-qb-epa\02_analyze.py   # → fig/fig1-3 + data/results_nfl.json
.venv\Scripts\python.exe nfl-qb-epa\03_report.py    # → report/nfl_qb_epa_report.pdf
```

## 📊 Grafikler
1. **fig1_quadrant** — QB değer haritası: EPA/DB × CPOE, 4 çeyrek (elit / doğruluğu aşan / doğru-ama-sınırlı / kötü).
2. **fig2_epa_rank** — EPA/dropback ilk 15.
3. **fig3_regression** — CPOE→EPA regresyonu + rezidü (isabetin ötesinde kazanan/kaybeden QB'ler).

## ⚠️ Sınırlamalar
Dropback = pas girişimi + sack (scramble'lar passer boş olduğundan hariç). ≥250 DB olan 33 QB,
regular season. EPA/CPOE nflfastR model tahminleridir; OL/alıcı/rakip/şema etkisini tam ayırmaz
(saf bireysel yetenek değil). Tek sezon. *Detay: SOURCES.md*
