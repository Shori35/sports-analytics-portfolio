# 🔴🟡 Galatasaray 2025-26 (v2) — Süper Lig vs Şampiyonlar Ligi Analizi

Futbol modülünün **kulüp analizi** parçası. Aynı takımın **iki farklı sahnede** (iç saha
ligi vs Avrupa'nın zirvesi) nasıl değiştiğini karşılaştırır: atak, savunma, şut hâkimiyeti,
**gol zamanlaması**, stil/disiplin ve golcüler — her biri ayrı grafiklerle.

### 🆕 v2 güçlendirmesi — istatistiksel kontrast
"İç sahada kral, Avrupa'da gerçeklik" farkı **gözle** net ama UCL yalnız 12 maç. Her farkın
gerçek mi yoksa küçük-örneklem şansı mı olduğunu **maç-bazlı bootstrap %95 CI + permütasyon
testiyle** (10,000'er tekrar, fig7) sınadım:
- **Anlamlı düşenler:** şut farkı/maç (p=0.018) ve **top hakimiyeti** (p=0.001) → Gala Avrupa'da
  "baskı kurma/territory" gücünü **istatistiksel olarak** kaybediyor.
- **Kanıtlanamayanlar:** gol/maç (p=0.08), yenen/maç (p=0.05), dönüşüm (p=0.28) — yön UCL aleyhine
  ama 12 maçla anlamlılığa ulaşmıyor. Fark var gibi ama "kesin" değil.
- **Ders:** büyük görünen fark bile küçük örneklemde şanstan ayrılamayabilir — territory kesin,
  finish/savunma **yalnız işaret**. (Osimhen imza projesindeki küçük-örneklem dersiyle paralel.)

> **Veri notu:** Veriler **FBref'ten kullanıcının CSV export'larıyla** alındı (StatsBomb
> J.League/Süper Lig'i kapsamıyor; FBref J1 CAPTCHA veriyordu). **xG / şut konumu / vücut
> bölümü YOK** — Süper Lig FBref'te Opta ileri verisiyle kapsanmıyor. Bu yüzden analiz
> **gerçek şut/gol/zaman/stil** sayılarına dayanır (chansın "kalitesi" = xG değerlendirilmez).

---

## 📌 Ana Bulgular — "İç sahada kral, Avrupa'da gerçeklik"

| | 🇹🇷 Süper Lig (34) | 🏆 UCL (12) |
|---|---|---|
| Sonuç | 24-5-5, **77 puan**, +47 | 5-1-6, R16 (Juve'yi eledi, Liverpool'a düştü) |
| Gol/maç | 2.26 | 1.42 |
| Şut/maç (kendi–rakip) | 16.4 – 10.1 = **+6.2** | 13.0 – 15.4 = **−2.4** |
| Dönüşüm G/Sh | 0.14 | 0.11 |
| Yenen/maç | 0.88 | 1.67 |
| Topa sahiplik | %62 | %50 |
| Orta/maç | 21.9 | 17.0 |

- **İç sahada ezici:** rakibi şutta ikiye katlıyor, az yiyor, çok topa sahip.
- **Avrupa'da tersine:** şutta geride, dönüşüm düşük, savunma iki kat sızdırıyor. Şut
  farkının en dibi Liverpool deplasmanı (0-4, şut farkı **−28**).
- **Zamanlama:** ligde geç-gol gücü (75'+ gollerin %23'ü); UCL'de **61-75'te yenen goller**
  yoğun (seviye arttığında o bölümde dayanamıyor).
- **Golcüler:** Osimhen 2 kulvarda **22 gol** (UCL 7). Icardi ligde 14, ama UCL'de sustu.

---

## 🎯 Bonus: Osimhen ON/OFF Analizi (LeBron on/off'un futbol versiyonu)

Osimhen Süper Lig'de **22 maç oynadı, 12 maç kaçırdı** — bu ayrım "var vs yok" karşılaştırması sağlıyor.

- **Osimhen VAR (22 maç):** 17-3-2, %77 galibiyet, **2.5 gol/maç**, dönüşüm 0.149, 2.45 puan/maç
- **Osimhen YOK (12 maç):** 7-2-3, %58, **1.83 gol/maç** (−%27), dönüşüm 0.118 (−%21), 1.92 puan/maç
- **🔑 Kilit bulgu:** Onsuz takım **daha çok topa sahip** (%64.8 vs %60.5) ve **neredeyse aynı şutu** atıyor
  (15.6 vs 16.8) — ama **dönüşüm %21 düşüyor**. Yani sorun şans yaratmak değil, **bitirici eksikliği**.
- **Katkı:** Osimhen oynadığı 22 maçta **15 gol + 5 asist**, takım gollerinin **%36'sına** direkt katkı;
  takımın şutlarının %26'sını tek başına atıyor.

---

## 📂 Klasör & Çalıştırma

```
galatasaray/
├── 12_analyze_galatasaray.py   # 6 FBref export'unu parse + 7 grafik (fig7=istatistiksel kontrast) → results_gala.json
├── 13_report_galatasaray.py    # → report/galatasaray_2025_26_report.pdf (takım analizi)
├── 14_osimhen_onoff.py         # Osimhen var/yok split + 4 grafik → fig/onoff_*, results_osimhen.json
├── 15_report_osimhen.py        # → report/osimhen_onoff_report.pdf
├── 16_assist_network.py        # gol yaratım ağı (Scorer+Assist) → fig/net_*, results_network.json
├── 17_report_assist.py         # → report/galatasaray_assist_network_report.pdf
├── data/   # raw_fixtures/shooting/misc/standard/goalkeeping/goallogs/osimhen_matchlog.csv + results_*.json
├── fig/    # fig1-6 (takım) + onoff_fig1-4 (Osimhen) + net_fig1-4 (assist ağı)
├── report/ # galatasaray_2025_26_report.pdf ✅  +  osimhen_onoff_report.pdf ✅  +  galatasaray_assist_network_report.pdf ✅
├── README.md · SOURCES.md
```

### 🕸️ Bonus 2: Gol Yaratım Ağı (assist network)
89 golün **%72'si asistli**. En büyük yaratıcı **Barış Alper Yılmaz** (12A+9G, çift tehdit),
 Yunus Akgün hub (9A+9G); finish Osimhen (22G) & Icardi'de (14G) yoğun. En güçlü kombolar:
Sané→Osimhen, Yunus→Osimhen, Barış Alper→Yunus. Yaratım **dağınık**, bitiricilik **konsantre**
→ Osimhen on/off bulgusuyla tutarlı. Çalıştırma: `16_assist_network.py` → `17_report_assist.py`.

```bash
.venv\Scripts\python.exe football\galatasaray\12_analyze_galatasaray.py   # takım analizi
.venv\Scripts\python.exe football\galatasaray\13_report_galatasaray.py
.venv\Scripts\python.exe football\galatasaray\14_osimhen_onoff.py         # Osimhen on/off
.venv\Scripts\python.exe football\galatasaray\15_report_osimhen.py
```

İnternet gerekmez — analizler `data/raw_*.csv` (FBref export'ları) üzerinden çalışır.

## ⚠️ Sınırlamalar
- **xG / şut konumu / kafa-ayak yok** (Süper Lig FBref'te ileri veriyle kapsanmıyor) →
  chans kalitesi değerlendirilmedi; analiz sayım-istatistiği + zamanlama temelli.
- Tek sezon; özellikle UCL (12 maç) küçük örneklem — v2'de bootstrap/permütasyonla anlamlılık
  açıkça işaretlendi (territory anlamlı, sonuç farkları değil). Gol sayıları kendi-kaleye golleri
  içerir (golcü sıralamasında hariç). Süper Lig kaleci verisi (SoTA) FBref'te eksik.

---
*Spor Analitiği Portfolyosu · Futbol modülü · Galatasaray 2025-26 · Veri: FBref (kullanıcı export)*
