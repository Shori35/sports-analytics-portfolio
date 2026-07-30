# ⚾ Baseball Analizi — MLB xwOBA Sapma Analizi (2025)

Spor analitiği portfolyosunun **baseball modülü**. Gerçek MLB Statcast verisiyle,
tamamen tekrar üretilebilir bir sabermetrik analiz + otomatik üretilen **5 sayfalık
Japonca PDF rapor**.

> **Konu:** Beklenen performans (xwOBA) ile gerçek performans (wOBA) arasındaki
> sapmadan, "şanslı" (üstün performans, düşüşe aday) ve "şanssız" (düşük performans,
> yükselişe aday) vurucuları tespit etmek. Bu, sabermetrikte **ortalamaya geri dönüş
> (regression to the mean)** için klasik ve güçlü bir yöntemdir.

---

## 📌 Ana Bulgular (2025 sezonu, 251 nitelikli vurucu)

- **wOBA ↔ xwOBA korelasyonu çok güçlü:** r = **0.83**, R² = **0.70**
  → Uzun vadede sonuçların temeli "kontak kalitesi". Ama tek sezonda sapma oluşuyor.
- **En "şanssız" (buy-low):** **Salvador Perez** — sapma **+.046** (xwOBA .357 vs wOBA .311),
  Barrel% 14.8 → kontak kalitesi yüksek, 2026'da yükseliş beklenir.
- **En "şanslı" (sell-high):** **Miguel Andújar** — sapma **−.056** (wOBA .354 vs xwOBA .298),
  Barrel% yalnızca 4.7 → düşüş riski yüksek.
- Sapma, tek başına Barrel% ile açıklanamıyor → sapmanın büyük kısmı **şans / savunma
  dizilimi / saha faktörü** kaynaklı → ortalamaya dönüş olasılığı yüksek.

### ✅ 2026 Out-of-Sample Doğrulama (iki sezonda da nitelikli 180 oyuncu)
- 2025 "şanssız üçte biri" 2026'da wOBA'da **+.004 yükseldi**, "şanslı üçte biri" **−.015 düştü**
  (monotonik) → **ortalamaya dönüş hipotezi doğrulandı**.
- 2025 sapması ↔ 2026 wOBA değişimi: **r = 0.29** (pozitif).
- Öngörü gücü: 2025 **xwOBA** → 2026 wOBA (r = 0.42) ≥ 2025 wOBA → 2026 wOBA (r = 0.42).
- Bireysel: şanssız üst seçimlerin **5/6'sı** yükseldi, şanslıların **4/6'sı** düştü.

> Not: Rakamlar koddan otomatik gelir; farklı sezonla çalıştırılırsa güncellenir.
> 2026 sezonu devam ettiği için doğrulama sayıları sezon ilerledikçe değişebilir.

---

## 📂 Klasör Yapısı

```
baseball/
├── src/
│   └── baseball_xwoba_analysis.py   # Tüm pipeline (veri→analiz→grafik→PDF)
├── data/                            # Çekilen HAM veri (CSV, tekrar üretilebilir)
│   ├── expected_stats_2025.csv      #   wOBA / xwOBA / sapma (2025)
│   ├── exitvelo_barrels_2025.csv    #   Barrel% / çıkış hızı / hard-hit%
│   ├── expected_stats_2026.csv      #   2026 (doğrulama)
│   ├── analysis_table_2025.csv      #   Birleştirilmiş analiz tablosu
│   └── validation_2025_vs_2026.csv  #   2025→2026 eşleşmiş doğrulama tablosu
├── figures/                         # Üretilen grafikler (PNG)
│   ├── fig1_scatter.png             #   wOBA vs xwOBA
│   ├── fig2_hist.png                #   Sapma dağılımı
│   ├── fig3_bars.png                #   Şanslı/şanssız TOP10
│   ├── fig4_quality.png             #   Barrel% vs sapma
│   └── fig5_validation.png          #   2026 out-of-sample doğrulama
├── report/
│   └── baseball_xwoba_report.pdf    # ✅ NİHAİ TESLİMAT — 7 sayfa Japonca PDF
├── requirements.txt
├── README.md
└── SOURCES.md                       # Veri kaynakları ve referanslar
```

---

## ▶️ Nasıl Çalıştırılır

Sanal ortam portfolyo kök klasöründe (`analytics-portfolio/.venv`) zaten kurulu.

```bash
# Portfolyo kökünden:
.venv\Scripts\python.exe baseball\src\baseball_xwoba_analysis.py
```

Sıfırdan kurmak için:

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r baseball\requirements.txt
.venv\Scripts\python.exe baseball\src\baseball_xwoba_analysis.py
```

Çalıştırınca `data/`, `figures/` ve `report/` klasörleri yeniden üretilir.
Farklı sezon için `src/baseball_xwoba_analysis.py` içindeki `SEASON = 2025` değiştirilir.
(pybaseball önbelleği açık — ilk çekim sonrası tekrar çalıştırma anında biter.)

---

## 🔬 Metodoloji (özet)

1. **Veri:** Baseball Savant (MLB Statcast), `pybaseball` ile çekiliyor.
   - `statcast_batter_expected_stats` → wOBA, xwOBA
   - `statcast_batter_exitvelo_barrels` → Barrel%, çıkış hızı, hard-hit%
2. **Metrik:** `sapma = xwOBA − wOBA`
   - Pozitif → düşük performans (şanssız) → **yükseliş adayı (buy-low)**
   - Negatif → üstün performans (şanslı) → **düşüş adayı (sell-high)**
3. Oyuncu ID'siyle iki veri seti birleştiriliyor, sapmaya göre sıralanıyor.
4. Barrel% / çıkış hızı ile çapraz kontrol → sapmanın "şans" mı "yetenek" mi olduğu.
5. reportlab + matplotlib ile Japonca PDF otomatik üretiliyor.

## ⚠️ Sınırlamalar

- Doğrulama sezonu (2026) **devam ediyor** — nihai sonuçla sayılar değişebilir.
- xwOBA, vuruş yönünü ve koşu hızını tam olarak modellemiyor.
- Saha faktörü (Park Factor) ve karşılaşılan atıcı kalitesi düzeltilmedi.

## 🚀 Olası Geliştirmeler

- Çok yıllı veriyle "sapma → sonraki sezon wOBA değişimi" regresyon modeli kurup
  tahmini nicelleştirmek.
- NPB verisine uyarlama (spray angle / savunma pozisyonu ile).
- Sezon sonunda (2026 tamamlanınca) doğrulamayı yeniden çalıştırmak.

---
*Spor Analitiği Portfolyosu · Baseball modülü · Veri: MLB Statcast*
