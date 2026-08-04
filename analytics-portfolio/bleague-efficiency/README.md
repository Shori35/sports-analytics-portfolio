# 🏀🇯🇵 B.League 2025-26 League-Wide Team Efficiency

Japon Bリーグ'nin **26 takımının tamamını** 100 possession başına verimle (ORtg/DRtg/eDiff)
değerlendirir; iyi hücumu neyin belirlediğini (şut verimi) çözer. Daha önce derinlemesine
incelediğim **Kyoto Hannaryz** lig içine yerleştirilir.

## 📌 Ana Bulgular
- **Lig lideri:** Nagasaki Velca (eDiff **+15.4**), Gunma (+13.9), Nagoya (+9.7) — attack+defense üstün.
- **Şut verimi hücumu belirler:** TS% ↔ ORtg korelasyonu **r=0.88**.
- **Kyoto:** ORtg 104.1 / DRtg 113.2 / eDiff **−9.1** (alt sıralar); TS% düşük, TOV% yüksek —
  deep-dive analiziyle bire bir tutarlı.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe bleague-efficiency\01_fetch.py     # RealGM tablolarını yükle (Kyoto capture'ından)
.venv\Scripts\python.exe bleague-efficiency\02_analyze.py   # → fig/fig1-3 + results_bl.json
.venv\Scripts\python.exe bleague-efficiency\03_report.py    # → report/bleague_efficiency_report.pdf
```

## 📊 Grafikler
1. **fig1_map** — ORtg vs DRtg verim haritası (Kyoto mor, yeşil=pozitif/kırmızı=negatif).
2. **fig2_ranking** — net verim (eDiff) sıralaması.
3. **fig3_ts_ortg** — TS% vs ORtg (şut verimi hücumu belirler).

## 🔧 Veri notu
RealGM (Japanese B.League, league 105) scriptli isteği **403** ile bloklar → veri, Kyoto modülü
için **in-app tarayıcı** ile alınmıştı; bu modül o lig-geneli tabloları yeniden kullanır.

## ⚠️ Sınırlamalar
RealGM türev verisi (ORtg/DRtg/Poss tahmini dahil); sezon içi olabilir, kesin değildir. Rakip
kalitesi/fikstür kontrol edilmedi. *Detay: SOURCES.md*
