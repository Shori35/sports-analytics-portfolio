# ⚾⏱️ MLB Pitch-Clock Effect (v2 — Anlamlılık Testli, 2023 Rule Change)

2023'te MLB **pitch clock** + **büyük kaideler** + **pickoff limiti** getirdi. Amaç: maçları
hızlandırmak ve çalmayı canlandırmak. Bu analiz **öncesi (2021-22)** vs **sonrası (2023-25)** doğal
deney olarak kural amacının gerçekleşip gerçekleşmediğini ölçer.

### 🆕 v2 güçlendirmesi — "görünen değişim gerçek mi?" (anlamlılık)
Lig-yıl toplamı yalnız 5 nokta → test için yetersiz. Bu yüzden **daha ince birime** indim:
maç süresi **maç-bazlı** (~380 maç örneklendi), çalma/skor **takım-sezon** bazlı. Welch t + bootstrap CI:
- **Maç süresi −28.8 dk [−34, −23], p<0.001** → anlamlı kısalma.
- **Çalma +0.24/takım/maç [0.18, 0.30], p<0.001** → anlamlı artış.
- **Skor +0.08/takım, p=0.31** → **anlamlı değil** (hücum değişmedi) → "hızlandı ama fakirleşmedi" **istatistiksel olarak** doğrulandı.

## 📌 Ana Bulgular
- **Maç süresi çok kısaldı:** ~190 dk → ~161 dk (−28 dk, **p<0.001**). En görünür etki.
- **Çalma patladı:** takım/maç çalma +%50 (**p<0.001**); başarı oranı %75.5 → %79.
- **Vuruş neredeyse değişmedi:** sayı/maç değişimi **anlamlı değil** (p=0.31) → tempo, oyun kalitesini bozmadı.
- **Çıkarım:** etki hedeflenen 2 metrikte anlamlı, yan etki (vuruş) yok — müdahale tasarımı başarılı.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-pitch-clock\01_fetch.py     # MLB Stats API lig totalleri + maç süresi örneği
.venv\Scripts\python.exe mlb-pitch-clock\02_analyze.py   # önce/sonra → fig/fig1-4 + results
.venv\Scripts\python.exe mlb-pitch-clock\03_report.py    # → report/mlb_pitch_clock_report.pdf
```

## 📊 Grafikler
1. **fig1_headline** — maç süresi (bar) + çalma/maç (çizgi), 2023 işaretli.
2. **fig2_steals** — çalma girişimi/başarı + başarı oranı.
3. **fig3_offense** — sayı/maç + ortalama (neredeyse sabit).
4. **fig4_summary** — öncesi→sonrası % değişim özeti.
5. **fig5_significance** 🆕 — öncesi/sonrası dağılım (box) + Welch t + bootstrap CI (süre & çalma).

## ⚠️ Sınırlamalar
Önce/sonra kıyası **kontrol grubu içermez** (anlamlılık farkın gerçekliğini gösterir, nedenselliği
kanıtlamaz); eşzamanlı diğer değişiklikler (2023 shift yasağı, top/hava) karışabilir. Anlamlılık:
maç süresi maç-bazlı (~75/yıl), çalma/skor takım-bazlı, Welch t + bootstrap CI. *Detay: SOURCES.md*
