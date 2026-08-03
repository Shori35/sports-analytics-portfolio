# 🏀🇹🇷 Alperen Şengün 2025-26 Derinlemesine

Houston'un Türk pivotu — "pas dağıtan büyük adam" profili, lig içindeki yeri, on/off etkisi
ve playmaking-pivot kıyası (Jokić/Sabonis).

## 📌 Ana Bulgular
- **Elit çok-yönlü pivot:** 20.4 sayı / 6.2 asist / 8.9 rib. Percentil (主力内): sayı 80,
  asist 87, rib 92, blok 90, AST% 84 — **pivot için olağanüstü playmaking**.
- **Kıyas:** AST% %28 (Jokić 46 / Sabonis 21 arasında); nadir "yüksek kullanım × yüksek asist" pivot.
- **Gelişim = verimlilik:** TS% %57 (30. percentil) — hacim/çok-yönlülük bir numara, bitiricilik değil.
- **On/off (nüanslı):** hücum onunla daha iyi (117.1 vs 113.4) ama takım Net'i onsuz daha yüksek
  (+8.2 vs +3.4) — savunma açığı. Hücum motoru; savunma gelişime açık.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe sengun-deep-dive\01_fetch_data.py   # nba_api base/adv + Rockets on/off
.venv\Scripts\python.exe sengun-deep-dive\02_analyze.py      # → fig/fig1-4, results_sengun.json
.venv\Scripts\python.exe sengun-deep-dive\03_report.py       # → report/sengun_deep_dive_report.pdf
```

## ⚠️ Sınırlamalar
On/off betimleyici (birlikte oynayan oyuncular/rakip/örnekleme bağımlı, nedensel değil);
percentil 主力 (GP≥40, 24+ dk) içinde; tek sezon. *Veri: stats.nba.com. Detay: SOURCES.md*
