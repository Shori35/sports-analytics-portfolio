# ⚾ Baseball Analizi (v2) — MLB xwOBA Sapma Analizi (2025) + Çok-Sezon Regresyon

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
- 2025 sapması ↔ 2026 wOBA değişimi: **r = 0.29** (95%CI [0.14, 0.41], bootstrap → **anlamlı**).
- Bireysel: şanssız üst seçimlerin **5/6'sı** yükseldi, şanslıların **4/6'sı** düştü.

### 🆕 v2: Çok-Sezonlu Regresyon-to-Mean Titizliği (2021-2026, 1106 sezon-çifti)
Tek yıllık (üstelik yarım 2026) doğrulama şansa açık. Bu yüzden **2021-2026'nın tüm ardışık
sezon-çiftlerini havuzladım** (imza wOBA projesinin verisini yeniden kullanarak):
- **Sapmanın ~%78'i ertesi yıl geri dönüyor** (regresyon eğimi **0.779**, 95%CI [0.67, 0.89]).
- Havuzlanmış korelasyon **r = 0.39** [0.34, 0.44] — güven aralığı 0'ı içermiyor, **anlamlı**.
- **5 sezon-çiftinin hepsinde aynı yönde** (eğim 0.62–0.91) → tek yılın tesadüfü değil, her yıl
  tekrarlanan yapısal bir regresyon. Bu, "şanssız oyuncu ucuzken al" kararına **nicel** temel verir.

> Not: Rakamlar koddan otomatik gelir. 2025→2026 çifti 2026 devam ettiği için kısmidir; asıl
> sağlamlık tamamlanmış 4 çiftten (2021→22 … 2024→25) gelir.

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
│   ├── fig5_validation.png          #   2026 out-of-sample doğrulama
│   └── fig6_multiseason.png         #   🆕 2021-2026 çok-sezon regresyon-to-mean (eğim+CI)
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

- ✅ **(v2'de yapıldı)** Çok yıllı veriyle "sapma → sonraki sezon wOBA değişimi" regresyonu +
  bootstrap CI ile nicelleştirme (%78 geri dönüş).
- NPB verisine uyarlama (spray angle / savunma pozisyonu ile).
- PA-güvenilirliği ile ağırlıklandırma (düşük-PA sapmaları gürültülü).

---
*Spor Analitiği Portfolyosu · Baseball modülü · Veri: MLB Statcast*
