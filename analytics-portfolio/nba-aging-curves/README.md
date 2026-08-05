# 🏀 NBA Aging Curves (v2) — Delta Method + Bootstrap CI (2013-14 → 2024-25)

Oyuncular kaç yaşında zirveye çıkıp nasıl geriliyor? Yaşa göre basit ortalama **yanıltıcıdır**
(ileri yaşta sadece iyi oyuncular kalır = hayatta kalma yanlılığı). Bu analiz **delta method**
ile (aynı oyuncunun "bir sonraki sezona göre farkı"nı yaşa göre ortalayıp kümüle eder) bu
yanlılığı azaltarak yaş-performans ilişkisini tahmin eder.

### 🆕 v2 güçlendirmesi — belirsizlik
Zirve yaşı tek bir sayı olarak verilmişti; oysa tahmindir. **Oyuncu-bazlı cluster bootstrap**
(1500 tekrar) ile zirve yaşına **%95 CI** ve eğriye **güven bandı** eklendi:
- **Toplam zirve 26 yaş, CI [25, 28]** — "20'li ortalar" güvenle söylenebilir.
- **"Hacim erken, verim geç" bir EĞİLİM ama kanıtlanmış değil:** TS%'in sayıdan geç zirve
  yapması p=0.069 → anlamlılık eşiğine ulaşmıyor (TS% zirve CI'sı geniş [27, 33]). Dürüst okuma.

## 📌 Ana Bulgular
- **Toplam üretkenlik zirvesi 26 yaş [CI 25-28]:** impact/36 20'li yaşların başında hızla
  yükselir, 20'li ortalarda tepe yapar (bootstrap CI ile).
- **"Hacim erken, verim geç" (eğilim):** Sayı hacmi ~26 [25-27], TS% verimi ~27 [27-33] — yön
  bu ama fark istatistiksel olarak kesin değil (p=0.069).
- **Düşüş hızlanır:** Zirve sonrası gerileme 30 yaşından sonra ivmelenir.
- **Uygulama:** Çok yıllık sözleşme/takas değerlendirmesinde yaşı bu eğriye koyup "kalan değer"i
  (belirsizliğiyle) tahmin etmek standart yaklaşımdır.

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
her yaş ≥20 çift. CI'lar oyuncu-bazlı cluster bootstrap ile. impact/36 basit box bileşimidir
(pozisyon/savunma kalitesi yok). *Detay: SOURCES.md*
