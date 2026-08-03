# ⚾ MLB 2026 Fielding — Outs Above Average (OAA)

Portföyün eksik yönü: **SAVUNMA**. Şu ana kadar sadece vuruş/atış yaptık. Statcast'ın **OAA**
metriği, her top için (tracking'le tahmin edilen) yakalama zorluğunu dikkate alıp "ortalama bir
oyuncuya göre kaç ekstra out" ürettiğini ölçer. Hata sayısının göremediği **erişim menzili**
(range) değerini yakalar.

## 📌 Ana Bulgular
- **En iyi eldiven:** **Pete Crow-Armstrong (CF, +22 OAA / +19 koşu)** — tek başına savunmayla
  takımına birkaç koşu kazandırıyor. Ardından Wetherholt (2B +19), Witt Jr. (SS +18).
- **Savunma değeri pozisyona bağlı:** OAA yayılımı **SS'te en geniş (σ=7.4)**, **1B'de en dar
  (σ=4.4)**. "Merkez" pozisyonlarda (SS/CF/2B) savunma farkı en çok belirleyici.
- **OAA'nın mantığı:** Zor topu (düşük beklenen out oranı) ortalamanın üstünde out'a çeviren
  oyuncu artı OAA alır — hata oranının göremediği menzil değeri.
- **Uygulama:** OAA koşuya (runs prevented) çevrilebilir → vuruşun wRC+'ı ile aynı terazide
  toplam oyuncu değeri; kadro kurulumu ve savunma yerleşimi için kullanılır.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-fielding-oaa\01_fetch.py     # Savant OAA leaderboard CSV
.venv\Scripts\python.exe mlb-fielding-oaa\02_analyze.py   # → fig/fig1-3 + data/results_oaa.json
.venv\Scripts\python.exe mlb-fielding-oaa\03_report.py    # → report/mlb_fielding_oaa_report.pdf
```

## 📊 Grafikler
1. **fig1_best_worst** — OAA ilk 15 & son 8 (pozisyon renkli, koşu-önleme etiketli).
2. **fig2_by_position** — pozisyona göre OAA dağılımı (σ ile) — savunma nerede fark yaratıyor.
3. **fig3_expected_vs_actual** — beklenen vs gerçek out oranı (OAA modelinin mantığı).

## ⚠️ Sınırlamalar
Yakalayıcılar hariç (framing/blocking ayrı metrik). OAA tracking tahminine dayanır; savunma
fırsatı sayısı/top dağılımı/shift'ten etkilenir. Tek sezon (devam ediyor), sadece regülasyon
oyuncuları. *Detay: SOURCES.md*
