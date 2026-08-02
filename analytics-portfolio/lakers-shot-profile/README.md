# 🏀💜💛 LA Lakers 2025-26 — Şut Profili & Savunma

Portfolyonun basketbol modülüne yeni bir açı: Lakers'ın **nereden şut attığı, nerede
skor yaptığı ve nerede savunduğu** — bölge bazlı (rim / paint / mid / köşe-3 / above-break 3),
tüm 30 takıma göre karşılaştırmalı.

> **Konu:** Lakers hem hücumda (attığı şutlar) hem savunmada (rakibe verdiği şutlar)
> hangi bölgeleri tercih ediyor/veriyor ve o bölgelerde ne kadar verimli?

---

## 📌 Ana Bulgular (2025-26)

- **Hücum — "modern" değil:** Rim oranı %26.8 (lig %28.4, 22.) ve 3P oranı %39.4 (lig %41.5, 22.)
  **ikisi de lig-altı**. "Rim + 3'ü maksimize et" tarzı değil; paint/mid'e yaslanıyor.
- **Ama içeride elit:** Rim FG% **%74.4** (lig %67.1!) — az şutla yüksek isabet. Paint ve mid'de
  de lig-üstü. **Hacimle değil, kaliteyle** skor yapıyorlar. Zayıf: köşe-3 (%34.6 vs lig %38.6).
- **Savunma açığı = rim:** Rakibe rim'de **%72.0** isabet veriyorlar (lig %67.0) → **rim koruması zayıf**.
  Dış çizgi (above-break 3 %34.3 vs %35.0) idare eder.
- **Özet:** İki yönde de **iç-saha ağırlıklı** — içeride kendileri decide ediyor, ama rakibe de
  içeriyi veriyor. Sonraki adım: 3'ün hacmi/isabeti (hücum) + rim savunması.

---

## 📂 Klasör & Çalıştırma

```
lakers-shot-profile/
├── 01_fetch_data.py   # nba_api'den bölge bazlı şut verisi (ofans+savunma, 30 takım) → data/
├── 02_analyze.py      # pay/FG% hesap + lig kıyası + sıralama → fig/fig1-5, results_shots.json
├── 03_report.py       # → report/lakers_shot_profile_report.pdf (4 sayfa Japonca)
├── data/ · fig/ · report/ · README.md · SOURCES.md
```

```bash
.venv\Scripts\python.exe lakers-shot-profile\01_fetch_data.py
.venv\Scripts\python.exe lakers-shot-profile\02_analyze.py
.venv\Scripts\python.exe lakers-shot-profile\03_report.py
```

## 🔬 Metodoloji
- **Veri:** stats.nba.com (nba_api, `leaguedashteamshotlocations`, By Zone, PerGame).
  Base = ofans (atılan şut), Opponent = savunma (verilen şut). 30 takım.
- **Diyet (pay):** 5 bölgenin (rim/paint/mid/köşe-3/above-break-3) FGA'ya oranı.
- **Verim:** bölge FG% (ofans) ve rakip FG% (savunma), lig ortalamasıyla kıyas + sıralama.

## ⚠️ Sınırlamalar
- Bölge FG% betimleyici — şut zorluğu / savunucu mesafesi / shot-clock dikkate alınmaz.
- Serbest atış hariç. Takım toplamı (lineup düzeltmesi yok). Tek sezon.

---
*Spor Analitiği Portfolyosu · Basketbol · Lakers şut profili & savunma · Veri: stats.nba.com*
