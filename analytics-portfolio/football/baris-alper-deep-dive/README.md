# ⚽🔴🟡 Barış Alper Yılmaz Derinlemesine (Galatasaray)

Galatasaray'ın çok-yönlü kanadı — kariyer gelişimi, 2025-26 rol kartı, pozisyon
esnekliği, gol zamanlaması ve kimi besliyor / kim besliyor (assist ağı).

> **Önemli:** Bu analiz **yalnızca Galatasaray** çıkışlıdır. Verideki **milli takım
> (Türkiye) maçları (Dünya Kupası / elemeler / hazırlık) tamamen çıkarılmıştır**.

## 📌 Ana Bulgular
- **Yükselen kariyer eğrisi:** Süper Lig golleri **0 → 4 → 6 → 12 → 8**; kros sayısı
  **11 → 34 → 79 → 105 → 131** patlaması → golcüden **üreticiye** rol genişlemesi.
- **2025-26 üç-tarafı:** Süper Lig 30 maç, **8 gol + 11 asist** (90'da G+A 0.74);
  ayrıca kros 5.1 / kazanılan faul 2.0 / top kazanma 0.5 (90'da) → çok yönlü katkı.
- **Taktiksel esneklik:** 2025-26'da **AM 30 / FW 7 / LM 1** maç — çoklu pozisyon.
- **Bağlantı hub'ı:** GS kariyerinde en çok **İcardi (5), Osimhen (3), Y. Akgün (3),
  Mertens (3)** asist etti; kendisi **Y. Akgün / Mertens / Aktürkoğlu (3'er)** ile beslendi.
- **Sahne farkı = gelişim alanı:** UCL'de 12 maçta 90'da G+A **0.18** (lig 0.74) —
  Avrupa'da üretkenliği tekrarlamak sonraki adım.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe football\baris-alper-deep-dive\01_analyze.py   # → fig/fig1-5 + data/results_bay.json
.venv\Scripts\python.exe football\baris-alper-deep-dive\02_report.py    # → report/baris_alper_deep_dive_report.pdf
```

## 📊 Grafikler
1. **fig1_career** — Süper Lig gol (bar) + kros (çizgi): golcüden üreticiye.
2. **fig2_rolecard** — 2025-26 rol kartı (90'da gol/asist/şut/kros/faul/top kazanma).
3. **fig3_versatility** — pozisyon dağılımı + lig vs UCL G+A/90.
4. **fig4_connections** — kimi asist etti / kim onu asist etti (GS kariyer).
5. **fig5_timing** — GS kariyer 32 golün dakika dağılımı (ort. 49').

## ⚠️ Sınırlamalar
Sadece Galatasaray maçları; milli takım hariç. FBref kullanıcı CSV export'una dayanır;
**xG/xA yok** → gerçek sayım istatistikleriyle betimleyici analiz. Tek oyuncu, sınırlı
örneklem. *Detay: SOURCES.md*
