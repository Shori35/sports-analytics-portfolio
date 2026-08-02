# ⚾ MLB 2026 — Bat Tracking Analizi (Statcast'in En Yeni Verisi)

Portfolyonun beyzbol modülüne güncel ve **novel** bir açı: MLB'nin 2024'ten beri yayınladığı
**bat tracking** (savırma hızı / savırma uzunluğu) verisiyle *"sert savurmak işe yarıyor mu?"*
sorusunu 2026 sezonu (devam ediyor) üzerinden inceler.

> **Konu:** Bat speed → **güç** mü getiriyor, **temas** mı kaybettiriyor? Ve üretimi (xwOBA)
> asıl ne öngörüyor — ham hız mı, yoksa hızı isabetle birleştirmek (blast) mi?

---

## 📌 Ana Bulgular (2026 sezon-içi, 459 vurucu, ≥100 savırma)

- **Hız → güç (gerçek):** avg bat speed ↔ barrel% **r = 0.68** — sert savuran daha çok sert vuruş üretir.
- **Hız → whiff (bedel):** avg bat speed ↔ whiff% **r = 0.53** — sert savırma temas kaybettirir (denge).
- **Ham hız üretimi zayıf öngörür:** bat speed ↔ xwOBA sadece **r = 0.34** (denge yüzünden).
- **🔑 Asıl mesele "blast":** hızlı **+** isabetli savırma oranı (blast) ↔ xwOBA **r = 0.68** —
  ham hızın ~2 katı açıklama gücü. *"Ne kadar sert" değil, "sertliği ne kadar ortadan yakalıyorsun".*
- **Liderler:** En hızlı — Caminero (79.9), Stanton, Walker. Blast — Caminero, Alvarez, Soto, Tatís Jr.
  Elit "hız × isabet" birleştirenler: **Alvarez, Soto, Ohtani, Wood**.

---

## 📂 Klasör & Çalıştırma

```
mlb-bat-tracking/
├── 01_fetch_data.py   # Savant bat-tracking LB + pybaseball expected/exitvelo → data/
├── 02_analyze.py      # merge + korelasyonlar + 5 grafik → fig/, results_bat.json
├── 03_report.py       # → report/mlb_bat_tracking_report.pdf (5 sayfa Japonca)
├── data/ · fig/ · report/ · README.md · SOURCES.md
```

```bash
.venv\Scripts\python.exe mlb-bat-tracking\01_fetch_data.py
.venv\Scripts\python.exe mlb-bat-tracking\02_analyze.py
.venv\Scripts\python.exe mlb-bat-tracking\03_report.py
```

## 🔬 Metodoloji
- **Bat tracking:** Baseball Savant bat-tracking leaderboard (per-batter): avg_bat_speed,
  swing_length, hard_swing_rate, squared_up_per_swing, **blast_per_swing**, whiff_per_swing.
- **Üretim/güç:** pybaseball `statcast_batter_expected_stats` (xwOBA=est_woba, est_slg) +
  `statcast_batter_exitvelo_barrels` (brl_percent, avg EV). MLBAM id ile merge.
- Pearson korelasyonları + hız×isabet quadrant + xwOBA-öngörü kıyası.

## ⚠️ Sınırlamalar
- Korelasyon ≠ nedensellik. Bat speed; küme/count/hedefe göre de değişir.
- **2026 sezon ortası** → standart değerler kesinleşmemiş (≥100 savırma filtresi).
- Barrel/xwOBA batted-ball temelli; selektivite/koşu hızı kapsam dışı.

---
*Spor Analitiği Portfolyosu · Beyzbol · MLB 2026 bat tracking · Veri: Baseball Savant / Statcast*
