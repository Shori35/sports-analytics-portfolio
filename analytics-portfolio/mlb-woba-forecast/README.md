# ⭐⚾ SIGNATURE — MLB wOBA Tahmin Modeli (Regression to the Mean)

**İmza proje.** Bir veri analistinin **tahmin modelleme + doğrulama** becerisini gösterir
(Osimhen projesi ise **nedensel çıkarım** direğini). Soru:

> "Hangi vurucu gelecek sezon **yükselecek/düşecek**, ve 'bu sezonu aynen tekrarlar' naif
> tahminini yenebilir miyiz?"

## 🔬 Yöntem
- 2021-2026 Statcast'ten oyuncu-sezon çiftleri (N → N+1), her iki sezon ≥250 PA.
- **Zaman-bazlı train/test:** eski sezonlarda eğit, tutulan bir sezon-çiftinde (2024→2025) test → sızıntı yok.
- **4 model:** Naif (bu sezon wOBA), xwOBA baz, **Ridge**, Gradient Boosting.
- **Değerlendirme:** RMSE / MAE / R² + %80 tahmin aralığı; özellik önemi; sinyal "yapışkanlığı".
- **Uygulama:** 2025'ten 2026 tahmini → buy-low (şanssız) / sell-high (şanslı) adayları.

## 📌 Ana Bulgular
- **Model naif tahmini yeniyor:** en iyi model (Ridge) tutulan sette RMSE'yi naife göre
  **~%16 düşürüyor** (R²≈0.27 — birey/tek-yıl için gerçekçi; asıl kazanç sistematik edge).
- **Neden işe yarıyor = yapışkanlık:** yıl-yıl korelasyon top kalitesinde yüksek (bar %0.78,
  hard-hit %0.79), xwOBA'da 0.65, **wOBA'da (sonuç) sadece 0.45** → şans içeren wOBA yerine
  implicit skill sinyalleri geleceği daha iyi öngörüyor.
- **Buy/sell:** model, Judge/Kurtz/Springer gibi "şanslı yüksek wOBA"ların gerilemesini;
  Peraza/Pederson gibi "şanssız düşük wOBA"ların toparlanmasını öngörüyor.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-woba-forecast\01_fetch.py     # 2021-2026 Statcast (pybaseball)
.venv\Scripts\python.exe mlb-woba-forecast\02_analyze.py   # train/test + modeller → fig/fig1-4 + results
.venv\Scripts\python.exe mlb-woba-forecast\03_report.py    # → report/mlb_woba_forecast_report.pdf
```

## 📊 Grafikler
1. **fig1_model_compare** — model RMSE & R² kıyası (naif vs xwOBA vs Ridge vs GBM).
2. **fig2_pred_vs_actual** — tutulan set: tahmin vs gerçek + %80 tahmin aralığı.
3. **fig3_stickiness** — sinyallerin yıl-yıl korelasyonu (neden xwOBA?).
4. **fig4_buy_sell** — 2026 buy-low / sell-high adayları.

## ⚠️ Sınırlamalar
Her iki sezon ≥250 PA (hayatta kalma yanlılığı). Yaş/pozisyon/park/sakatlık kullanılmadı
(genişletme alanı). Birey-tek-yıl tahmini doğası gereği gürültülü (R² ılımlı); değer sistematik
edge + göreli sıralamada. Tek zaman-bazlı holdout. *Detay: SOURCES.md*
