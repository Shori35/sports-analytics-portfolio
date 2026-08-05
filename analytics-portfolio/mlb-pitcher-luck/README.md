# ⚾ MLB (v2) — Atıcı Şans & Regresyon (ERA vs xERA) + Çok-Sezon Doğrulama

Portfolyonun beyzbol modülüne **atıcı** tarafını ekleyen analiz (önceki ikisi vurucuydu).
Portfolyonun "beklenen vs gerçek / ortalamaya dönüş" temasını atıcılara taşır:
**ERA, şansa (BABIP, sıralama, strand-rate) çok bağlıdır; xERA (beklenen ERA) izin verilen
top-kalitesinden hesaplanır ve gerçek beceriye daha yakındır.** ERA−xERA farkı = şans.

### 🆕 v2 güçlendirmesi — çok-sezon regresyon-to-mean (2021-2026)
Tek sezonun "şanslı/şanssız" etiketi doğruysa, sapma ertesi yıl kaybolmalı. 2021-2026'nın tüm
ardışık çiftlerini (555 çift, ≥300 batter-faced) toplayıp doğruladım:
- **ERA−xERA sapmasının ~%98'i ertesi yıl kayboluyor** (regresyon eğimi **−0.98**, bootstrap
  95%CI [−1.13, −0.83]). Neredeyse **saf şans** — vurucu wOBA sapmasından (~%78) bile daha uçucu.
- **xERA (r=0.35) ertesi yıl ERA'yı ERA'nın kendisinden (r=0.24) daha iyi öngörüyor.**
- 5 sezon-çiftinin hepsinde güçlü negatif eğim (−0.76 … −1.30) → yapısal, tesadüf değil.

> **Konu:** Hangi atıcılar "şanslı" (ERA'sı xERA'dan çok iyi → yükselmesi bekleniyor) veya
> "şanssız" (ERA >> xERA → düzelmesi bekleniyor)? Ve kim gerçekten iyi (en düşük xERA)?
> Analistlerin trade-deadline / projeksiyonda tam yaptığı iş.

---

## 📌 Ana Bulgular (2026 sezon-içi, 366 atıcı; leaderboard'lar için bip≥120)

- **Sapma büyük:** |ERA − xERA| ortalaması **0.76** — sezon-ortası ERA bol şans içeriyor.
- **En şanslı (ERA yükselecek):** **Sugano** (ERA 4.47 / xERA **7.22**), Rodriguez, Kelly,
  Graceffo, McGreevy — sonuçları içeriğin çok üstünde → "sat" adayı.
- **En şanssız (düzelecek):** **Senga** (ERA 8.66 / xERA **5.27**), Sterner, Perkins,
  Johnson, Lopez — içerik iyi ama ERA kötü → "al" adayı.
- **Gerçek elit (en düşük xERA):** Misiorowski, Varland, Taylor, Fried, Wheeler.
- **Neden xERA = beceri:** **被 barrel% ile xERA r=0.60** — sert kontağı önlemek işin özü.
  (xwOBA-against ile xERA r=0.99, neredeyse tanımsal.)

---

## 📂 Klasör & Çalıştırma

```
mlb-pitcher-luck/
├── 01_fetch_data.py   # Savant expected-stats (2026 + 2021-26 çok-sezon) + pybaseball exitvelo → data/
├── 02_analyze.py      # ERA-xERA şans + gerçek-elit + çok-sezon regresyon (fig5) → results_pitcher.json
├── 03_report.py       # → report/mlb_pitcher_luck_report.pdf (6 bölüm Japonca)
├── data/ · fig/ · report/ · README.md · SOURCES.md
```

```bash
.venv\Scripts\python.exe mlb-pitcher-luck\01_fetch_data.py
.venv\Scripts\python.exe mlb-pitcher-luck\02_analyze.py
.venv\Scripts\python.exe mlb-pitcher-luck\03_report.py
```

## 🔬 Metodoloji
- **Veri:** Baseball Savant "expected statistics" leaderboard (type=pitcher): `era`, `xera`,
  `era_minus_xera_diff`, xwOBA-against (requests + tarayıcı UA). + pybaseball
  `statcast_pitcher_exitvelo_barrels`: 被barrel% / 被hard-hit%.
- **Şans:** ERA − xERA (negatif = şanslı, pozitif = şanssız). xERA ≈ gerçek beceri.
- Pearson korelasyonları (barrel%→xERA) + ERA-vs-xERA saçılım/regresyon haritası.

## ⚠️ Sınırlamalar
- xERA top-kalitesi temelli; sıralama/savunma/park/sakatlık tam yansımaz.
- **2026 sezon ortası** → değerler kesin değil. Korelasyon ≠ nedensellik.
- Leaderboard bip≥120 ile sınırlı; starter/reliever ayrımı yapılmadı.

> **Not:** FanGraphs (pybaseball `pitching_stats`) scraper'ı şu an HTTP hatası veriyor;
> bu yüzden ERA/xERA doğrudan Baseball Savant'tan alındı (Statcast-native).

---
*Spor Analitiği Portfolyosu · Beyzbol · MLB 2026 atıcı şans/regresyon · Veri: Baseball Savant / Statcast*
