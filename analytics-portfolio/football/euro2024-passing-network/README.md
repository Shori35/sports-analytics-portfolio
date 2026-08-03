# ⚽🇪🇸 İspanya EURO 2024 Pas Ağı

Şampiyon İspanya'nın top circulation yapısı — oyuncular ortalama pas konumunda, düğüm=katılım,
kenar=pas bağı (StatsBomb, 7 maç, 3808 completed pas).

## 📌 Ana Bulgular
- **En çok pas: son savunma + pivot** — Laporte (456), Rodri (411), Fabián Ruiz (388),
  Le Normand (325). **Arkadan kurma** (build-from-back) tipik possession takımı.
- **En güçlü bağlar:** Cucurella↔Laporte (166, sol taraf), Fabián Ruiz↔Rodri (145, çift pivot),
  Carvajal↔Le Normand (sağ), Laporte↔Le Normand (stoper ikilisi).
- **Kanatlarda genişlik:** Lamine Yamal (sağ) & Nico Williams (sol) yüksekte, buildup çıkışı.
  → "arkada kur, kanatlarda bitir".

## 📂 Çalıştırma
```
.venv\Scripts\python.exe football\euro2024-passing-network\01_fetch_data.py  # StatsBomb İspanya pasları (yön-normalize)
.venv\Scripts\python.exe football\euro2024-passing-network\02_analyze.py     # → fig/net_fig1-3, results_network.json
.venv\Scripts\python.exe football\euro2024-passing-network\03_report.py      # → report/euro2024_passing_network_report.pdf
```

## 🔬 Yöntem
StatsBomb açık verisi yönü zaten normalize eder (her iki devre de sol→sağ), o yüzden ham konum
kullanılır. Düğüm = oyuncunun ortalama pas konumu, boyut = katılım; kenar = ikili pas sayısı.

## ⚠️ Sınırlamalar
Ortalama konum 7 maç geneli (rakip/kadro/dizi farkı ortalanır); sadece completed paslar;
ana 14 oyuncu. *Veri: StatsBomb Open Data. Detay: SOURCES.md*
