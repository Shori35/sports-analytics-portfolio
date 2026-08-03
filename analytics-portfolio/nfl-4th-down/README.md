# 🏈 NFL 4th-Down Decisions — Go for It?

4. down'da **punt mu, FG mi, gamble (go) mı?** NFL'in en çok çalışılan karar problemi. Modern
analiz "sanılandan daha çok gitmeli" der. Bu analiz bunu **beklenen puan (EPA)** ve **dönüşüm
oranıyla** veriden yeniden üretir ve takımların cesaretini kıyaslar. (Karar analizi tekniği.)

## 📌 Ana Bulgular
- **Kısa mesafe yüksek olasılık:** 4th & 1 dönüşüm ~%68, 4th & 2 ~%58 → "1-2 yarda" gitmek
  çoğunlukla tutuyor.
- **"Go" beklenen puanda kazanıyor:** FG menzili dışında (45-68 yd) kısa mesafede, go ortalama
  EPA **+0.42** vs punt **−0.36** (~0.78 puan/oyun fark). FG seçim-bias'ı temizlenmiş adil kıyas.
- **Takım cesareti farklı:** en agresif BUF (%78), DET, CAR, PHI; en tutucu takımlar altta.
  Lig ort. ~%56 (yakın skor, 4th & 1-4, rakip sahaya yakın).
- **Bağlam belirleyici:** karar haritası rakip sahada+kısa mesafede yüksek go, kendi sahasında+uzun
  mesafede ~0 → takımlar kabaca rasyonel ama orta bölgede hâlâ "gitme" fırsatı var.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nfl-4th-down\01_fetch.py     # nflverse pbp 2022-2025 (4th downs)
.venv\Scripts\python.exe nfl-4th-down\02_analyze.py   # → fig/fig1-4 + data/results_4th.json
.venv\Scripts\python.exe nfl-4th-down\03_report.py    # → report/nfl_4th_down_report.pdf
```

## 📊 Grafikler
1. **fig1_conversion** — mesafeye göre dönüşüm oranı.
2. **fig2_epa_decision** — go vs punt (vs uzak FG) ortalama EPA (adil kıyas bölgesi).
3. **fig3_team_aggressiveness** — takım go oranı sıralaması (2025).
4. **fig4_decision_map** — saha konumu × mesafe go-oranı ısı haritası.

## ⚠️ Sınırlamalar
Gözlemsel EPA kıyası **seçim bias'ını** tümüyle gidermez (takımlar duruma göre karar verir); FG
menzili dışına sınırlayarak go-vs-punt'ı adilleştirdim ama rakip savunma kalitesi/hava/kadro
kontrol edilmedi. WP-tabanlı uç optimizasyon basitleştirildi. *Detay: SOURCES.md*
