# 🏈 NFL 4th-Down Decisions (v2) — Go for It? (+ Anlamlılık)

4. down'da **punt mu, FG mi, gamble (go) mı?** NFL'in en çok çalışılan karar problemi. Bu analiz
bunu **beklenen puan (EPA)** ve **dönüşüm oranıyla** veriden yeniden üretir.

### 🆕 v2 güçlendirmesi — "go daha iyi" istatistiksel olarak sağlam mı?
- **Bootstrap %95 CI + Welch t-testi:** FG menzili dışı kısa mesafede go EPA **+0.42 [0.18, 0.65]**
  vs punt **−0.36 [−0.43, −0.29]**; fark **+0.78 [0.53, 1.03], p<0.001** → CI'lar örtüşmüyor,
  "go daha iyi" **istatistiksel olarak anlamlı** (sayının rastlantısı değil).
- **Wilson %95 CI:** mesafeye göre dönüşüm oranlarına güven aralığı (küçük-n bin'ler için sağlam).

## 📌 Ana Bulgular
- **Kısa mesafe yüksek olasılık:** 4th & 1 dönüşüm ~%68, 4th & 2 ~%58 (Wilson CI'lı).
- **"Go" beklenen puanda anlamlı kazanıyor:** go +0.42 vs punt −0.36, fark +0.78 [0.53, 1.03], **p<0.001**.
- **Takım cesareti farklı:** en agresif BUF (%78), DET, CAR, PHI; lig ort. ~%56.
- **Bağlam belirleyici:** rakip sahada+kısa mesafede yüksek go; orta bölgede hâlâ "gitme" fırsatı var.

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
menzili dışına sınırlayarak go-vs-punt'ı adilleştirdim ama rakip savunma/hava/kadro kontrol
edilmedi (anlamlılık, farkın rastlantı olmadığını gösterir; nedenselliği kanıtlamaz). Anlamlılık:
bootstrap CI + Welch t (go vs punt) ve Wilson CI (dönüşüm). *Detay: SOURCES.md*
