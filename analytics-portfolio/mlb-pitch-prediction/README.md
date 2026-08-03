# ⚾ MLB Pitch-Type Prediction (Classification)

Batter "sonraki topu" okuyabilse büyük avantaj. Peki **sadece maç durumundan** (sayı, koşucu,
diziliş) atış türü (speed/breaking/offspeed) ne kadar tahmin edilebilir? Bu analiz Statcast'ın
tüm atışlarına **Random Forest sınıflandırıcı** uygular; **doğruluk** ve **neyin belirleyici**
olduğunu ölçer. (Sınıflandırma tekniği: confusion matrix, feature importance, baseline kıyası.)

## 📌 Ana Bulgular
- **Tahmin zor (ama mümkün):** doğruluk **%58**, "hep speed" baseline'ı (%56) **+%4** aşıyor.
  Büyük sıçrama yok → **atıcılar türü iyi karıştırıyor** (belirsizliği koruyor).
- **En büyük ipucu: atıcının kendi eğilimi** (feature importance #1). Kimin attığı en güçlü sinyal.
- **Sayı (count) durumsal sinyal:** 3-0/3-1 → ~%90 speed; 0-2/1-2 → breaking artar. "Sayıyı
  okumak" sezgisini veri doğruluyor.
- **Speed en okunabilir:** tür bazında recall'da speed en yüksek; breaking/offspeed daha zor.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-pitch-prediction\01_fetch.py     # Statcast 3 hafta (pybaseball)
.venv\Scripts\python.exe mlb-pitch-prediction\02_analyze.py   # RF sınıflandırıcı → fig/fig1-4 + results
.venv\Scripts\python.exe mlb-pitch-prediction\03_report.py    # → report/mlb_pitch_prediction_report.pdf
```

## 📊 Grafikler
1. **fig1_confusion** — confusion matrix (satır-normalize).
2. **fig2_importance** — özellik önemi (atıcı eğilimi/sayı/önceki top).
3. **fig3_fastball_by_count** — sayıya göre speed oranı (tahmin edilebilirliğin kaynağı).
4. **fig4_accuracy** — model vs baseline + tür bazında recall.

## ⚠️ Sınırlamalar
3 haftalık örneklem; türler 3 gruba indirildi. Atıcı speed-eğilimi **yalnız train'den** hesaplandı
(leakage önlendi; bilinmeyen atıcı = lig ort.). Bireysel atıcı modelleri ve fiziksel (hız/release)
özellikler (atış sonrası bilinir) kullanılmadı. *Detay: SOURCES.md*
