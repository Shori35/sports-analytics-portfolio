# 🏈 NFL 2025 QB Efficiency (v2) — EPA/Dropback × CPOE + Güvenilirlik

Portföyün **4. branşı: Amerikan futbolu (NFL)**. Quarterback'leri iki modern metrikle
ölçüyoruz: **EPA/dropback** (değer) ve **CPOE** (beklenen üstü isabet = doğruluk).

### 🆕 v2 güçlendirmesi — sıralamalar ne kadar güvenilir?
Tek sayı sıralamalar yanıltıcı olabilir. İki testle "ne kadar gerçek?" sorusunu ölçtüm:
- **Bootstrap %95 CI** (her QB'nin oyunlarını yeniden örnekleyerek): EPA sıralamasının aralıkları
  **geniş ve büyük ölçüde örtüşüyor** → "1. vs 5." gibi farklar gürültü içinde, güvenle ayrılamıyor.
- **Split-half güvenilirlik** (çift/tek oyun bölünmesi, Spearman-Brown): **beklenmedik sonuç** —
  en tekrarlanabilir metrik **başarı oranı (0.77)**, EPA orta (0.52), ve **CPOE en az güvenilir (0.31)**.
  "Doğruluk (CPOE) stabil bir beceridir" tezinin aksine, tek sezonda CPOE çok gürültülü → sıralaması güvenilmez.

## 📌 Ana Bulgular
- **Doğruluk ↔ değer:** CPOE ↔ EPA/dropback **r=0.68 (R²=0.46)**.
- **2025'in elifi:** **Drake Maye (NE)** — EPA/DB **0.296**, CPOE **+10.8** (ama CI geniş; sıralama kesin değil).
- **Doğruluğu aşan değer:** Mahomes/C. Williams — CPOE ortalama-altı ama EPA yüksek (derin pas/şema/YAC/mobilite).
- **Titizlik:** metrik güvenilirliği farklı — başarı oranı > EPA > CPOE (v2, split-half).

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nfl-qb-epa\01_fetch.py     # nflverse pbp → data/nfl_2025_dropbacks.csv
.venv\Scripts\python.exe nfl-qb-epa\02_analyze.py   # → fig/fig1-3 + data/results_nfl.json
.venv\Scripts\python.exe nfl-qb-epa\03_report.py    # → report/nfl_qb_epa_report.pdf
```

## 📊 Grafikler
1. **fig1_quadrant** — QB değer haritası: EPA/DB × CPOE, 4 çeyrek.
2. **fig2_epa_rank** — EPA/dropback ilk 15 **+ bootstrap %95 CI**.
3. **fig3_regression** — CPOE→EPA regresyonu + rezidü.
4. **fig4_reliability** 🆕 — split-half güvenilirlik (başarı > EPA > CPOE).

## ⚠️ Sınırlamalar
Dropback = pas girişimi + sack (scramble'lar passer boş olduğundan hariç). ≥250 DB olan 33 QB,
regular season. EPA/CPOE nflfastR model tahminleridir; OL/alıcı/rakip/şema etkisini tam ayırmaz.
Sıralamaların CI'sı geniş; metrik güvenilirliği split-half ile ölçüldü. Tek sezon. *Detay: SOURCES.md*
