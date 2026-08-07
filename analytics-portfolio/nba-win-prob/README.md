# 🏀 NBA In-Game Win Probability Model (v2 — Skill Score & CI)

"Şu an kim kazanıyor" sorusunu sayısallaştıran **Win Probability (WP)** modeli. Play-by-play'den
skor farkı + kalan süre → **zaman-kaldıraç** özelliğiyle lojistik WP; ayrı maç grubunda doğrulanır.

### 🆕 v2 güçlendirmesi — düzgün model değerlendirmesi
Zaten train/test holdout + kalibrasyon vardı; v2'de değerlendirmeyi tamamladım:
- **Bootstrap %95 CI (maç-cluster):** AUC 0.857 **[0.78, 0.92]**, Brier 0.163 **[0.13, 0.20]** —
  metriklerin belirsizliği (maç-içi korelasyonu dikkate alarak).
- **Brier Skill Score +0.35** (base-rate'e göre olasılık kalitesi belirgin üstün).
- **Baseline kıyası (dürüst nüans):** 0/1 kazanan-tahmininde "mevcut lider kazanır" sezgisi %75.3,
  model %73.7 ile **kıyasıya** ―― WP modelinin değeri kazananı seçmekte değil, **kalibre olasılıkta**
  (leverage/geri-dönüş ölçümü, canlı ekran).

## 📌 Ana Bulgular
- **İyi kalibre + yüksek identite:** AUC 0.857 [0.78, 0.92], Brier 0.163 [0.13, 0.20], **BSS +0.35**.
- **"Aynı fark, farklı değer":** kalan 1 dk'da 5 sayı neredeyse kesin — WP eğrisi geç saatte dikleşir.
- **Ev avantajı:** fark=0'da ev WP'si ~%55 (model kendiliğinden öğreniyor).
- **Baseline nüansı:** 0/1 isabette "lider kazanır" (%75) modelle (%74) kıyasıya; asıl değer olasılıkta.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-win-prob\01_fetch.py     # 180 maç örneği pbp v3 + sonuçlar (nba_api)
.venv\Scripts\python.exe nba-win-prob\02_analyze.py   # lojistik WP + doğrulama → fig/fig1-3 + results
.venv\Scripts\python.exe nba-win-prob\03_report.py    # → report/nba_win_prob_report.pdf
```

## 📊 Grafikler
1. **fig1_wp_curves** — skor farkı × kalan süreye göre WP eğrileri.
2. **fig2_calibration** — tahmin vs gerçek galibiyet oranı + Brier/AUC %95 CI.
3. **fig3_comebacks** — en büyük geri dönüş maçlarının WP gidişatı.
4. **fig4_baselines** 🆕 — isabet: çoğunluk (base-rate) / "lider kazanır" / WP modeli (+BSS).

## ⚠️ Sınırlamalar
Özellikler yalnız skor farkı + kalan süre (top sahipliği, faul, takım gücü, OT basitleştirildi).
180 maçlık örneklemle eğitildi (tüm sezon değil). Uzatma son periyot gibi ele alındı. Tahmin
olasılıktır — düşük WP "imkânsız" değildir. *Detay: SOURCES.md*
