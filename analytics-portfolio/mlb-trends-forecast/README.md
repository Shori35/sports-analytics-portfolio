# ⚾📈 MLB League Trends Forecast — The Strikeout Era (Time Series)

Son çeyrek yüzyılda MLB'de **three true outcomes (TTO)** — strikeout, home run, walk — arttı,
ortalama düştü. Bu analiz bu **zaman serisini** görselleştirir ve strikeout oranına **ARIMA**
uydurup önümüzdeki 3 yılı **tahmin aralığıyla** öngörür. (Yeni teknik: time-series forecasting.)

## 📌 Ana Bulgular
- **Strikeout patlaması ve platosu:** %16.5 (2000) → %23.4 (2020 zirve) → %22.2 (2025). Artış dönemi
  bitti, **plato**ya girdi.
- **ARIMA tahmini:** yaklaşık yatay — 2026 ~%22.2 … 2028 ~%22.0 (95% aralık genişliyor).
- **HR arttı, ortalama düştü:** "isabet" beyzbolundan "savurma" beyzboluna geçiş.
- **TTO yükselişi:** savunmanın karışmadığı (K+BB+HR) vuruş oranı yapısal olarak arttı.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-trends-forecast\01_fetch.py     # MLB Stats API lig totalleri 2000-2025
.venv\Scripts\python.exe mlb-trends-forecast\02_analyze.py   # ARIMA → fig/fig1-3 + results
.venv\Scripts\python.exe mlb-trends-forecast\03_report.py    # → report/mlb_trends_forecast_report.pdf
```

## 📊 Grafikler
1. **fig1_k_forecast** — strikeout oranı + ARIMA tahmini + %95 aralık.
2. **fig2_multi_trend** — K/HR/BB/AVG (2000=100 indeks).
3. **fig3_tto** — (K+BB+HR)/PA = three-true-outcomes oranı.

## ⚠️ Sınırlamalar
26 noktalı kısa yıllık seri → düzen seçimi ve tahmin belirsizliği yüksek. Yapısal kırılmalar
(kural değişiklikleri) ekstrapolasyonla yakalanamaz; tahmin "mevcut eğilim sürer" varsayımına
dayanır. *Detay: SOURCES.md*
