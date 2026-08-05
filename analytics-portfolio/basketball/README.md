# 🏀 Basketball Analizi (v2) — NBA Şut Verimliliği (Beklenen vs. Gerçek eFG%) + Çok-Sezon Kalıcılık

Spor analitiği portfolyosunun **basketball modülü**. Gerçek NBA verisiyle
(stats.nba.com / nba_api), tamamen tekrar üretilebilir bir şut-verimliliği analizi +
otomatik üretilen **7 sayfalık Japonca PDF rapor**.

> **Konu:** Bir oyuncunun şutlarının **konumundan** beklenen eFG% (= lig ortalaması bir
> şutörün o şut dağılımıyla yakalayacağı verim = **şut seçimi kalitesi**) ile **gerçek**
> eFG%'sini karşılaştırmak. Aradaki fark (**gap = gerçek − beklenen**) konum zorluğundan
> arındırılmış **şut yapıcılığı (finishing/shot-making) yeteneğini** ölçer.
> Bu, baseball modülündeki **xwOBA ↔ wOBA** temasının basketbol karşılığıdır.

---

## 📌 Ana Bulgular (2024-25, FGA≥300: 276 oyuncu)

- **En iyi şut yapıcı:** **Jarrett Allen** (gap **+11.5** puan; gerçek 70.6% vs beklenen 59.1%) —
  konumunun çok üzerinde bir bitiricilik. Ardından **Kevin Durant** (+10.4), **Nikola Jokić** (+10.2).
- **En düşük:** genç/kenar oyuncular (iyi konumdan atıp bitiremeyenler; ör. Tidjane Salaün −13.5).
- **Şut seçimi kalitesi (beklenen eFG%)**, rim + 3P oranı yüksek / mid-range düşük "modern"
  şut dağılımına sahip oyuncularda daha yüksek → **"mid-range verimsizdir"** tezini nicel olarak doğrular.
- Atış diyeti sütunu net karakterler çiziyor: Gafford %79 rim / %0 üçlük (rim runner),
  Sam Hauser %84 üçlük (shooter), Seth Curry %53 üçlük.

### ✅ 2025-26 Out-of-Sample Doğrulama (iki sezonda da FGA≥300: 207 oyuncu)
- **Şut yapıcılığı kalıcılığı:** gap 2024-25 ↔ gap 2025-26 korelasyonu **r = 0.57**
  (95%CI [0.48, 0.65], bootstrap → **anlamlı**) → gap'in **gerçek bir yetenek bileşeni** var.
- **Şut seçimi kalıcılığı:** beklenen eFG% korelasyonu **r = 0.85** → "nereden attığın" neredeyse
  sabit bir stil tercihi.
- **Kısmi regresyon:** yüksek-gap grubu 2025-26'da +4.87 → **+2.96'ya** geriledi; düşük grup
  −4.14 → **−1.99'a** yükseldi (sıra korunur, merkeze doğru büzülür).

### 🆕 v2: Çok-Sezonlu Kalıcılık (2021-22 → 2025-26, 834 sezon-çifti)
Tek sezon-çifti şansa açık olabilir. **5 sezonun tüm ardışık çiftlerini havuzladım** (her sezon
ek çekilerek):
- **Şut-yapıcılık kalıcı bir beceri:** havuzlanmış persistence **r = 0.58** [0.53, 0.63] (anlamlı);
  gap'in **~%57'si** ertesi yıl da korunuyor (eğim 0.57).
- **4 sezon-çiftinin hepsinde aynı** (r 0.57–0.59) → tek yılın tesadüfü değil.
- **Cross-sport içgörü (güçlendi):** Baseball'da "gap" büyük ölçüde şanstı ve **~%78 geri döner**;
  basketbolda şut-yapıcılığın **~%57'si kalıcı yetenektir**. İki spor arasındaki bu fark artık
  her ikisinde de çok-sezon + bootstrap CI ile **istatistiksel olarak** gösteriliyor.

> Not: Rakamlar koddan otomatik gelir; sezon/filtre değişince güncellenir.

---

## 📂 Klasör Yapısı

```
basketball/
├── src/
│   └── basketball_efg_analysis.py   # Tüm pipeline (veri→analiz→grafik→PDF)
├── data/                            # Çekilen HAM veri (CSV, tekrar üretilebilir)
│   ├── shotlocations_2024-25.csv    #   Ham bölge bazlı FGM/FGA (analiz sezonu)
│   ├── shotlocations_2025-26.csv    #   Ham bölge bazlı FGM/FGA (doğrulama)
│   ├── efg_analysis_2024-25.csv     #   Beklenen/gerçek eFG + gap + atış diyeti
│   ├── efg_analysis_2025-26.csv
│   └── validation_2024-25_vs_2025-26.csv
├── figures/                         # 5 grafik (PNG)
│   ├── fig1_scatter.png             #   Beklenen vs gerçek eFG%
│   ├── fig2_hist.png                #   Gap dağılımı
│   ├── fig3_bars.png                #   En iyi/en kötü şut yapıcılar
│   ├── fig4_selection.png           #   Atış diyeti vs şut seçimi kalitesi
│   ├── fig5_validation.png          #   2025-26 out-of-sample doğrulama
│   └── fig6_multiseason.png         #   🆕 2021-26 çok-sezon kalıcılık (r+CI)
├── report/
│   └── basketball_efg_report.pdf    # ✅ NİHAİ TESLİMAT — 7 sayfa Japonca PDF
├── README.md
└── SOURCES.md
```

---

## ▶️ Nasıl Çalıştırılır

```bash
# Portfolyo kökünden:
.venv\Scripts\python.exe basketball\src\basketball_efg_analysis.py
```

`nba_api` bağımlılığı portfolyo venv'inde kurulu (`requirements.txt`).
Farklı sezon için `src/basketball_efg_analysis.py` içindeki `ANALYSIS_SEASON` /
`VALID_SEASON` sabitlerini değiştirin. Çalıştırınca `data/`, `figures/`, `report/`
yeniden üretilir.

> stats.nba.com bazen istekleri yavaşlatır/reddeder; kod 3 kez otomatik yeniden dener.

---

## 🔬 Metodoloji (özet)

1. **Veri:** stats.nba.com "Player Shot Locations" tablosu (`nba_api` →
   `leaguedashplayershotlocations`), 6 bölge (rim / paint / mid-range / 2×corner 3 /
   above-break 3), her biri için FGM/FGA.
2. **Lig bölge oranları:** her bölge için lig geneli FG% (deneme-ağırlıklı).
3. **Beklenen eFG%** = Σ(bölge FGA × lig bölge FG% × ağırlık) / toplam FGA (ağırlık: 2P=1.0, 3P=1.5).
   **Gerçek eFG%** = Σ(bölge FGM × ağırlık) / toplam FGA. **Gap** = gerçek − beklenen.
4. Gap'e göre sıralama; en iyi/en kötü şut yapıcılar.
5. 2024-25 gap ile 2025-26 gap'i eşleştirip kalıcılık/regresyon testi.

## ⚠️ Sınırlamalar

- Bölge bazlı özet — aynı bölge içi mesafe ve savunma yoğunluğu dikkate alınmaz.
- Beklenen eFG% lig ortalaması bazlı; asist/kendi yaratma ayrımı yapmaz.
- Serbest atışlar dahil değil (gerçek TS%'den farklı).

## 🚀 Olası Geliştirmeler

- ✅ **(v2'de yapıldı)** Çok-sezon (2021-26) kalıcılık + bootstrap CI ile şut-yapıcılığın
  yetenek bileşenini nicelleştirme (%57 korunuyor, r=0.58).
- Tracking verisiyle (savunmacı mesafesi) "gerçek beklenen değeri" inceltmek.
- Oyuncu gelişim eğrilerine (yaşa göre gap) uygulamak.

---
*Spor Analitiği Portfolyosu · Basketball modülü · Veri: stats.nba.com (NBA resmi istatistik)*
