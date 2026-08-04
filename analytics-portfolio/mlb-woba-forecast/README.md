# ⭐⚾ SIGNATURE (v2) — MLB wOBA Tahmin Modeli (Regression to the Mean)

**İmza proje.** Bir veri analistinin **tahmin modelleme + doğrulama** becerisini gösterir
(Osimhen projesi ise **nedensel çıkarım** direğini). Soru:

> "Hangi vurucu gelecek sezon **yükselecek/düşecek**, ve 'bu sezonu aynen tekrarlar' naif
> tahminini yenebilir miyiz?"

### 🆕 v2 güçlendirmeleri (profesyonel review sonrası)
1. **Walk-forward CV (asıl yükseltme):** tek 2024→2025 holdout yerine, art arda 3 hedef yıl
   (2023, 2024, 2025) her biri yalnız kendinden önceki veriyle test edilir → tek yılın şansı elenir.
2. **Yaş + aging curve:** yaş (MLB Stats API doğum tarihinden) eklendi. **Dürüst bulgu:** aging curve
   popülasyonda net (genç↑, veteran↓) ama modele katkısı ~0 (−%0.1) — çünkü xwOBA/top-kalitesi yaşı
   zaten içeriyor. "Ekle-den-önce mevcut sinyalle örtüşmeyi kontrol et" dersi.
3. **PA-ağırlıklı eğitim + survivorship (nicelleştirildi):** hedef sezon PA'sı ağırlık. Ayrıca
   ≥250 PA çift şartının yanlılığı ölçüldü: 2024'ün %31'i düşüyor, düşenler daha düşük wOBA'lı.
4. **Tahmin aralığı filtresi:** buy/sell'de her tahmin %80 PI'yi (±38pt) aşıyor mu diye işaretlenir
   (gürültü seviyesindeki tahminlere güvenilmez).

## 🔬 Yöntem
- 2021-2026 Statcast'ten oyuncu-sezon çiftleri (N → N+1), her iki sezon ≥250 PA, **yaş** ile.
- **Walk-forward CV:** hedef yıl T için train = year≤T-2, test = year==T-1 (sızıntı yok), T∈{2023,24,25}.
- **4 model:** Naif (bu sezon wOBA), xwOBA baz, **Ridge (PA-ağırlıklı)**, Gradient Boosting.
- **Değerlendirme:** RMSE/MAE/R² (3-yıl ortalaması + yıl-yıl yayılım) + katlar arası residüalden %80 PI.
- **Uygulama:** 2025'ten 2026 tahmini → PI-filtreli buy-low / sell-high adayları.

## 📌 Ana Bulgular
- **Model naif tahmini yeniyor (3-yıl önforward):** en iyi model (Ridge) RMSE'yi naife göre
  **~%14 düşürüyor** (walk-forward ort.; tek-holdout %16'dan daha dürüst bir rakam). R²≈0.26.
- **Neden işe yarıyor = yapışkanlık:** yıl-yıl korelasyon top kalitesinde yüksek (barrel %0.78,
  hard-hit %0.79), xwOBA'da 0.65, **wOBA'da (sonuç) sadece 0.45** → şans içeren wOBA yerine
  skill sinyalleri geleceği daha iyi öngörüyor.
- **Yaş: test edildi, redundant çıktı.** Aging curve gerçek (30'larda ~yılda −10pt) ama model
  katkısı ~0 → mevcut sinyallerle örtüşüyor. Özellik-tasarımı disiplini örneği.
- **Buy/sell (PI-filtreli):** Judge/Kurtz/Springer "şanslı yüksek wOBA" → düşüş; Peraza/Pederson
  "şanssız düşük wOBA" → toparlanma. Üst adayların hepsi %80 PI'yi aşıyor (gürültü üstü).

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-woba-forecast\01_fetch.py     # 2021-2026 Statcast (pybaseball) + yaş (MLB API)
.venv\Scripts\python.exe mlb-woba-forecast\02_analyze.py   # walk-forward CV + modeller → fig/fig1-5 + results
.venv\Scripts\python.exe mlb-woba-forecast\03_report.py    # → report/mlb_woba_forecast_report.pdf
```

## 📊 Grafikler
1. **fig1_model_compare** — walk-forward RMSE (yıl-yıl hata çubuklu) & R² (naif vs xwOBA vs Ridge vs GBM).
2. **fig2_pred_vs_actual** — 2024→2025 holdout: tahmin vs gerçek + %80 tahmin aralığı.
3. **fig3_stickiness** — sinyallerin yıl-yıl korelasyonu (neden xwOBA?).
4. **fig4_buy_sell** — 2026 buy-low / sell-high, PI-filtreli (dolu=gürültü üstü, taralı=içi).
5. **fig5_aging** 🆕 — yaş bazında ortalama sonraki-yıl wOBA değişimi (aging curve).

## ⚠️ Sınırlamalar
Her iki sezon ≥250 PA → **survivorship** (v2'de nicelleştirildi: 2024'ün %31'i düşüyor, düşenler
daha zayıf). Pozisyon/park/sakatlık kullanılmadı (genişletme alanı). Yaş redundant çıktı ama
yorumlanabilirlik için tutuldu. Birey-tek-yıl tahmini doğası gereği gürültülü (R² ılımlı); değer
sistematik edge + göreli sıralamada. *Detay: SOURCES.md*
