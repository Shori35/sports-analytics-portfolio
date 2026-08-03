# 🏀 NBA 2025-26 Clutch — Reputation vs Reality

"Clutch" (son 5 dk, ±5 sayı) çok konuşulur ama genelde hisle değerlendirilir. Bu analiz
prime zamanı iki eksende çözüyor: **hacim** (top kime emanet) × **verim** (TS% = gerçek
skorlama verimi), ve her oyuncunun **normal TS%'ine göre artış/azalışı**.

## 📌 Ana Bulgular
- **Gerçek clutch skorcusu:** **Shai Gilgeous-Alexander** — 175 clutch sayı, TS **%67**
  (lig ort. %58); Edwards ile birlikte "hacim + verim" sağ-üst çeyreğinin lideri.
- **"Yükselenler":** Edgecombe (+18pt), Rollins/Bey (+11), Harden (+8) → normalinden **daha**
  verimli oynuyor prime zamanda.
- **"Küçülenler":** Banchero (−19pt), Porter Jr. (−16), Embiid (−14), Williamson (−13) → ismi
  büyük ama clutch'ta verim düşüyor (evap ↔ gerçek farkı).
- **Hacim ≠ kalite:** Çok şut atmak başlı başına değer değil; "atan ama atamayanlar" (kırmızı)
  takımın prime-zaman hücumunda tasarım açığına işaret.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-clutch\01_fetch.py     # nba_api clutch + overall totals
.venv\Scripts\python.exe nba-clutch\02_analyze.py   # → fig/fig1-3 + data/results_clutch.json
.venv\Scripts\python.exe nba-clutch\03_report.py    # → report/nba_clutch_report.pdf
```

## 📊 Grafikler
1. **fig1_clutch_map** — clutch hacim × clutch TS% (balon=toplam clutch sayı), 4 çeyrek.
2. **fig2_elevate_shrink** — clutch TS% − normal TS% (yükselenler yeşil / küçülenler kırmızı).
3. **fig3_clutch_scorers** — clutch toplam sayı ilk 15, verim bucket'ına göre renkli.

## ⚠️ Sınırlamalar
Clutch örneklemi küçük (maç başı birkaç dakika) → tek sezonluk clutch TS% "yetenek"ten çok
"varyans" içerir. Clutch tanımı stats.nba.com standardı (son 5 dk, ±5). ≥40 clutch şut olan
45 oyuncu. Betimleyici. *Detay: SOURCES.md*
