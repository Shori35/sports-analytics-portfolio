# 🏀💜💛 Lakers On/Off Analizi — LeBron & Dončić Hücum Verimliliği

Spor analitiği portfolyosunun **ikinci basketbol modülü** (takım-odaklı). Gerçek NBA
lineup verisiyle (stats.nba.com / nba_api), Lakers'ın hücum verimliliğini iki yıldızın
sahada olup olmamasına göre 4 senaryoya ayıran, tamamen tekrar üretilebilir bir
**on/off analizi** + otomatik **6 sayfalık Japonca PDF**.

> **Konu:** Lakers'ın hücumu, **LeBron** ve **Dončić**'in sahada olup olmamasına göre
> nasıl değişiyor? 4 senaryo: **İkisi de** / **Sadece LeBron** / **Sadece Dončić** /
> **İkisi de yok**. Her biri için possession-ağırlıklı **Offensive Rating** ve
> **Four Factors**. Bu, portfolyodaki "beklenen vs gerçek" temasını takım/uyum
> boyutuyla tamamlar.

---

## 📌 Ana Bulgular (2025-26 tam sezon)

| Senaryo | Possession | Hücum Rtg | eFG% | TOV% |
|---|---|---|---|---|
| **Sadece Dončić** | 2546 | **116.2** 🔥 | 58.9 | 12.4 |
| **İkisi de** | 2463 | 112.8 | 57.6 | 12.3 |
| **Sadece LeBron** | 1804 | 111.1 | 56.6 | 14.5 |
| **İkisi de yok** | 1722 | **104.4** | 55.3 | 14.3 |

- **Dončić liderliğindeki beşliler en verimli** (116.2) — en yüksek eFG% ve düşük TOV.
- **İki yıldızdan biri sahadayken hücum güçlü** (111-116, lig ortalaması ~114.8 civarı);
  **ikisi de dinlenince 104.4'e çöküyor** → **stagger (nöbetleşe oynatma) kritik**.
- **Neden?** Four Factors'a göre fark esas olarak **eFG% ve TOV%**'ten geliyor.
  **Dončić sahadayken TOV düşük** (top güvenliği); iki yıldız olmayan beşlilerde hem şut
  verimi hem top kaybı kötüleşiyor.
- **Robustluk:** Aynı desen 2024-25 (Dončić transfer sonrası, küçük örneklem) verisinde
  de tekrarlanıyor — ikisi de yok en düşük, Dončić-only en yüksek.

> ⚠️ **Önemli:** On/off farkları **betimleyicidir, nedensel değildir** — rakip kalitesi,
> birlikte oynanan diğer oyuncular ve maç bağlamını da yansıtır.

---

## 📂 Klasör Yapısı

```
basketball-lakers/
├── src/
│   └── lakers_onoff_analysis.py     # Tüm pipeline (veri→sınıflama→analiz→grafik→PDF)
├── data/
│   ├── lineups_base_2025_26.csv     # Ham beşli verisi (Base = impler)
│   ├── lineups_adv_2025_26.csv      # Ham beşli verisi (Advanced = POSS/rating)
│   ├── lineups_base_2024_25.csv     # (transfer sonrası)
│   ├── lineups_adv_2024_25.csv
│   ├── groups_2025_26.csv           # 4 senaryonun toplu metrikleri
│   └── groups_2024_25.csv
├── figures/
│   ├── fig1_offrtg.png              # Senaryo bazlı Offensive Rating
│   ├── fig2_fourfactors.png         # Four Factors karşılaştırması (2×2)
│   └── fig3_robust.png              # 2 sezon robustluk
├── report/
│   └── lakers_onoff_report.pdf      # ✅ NİHAİ TESLİMAT — 6 sayfa Japonca PDF
├── README.md
└── SOURCES.md
```

---

## ▶️ Nasıl Çalıştırılır

```bash
# Portfolyo kökünden:
.venv\Scripts\python.exe basketball-lakers\src\lakers_onoff_analysis.py
```

`nba_api` bağımlılığı portfolyo venv'inde kurulu. `src/lakers_onoff_analysis.py` içindeki
`SEASON`, `ROBUST_SEASON`, `ROBUST_DATE_FROM` sabitleri değiştirilebilir. Kod stats.nba.com
istekleri için 3 kez otomatik yeniden dener.

---

## 🔬 Metodoloji (özet)

1. **Veri:** stats.nba.com beşli (5'li lineup) tablosu (`nba_api` → `leaguedashlineups`),
   Base (impler) + Advanced (POSS, rating, OREB%, pace). Lig ortalaması için
   `leaguedashteamstats`.
2. **Sınıflama:** Her beşli, `GROUP_ID`'sinde LeBron (2544) ve/veya Dončić (1629029)
   içerip içermediğine göre 4 senaryoya ayrılır.
3. **Toplama:** Her senaryoda sayı/possession/şut implerini topla; Offensive Rating =
   100 × sayı / possession. Four Factors implerden kesin hesaplanır (eFG%, TOV%, FTr;
   OREB% ve pace possession-ağırlıklı).
4. **Karşılaştırma & robustluk:** 4 senaryo kıyaslanır; aynı çerçeve 2024-25 transfer
   sonrasına uygulanarak desenin tekrarlanabilirliği kontrol edilir.

## ⚠️ Sınırlamalar

- **On/off betimleyicidir, nedensel değildir** (rakip/diğer oyuncular/bağlam etkisi).
- Sadece hücum; savunmayı içeren Net Rating dahil değil.
- 2024-25 transfer sonrası örneklem küçük (özellikle "sadece LeBron" ~610 possession).

## 🚀 Olası Geliştirmeler

- Net Rating (savunma dahil), clutch (son dakikalar) ayrımı.
- Rakip kalitesine göre düzeltme (RAPM / adjusted plus-minus benzeri).
- Pick & roll gibi oyun tiplerine ve bireysel beşlilere derinlemesine iniş.

---
*Spor Analitiği Portfolyosu · Lakers On/Off modülü · Veri: stats.nba.com*
