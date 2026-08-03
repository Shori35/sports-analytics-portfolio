# 🏀 NBA In-Game Win Probability Model

"Şu an kim kazanıyor" sorusunu sayısallaştıran **Win Probability (WP)** modeli. Play-by-play'den
her anın **skor farkı ve kalan süresi** çıkarılıp, "süre azaldıkça liderliğin değeri artar"
**zaman-kaldıraç** özelliğiyle lojistik regresyonla WP tahmin edilir; ayrı bir maç grubunda
doğrulanır. (Yeni teknik: canlı olasılık modellemesi.)

## 📌 Ana Bulgular
- **Yüksek doğruluk:** tutulan sette **AUC 0.857**, Brier 0.163, isabet %74.
- **"Aynı fark, farklı değer":** kalan 36 dk'da 5 sayı küçük avantaj; kalan 1 dk'da 5 sayı neredeyse
  kesin galibiyet — WP eğrisi geç saatte dikleşir.
- **Ev avantajı:** fark=0 anında ev sahibi WP'si ~%55; model bunu kendiliğinden öğreniyor.
- **Büyük geri dönüşler:** kazananın bir ara **%0.8**'e düştüğü maçlar (IND-MIL vb.) tek eğride görünür.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-win-prob\01_fetch.py     # 180 maç örneği pbp v3 + sonuçlar (nba_api)
.venv\Scripts\python.exe nba-win-prob\02_analyze.py   # lojistik WP + doğrulama → fig/fig1-3 + results
.venv\Scripts\python.exe nba-win-prob\03_report.py    # → report/nba_win_prob_report.pdf
```

## 📊 Grafikler
1. **fig1_wp_curves** — skor farkı × kalan süreye göre WP eğrileri.
2. **fig2_calibration** — tahmin vs gerçek galibiyet oranı (model doğrulama).
3. **fig3_comebacks** — en büyük geri dönüş maçlarının WP gidişatı.

## ⚠️ Sınırlamalar
Özellikler yalnız skor farkı + kalan süre (top sahipliği, faul, takım gücü, OT basitleştirildi).
180 maçlık örneklemle eğitildi (tüm sezon değil). Uzatma son periyot gibi ele alındı. Tahmin
olasılıktır — düşük WP "imkânsız" değildir. *Detay: SOURCES.md*
