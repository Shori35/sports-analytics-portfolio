# ⚽ EURO 2024 Chance Creation (xA)

Kim **decidedlik değil yaratım** ustası — xA (beklenen asist = yaratılan şansların xG toplamı)
ile finishing şansından arındırılmış chance-creation analizi (StatsBomb, 51 maç).

## 📌 Ana Bulgular
- **Turnuvanın en iyi yaratıcısı Lamine Yamal** (İspanya, xA **2.15**) — 17 yaşında şampiyon
  takımın motoru. Ardından Gakpo, Conceição, Ronaldo.
- **"Yarattı ama gol olmadı":** Conceição (1.37 xA, 0 asist), De Bruyne (1.0, 0) — iyi şans
  ürettiler ama takım bitiremedi (talihsiz/undervalued yaratıcılar).
- **Hacim:** kilit pas Eriksen 17, Kroos 15, Lamine Yamal 14.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe football\euro2024-chance-creation\01_fetch_data.py  # StatsBomb events (paylaşımlı; İspanya pas ağı verisini de üretir)
.venv\Scripts\python.exe football\euro2024-chance-creation\02_analyze.py     # → fig/fig1-3, results_xa.json
.venv\Scripts\python.exe football\euro2024-chance-creation\03_report.py      # → report/euro2024_chance_creation_report.pdf
```

## 🔬 Yöntem
xA = her kilit pasın yarattığı şutun StatsBomb xG'si toplamı (`shot_key_pass_id` → pas oyuncusu).
`01_fetch` EURO2024 event'lerini bir kez çekip hem xA hem `../euro2024-passing-network` için
İspanya paslarını üretir.

## ⚠️ Sınırlamalar
xA pas→şut zincirine dayalı; süre düzeltmesi yok (turnuva toplamı); tek turnuva, PK serisi hariç.

*Veri: StatsBomb Open Data (comp 55/season 282). Detay: SOURCES.md*
