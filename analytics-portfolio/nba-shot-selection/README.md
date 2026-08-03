# 🏀 NBA Şut Seçimi & 3-Sayı Devrimi

Lig genelinde şut konumu dağılımının 2013-14 → 2025-26 değişimi ve *"şut seçimi hâlâ
verimliliği ayırıyor mu?"* sorusu.

## 📌 Ana Bulgular
- **Devrim tamamlandı:** mid-range **%27 → %10** (çöküş), 3P **%26 → %42** (patlama).
- **Ama seçim artık ayırt etmiyor:** 2025-26'da rim+3 oranı ↔ ORtg **r=0.01** (~sıfır) —
  herkes moreyball oynadığı için fark artık **uygulamadan** (şut yapma/talent) geliyor.
- Paradoks: Denver & Houston düşük rim+3 ama yüksek ORtg (elit şut-yapıcılar).

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-shot-selection\01_fetch_data.py   # nba_api (30 takım, 2 sezon)
.venv\Scripts\python.exe nba-shot-selection\02_analyze.py      # → fig/fig1-4, results_shotsel.json
.venv\Scripts\python.exe nba-shot-selection\03_report.py       # → report/nba_shot_selection_report.pdf
```

## ⚠️ Sınırlamalar
2013-14 vs 2025-26 iki-kesit (sürekli trend değil); ORtg çok-faktörlü, korelasyon betimleyici;
bölge oranı FGA-tabanlı (FT hariç). Tek sezon kesiti (2025-26 kıyası).

*Veri: stats.nba.com (nba_api). Detaylı kaynak: SOURCES.md*
