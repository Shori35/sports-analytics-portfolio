# ⚾⏱️ MLB Pitch-Clock Effect (2023 Rule Change)

2023'te MLB **pitch clock** (atışlar arası süre limiti) + **büyük kaideler** + **pickoff limiti**
getirdi. Amaç: maçları hızlandırmak ve çalmayı (steal) canlandırmak. Bu analiz **öncesi (2021-22)**
vs **sonrası (2023-25)** doğal deney olarak kural amacının gerçekleşip gerçekleşmediğini ölçer.

## 📌 Ana Bulgular
- **Maç süresi çok kısaldı:** ~190 dk → ~161 dk (**−28 dk, −%15**). En görünür etki.
- **Çalma patladı:** maç başına çalma **+%50**; başarı oranı %75.5 → %79. "Koşan beyzbol" geri döndü.
- **Vuruş neredeyse değişmedi:** sayı/maç +%2, ortalama +.003, strikeout −%1 → **"hızlandı ama
  fakirleşmedi"**; tempo iyileşmesi oyunun kalitesini bozmadı.
- **Çıkarım:** etki hedeflenen metriklerde (süre, çalma) yoğunlaştı, yan etki (vuruş) küçük —
  müdahale tasarımı olarak başarılı.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-pitch-clock\01_fetch.py     # MLB Stats API lig totalleri + maç süresi örneği
.venv\Scripts\python.exe mlb-pitch-clock\02_analyze.py   # önce/sonra → fig/fig1-4 + results
.venv\Scripts\python.exe mlb-pitch-clock\03_report.py    # → report/mlb_pitch_clock_report.pdf
```

## 📊 Grafikler
1. **fig1_headline** — maç süresi (bar) + çalma/maç (çizgi), 2023 işaretli.
2. **fig2_steals** — çalma girişimi/başarı + başarı oranı.
3. **fig3_offense** — sayı/maç + ortalama (neredeyse sabit).
4. **fig4_summary** — öncesi→sonrası % değişim özeti.

## ⚠️ Sınırlamalar
Önce/sonra kıyası **kontrol grubu içermez** (saf nedensellik değil); eşzamanlı diğer değişiklikler
(2023 shift yasağı, top/hava yıl-varyansı) karışabilir. Maç süresi her yıl ~50 maçlık örneklem
ortalamasıdır (hata payı). *Detay: SOURCES.md*
