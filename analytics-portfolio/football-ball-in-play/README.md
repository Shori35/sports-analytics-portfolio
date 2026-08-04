# ⚽⏱️ Champions League Finals — Ball-in-Play & Game Continuity

Futbolda 90 dakika sürekli oynanmaz — taç, kale vuruşu, faul, korner, sakatlık sık sık durdurur.
Bu analiz CL finallerinin olay verisinden **ball-in-play (efektif oyun) süresini** tahmin eder ve
oyunun **sürekliliğini** + onu kesen **durak nedenlerini** ayrıştırır. *(Kullanıcı isteği: topun
oyunda kalma süresi & oyun sürekliliği.)*

## 📌 Ana Bulgular
- **Efektif oyun ~maçın %60'ı:** CL finallerinde ortalama **~65 dk** ball-in-play (efektif oran ~%63).
  Gerisi ölü zaman (yeniden başlatma bekleme).
- **En büyük kesici: faul (serbest vuruş) + taç:** maç başına serbest vuruş ~13 dk, taç ~9.5 dk,
  kale vuruşu ~7.5 dk "ölü zaman".
- **Yıllara göre net trend yok:** efektif oran yıl-trendi zayıf (finaller yüksek varyanslı, n=15).
- **Uzatmalı finaller** toplam oyun süresini artırır (efektif *oran*'dan ayrı okunmalı).

## 📂 Çalıştırma
```
.venv\Scripts\python.exe football-ball-in-play\01_fetch.py     # StatsBomb CL finals events (15 maç)
.venv\Scripts\python.exe football-ball-in-play\02_analyze.py   # efektif süre → fig/fig1-3 + results
.venv\Scripts\python.exe football-ball-in-play\03_report.py    # → report/cl_ball_in_play_report.pdf
```

## 📊 Grafikler
1. **fig1_bip** — maç bazında ball-in-play vs ölü zaman (efektif % etiketli).
2. **fig2_trend** — yıllara göre efektif oyun oranı + trend.
3. **fig3_stoppages** — yeniden-başlatma tipine göre ortalama ölü zaman.

## ⚠️ Sınırlamalar
**Önemli:** ölü zaman, olaylar arası "yeniden başlatmaya kadar geçen boşluk"tan **tahmindir**; topun
çıktığı kesin an kaydedilmez → ball-in-play'i **hafif fazla** tahmin edebilir (buradaki ~%63,
literatürdeki ~%55'ten biraz yüksek). Yalnız CL finalleri (atipik, gergin) ve 15 maç. *Detay: SOURCES.md*
