# 🏀 NBA Aging Curves — Delta Method (2013-14 → 2024-25)

Oyuncular kaç yaşında zirveye çıkıp nasıl geriliyor? Yaşa göre basit ortalama **yanıltıcıdır**
(ileri yaşta sadece iyi oyuncular kalır = hayatta kalma yanlılığı). Bu analiz **delta method**
ile (aynı oyuncunun "bir sonraki sezona göre farkı"nı yaşa göre ortalayıp kümüle eder) bu
yanlılığı azaltarak yaş-performans ilişkisini tahmin eder.

## 📌 Ana Bulgular
- **Toplam üretkenlik zirvesi ~26 yaş:** impact/36 (sayı+rib+asist+top çalma+blok−top kaybı)
  20'li yaşların başında hızla yükselir, ~26'da tepe yapar.
- **"Hacim erken, verim geç":** Sayı hacmi ~26'da (fiziksel), TS% verimi ~27'de zirve — ve
  verim 30'lu yaşların başına dek yüksek kalır (teknik/tecrübe).
- **Düşüş hızlanır:** Zirve sonrası gerileme yavaş başlar, 30 yaşından sonra ivmelenir.
- **Uygulama:** Çok yıllık sözleşme/takas değerlendirmesinde oyuncunun yaşını bu eğriye koyup
  "kalan değer"i tahmin etmek standart yaklaşımdır.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-aging-curves\01_fetch.py     # 12 sezon totals (~1-2 dk)
.venv\Scripts\python.exe nba-aging-curves\02_analyze.py   # delta method → fig/fig1-3 + results
.venv\Scripts\python.exe nba-aging-curves\03_report.py    # → report/nba_aging_curves_report.pdf
```

## 📊 Grafikler
1. **fig1_aging_composite** — impact/36 kümülatif delta eğrisi (zirve=0).
2. **fig2_scoring_vs_efficiency** — sayı/36 vs TS%, kendi zirvelerine normalize (peak kayması).
3. **fig3_dev_vs_decline** — yaşa göre ortalama yıl-yıl değişim (yeşil büyüme / kırmızı gerileme).

## ⚠️ Sınırlamalar
Delta method hayatta kalma yanlılığını azaltır ama tamamen yok etmez (gerileyen oyuncu ertesi
yıl eşiği tutmayıp çiftten düşer → düşüşü hafife alabilir). Her sezon ≥500 dk rotasyon oyuncusu;
her yaş ≥20 çift. impact/36 basit box bileşimidir (pozisyon/savunma kalitesi yok). *Detay: SOURCES.md*
