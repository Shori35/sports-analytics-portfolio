# 🏀🌍 NBA vs EuroLeague — Stil Karşılaştırması

Spor analitiği portfolyosunun **karşılaştırmalı basketbol modülü**. İki ligin gerçek
açık verisiyle (stats.nba.com + EuroLeague resmi API), oynanış felsefelerinin farkını
niceleyen, tamamen tekrar üretilebilir bir analiz + otomatik **6 sayfalık Japonca PDF**.

> **Konu:** NBA ve EuroLeague'in **tempo (şut saati kullanımı) · atış seçimi · verimlilik
> · fiziksellik/savunma** açısından farkları. İki lig aynı 24 saniyelik şut saatini
> kullansa da oyun felsefeleri belirgin biçimde ayrışıyor.

---

## 📌 Ana Bulgular (2024-25 Regular Season)

| Metrik | NBA | EuroLeague | Fark |
|---|---|---|---|
| Tempo (poss/40dk) | 84.5 | 72.4 | −12.1 |
| **Ort. possession süresi (sn)** | **14.2** | **16.6** | **+2.4** |
| Attack Rtg (100 poss) | 111.6 | 115.4 | +3.8 |
| eFG% | 54.3 | 55.0 | +0.7 |
| TS% | 57.6 | 58.9 | +1.3 |
| 3P deneme oranı % | 42.1 | 41.3 | −0.8 |
| Rim / Mid / 3P atış % | 28 / 30 / 42 | 23 / 35 / 41 | — |
| Turnover % | 14.0 | 16.9 | +2.9 |
| Ofansif ribaund % | 25.2 | 31.8 | +6.6 |
| Serbest atış oranı | 0.24 | 0.30 | +0.06 |

**Öykü:**
- **Tempo & şut saati:** NBA hızlı (possession ~14.2s), EuroLeague deliberate (~16.6s) —
  **şut saatini daha çok kullanıyor**, hafta içi hücumu daha çok set üzerinden.
- **Atış seçimi:** 3P oranı **neredeyse eşit** (~42% vs ~41%) — "sadece NBA 3 atar" çağı
  bitti. Fark 2'liklerin içinde: **NBA daha çok rim** (28% vs 23%), **EuroLeague daha çok
  mid-range** (35% vs 30%). NBA'in atletik rim-atağı vs EuroLeague'in spacing+skill'i.
- **Verimlilik:** EuroLeague şut verimi biraz daha yüksek (eFG% 55 vs 54) — kısa 3P
  çizgisi (6.75m vs 7.24m) ve set hücum kalitesi.
- **Fizik/savunma:** EuroLeague belirgin şekilde daha fazla **ofansif ribaund** (%32 vs
  %25), **top kaybı** (%17 vs %14) ve **serbest atış** — zone savunmanın serbest olduğu,
  temaslı, ağır bir oyun.

> ⚠️ Possession standart tahmin formülüyle hesaplanır; mutlak değerler resmi lig
> rakamlarından hafif sapabilir, ama **iki lige de aynı yöntem** uygulandığı için
> karşılaştırma adildir. Rim/mid tanımları liglerde birebir aynı değil (NBA=Restricted
> Area, EL=basketten 150cm içi).

---

## 📂 Klasör Yapısı

```
euroleague-vs-nba/
├── src/
│   └── euroleague_vs_nba_analysis.py   # Tüm pipeline (veri→metrik→grafik→PDF)
├── data/
│   ├── nba_team_totals_2024-25.csv     # NBA takım sezon toplamları
│   ├── el_team_totals_2024.csv         # EuroLeague takım sezon toplamları
│   └── el_shots_2024.csv               # EuroLeague ham atış verisi (önbellek)
├── figures/
│   ├── fig1_tempo.png                  # Tempo & possession süresi
│   ├── fig2_shots.png                  # Atış seçimi (rim/mid/3 + 3PA oranı)
│   └── fig3_efficiency.png             # Verimlilik & fiziksellik (6 metrik)
├── report/
│   └── euroleague_vs_nba_report.pdf    # ✅ NİHAİ TESLİMAT — 6 sayfa Japonca PDF
├── README.md
└── SOURCES.md
```

---

## ▶️ Nasıl Çalıştırılır

```bash
# Portfolyo kökünden:
.venv\Scripts\python.exe euroleague-vs-nba\src\euroleague_vs_nba_analysis.py
```

`nba_api` ve `euroleague-api` bağımlılıkları portfolyo venv'inde kurulu.
**İlk çalıştırmada** EuroLeague atış verisi maç-maç çekildiği için birkaç dakika sürer
ve `data/el_shots_2024.csv` olarak önbelleğe alınır; sonraki çalıştırmalar anında biter.
Çekirdek metrikler (`team_stats` / `leaguedashteamstats`) tek çağrıda gelir, hızlıdır.

---

## 🔬 Metodoloji (özet)

1. **Veri:** NBA → nba_api (`leaguedashteamstats` sezon toplamları,
   `leaguedashplayershotlocations` bölge dağılımı). EuroLeague → euroleague_api
   (`team_stats` sezon toplamları, `shot_data` atış koordinatları).
2. **Normalizasyon:** Maç süresi farkı (48 vs 40 dk) ve tempo farkı için verimlilik
   **100 possession başına**, tempo **gerçek dakikadan 40'a normalize**. Possession =
   FGA + 0.44×FTA − OREB + TOV. Possession süresi = toplam maç saniyesi / possession.
3. **Atış dağılımı:** NBA bölgelerden (Restricted Area / paint / mid / 3), EuroLeague
   koordinatlardan (2P/3P + basketten 150cm içi = rim).
4. **Karşılaştırma:** Aynı yöntem iki lige uygulanıp yan yana kıyaslanır; kural/yapı
   farkları (süre, 3P çizgisi, zone savunma) bağlam olarak sunulur.

## ⚠️ Sınırlamalar

- Possession tahmini standart formülle; mutlak OffRtg resmi değerlerden hafif sapabilir.
- Rim/mid tanımı liglerde birebir aynı değil (yukarıda belirtildi).
- Tek sezon; çok yıllı trend (özellikle EuroLeague'in 3P artışı) ayrı çalışma olabilir.

## 🚀 Olası Geliştirmeler

- Çok yıllı trend: EuroLeague ve NBA'de 3P oranının zamanla yakınsaması.
- Oyuncu-akış tipi (transition vs half-court) ve şut saati dilimi bazında derinlik.
- Savunma için opponent-adjusted metrikler.

---
*Spor Analitiği Portfolyosu · NBA vs EuroLeague modülü · Veri: stats.nba.com + EuroLeague API*
