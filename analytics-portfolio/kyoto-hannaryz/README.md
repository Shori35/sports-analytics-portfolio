# 🏀🇯🇵 京都ハンナリーズ (Kyoto Hannaryz) — B.League 2025-26 Takım Analizi

Spor analitiği portfolyosunun **Japonca / B.League modülü** — muhtemelen bir Japon
basketbol kulübünün analitik departmanına en yakın çalışma. Gerçek B.League verisiyle,
tamamen tekrar üretilebilir bir **takım teşhis raporu** + otomatik **6 sayfalık Japonca
PDF**: hücum/savunma verimliliği → ligdeki zayıf noktalar → **nasıl gelişilir** (nicel).

> **Konu:** 京都ハンナリーズ'in 2025-26 sezonunu B1'in **26 takımı** içinde göreli
> değerlendirmek; zayıflıkları teşhis etmek ve somut, **etkisi ölçülmüş** gelişim
> önerileri sunmak.

---

## 📌 Ana Bulgular (2025-26, B1 26 takım)

- **Genel:** Efektiflik farkı (Net) **−9.1** (lig 23.) — hem hücum hem savunma ortalama-altı.
  **Hücum daha büyük sorun.**
- **Hücum (ORtg 104.1, 23.):**
  - **Güçlü yönler:** Asist% 76.4 (**2.**), Steal% 11.6 (**3.**), ofansif ribaund (10.)
    → iyi top hareketi, ön-baskı, hücum ribaundu.
  - **Zayıflıklar:** eFG .501 (22.), TS .530 (24.), 3P% .325 (19.), **FT% .683 (24.)**,
    ve **TOV% 17.3 (25. — lig en kötüsü)** → *iyi pozisyon üretiyor ama bitiremiyor + topu
    kaybediyor.*
- **Savunma (DRtg 113.2, 16.):** rakibe yüksek isabet yaptırıyor (opp FG% .471, 22.),
  zayıf defansif ribaund (DRB% 66.5, 23.); ama top çaldırma iyi (baskı işliyor).
- **Gelişim (nicel tahmin):** 3 hücum zayıflığını lig ortalamasına çekmek →
  ORtg **104.1 → ~111.5 (+7.4)**, lig ortalaması (111.2) seviyesine:
  - ① Top kaybını azalt (TOV% 17.3→14.7): **+2.6 ORtg**
  - ② Şut verimini yükselt (eFG .501→.522): **+3.7 ORtg**
  - ③ Serbest atışı düzelt (FT% .683→.732): **+1.1 ORtg** (en kolay, "bedava sayı")

> ⚠️ Göreli analiz; rakip kalitesi/sakatlık/kadro değişimi/taktik bağlam düzeltilmedi.
> Gelişim etkileri basitleştirilmiş tahmindir. Verimlilik metrikleri RealGM tahminine dayanır.

---

## 📂 Klasör Yapısı

```
kyoto-hannaryz/
├── src/
│   └── kyoto_hannaryz_analysis.py   # Tüm pipeline (veri→karşılaştırma→figür→PDF)
├── data/
│   ├── bleague_2025_26_raw.json     # Tarayıcıyla çekilen HAM veri (kaynak: RealGM)
│   ├── bleague_advanced.csv         # Advanced (ORtg/DRtg/four factors) — 26 takım
│   ├── bleague_team.csv             # Takım per-game (şut/skor)
│   └── bleague_opponent.csv         # Rakip per-game (savunma teşhisi)
├── figures/
│   ├── fig1_positioning.png         # ORtg×DRtg lig konumlandırması
│   ├── fig2_fourfactors.png         # Kyoto vs lig: temel faktörler
│   ├── fig3_ranks.png               # Metrik bazlı lig sırası (güçlü/zayıf)
│   └── fig4_impact.png              # Gelişim etkisi (şelale grafiği)
├── report/
│   └── kyoto_hannaryz_report.pdf    # ✅ NİHAİ TESLİMAT — 6 sayfa Japonca PDF
├── README.md
└── SOURCES.md
```

---

## ▶️ Nasıl Çalıştırılır

```bash
# Portfolyo kökünden:
.venv\Scripts\python.exe kyoto-hannaryz\src\kyoto_hannaryz_analysis.py
```

Pipeline, `data/bleague_2025_26_raw.json` içindeki kaydedilmiş ham veriden çalışır —
ek bir çevrimiçi çekime gerek yoktur; ekstra bir Python paketi gerekmez.

> **Veri notu:** RealGM, script (requests) isteklerini **HTTP 403** ile engelliyor.
> Bu yüzden veri, gerçek bir tarayıcıyla çekilip JSON olarak kaydedildi; analiz o
> kayıttan tam olarak yeniden üretilebilir. Yeni sezon için ham JSON'ı güncellemek yeterli.

---

## 🔬 Metodoloji (özet)

1. **Veri:** RealGM — B.League 2025-26 (Advanced / Team / Opponent), 26 takım.
2. **Göreli değerlendirme:** Her metrik için Kyoto'nun değeri vs lig ortalaması, lig
   sırası ve standartlaştırılmış skor (z). Ortalamadan belirgin sapanlar **güçlü/zayıf**.
3. **Teşhis:** Hücum kendi istatistikleriyle, savunma rakip (被) istatistikleriyle.
4. **Gelişim tahmini:** eFG/TOV/FT açıklarını possession-tabanlı basit formüllerle
   ORtg puanına çevirip önceliklendirme.

## ⚠️ Sınırlamalar

- Göreli/betimleyici analiz — nedensel değil (rakip kalitesi, sakatlık, kadro, taktik hariç).
- Gelişim etkileri basitleştirilmiş, bağımsız-ortalamalama varsayımıyla.
- ORtg/DRtg/Poss RealGM tahminidir.

## 🚀 Olası Geliştirmeler

- Oyuncu bazlı katkı (lineup on/off, kim TO üretiyor / kim verimli).
- Rakip-kalitesine göre düzeltme, ev/deplasman ayrımı.
- Sezon-içi trend (form eğrisi) ve belirli rakiplere karşı profil.

---
*Spor Analitiği Portfolyosu · 京都ハンナリーズ / B.League modülü · Veri: RealGM*
