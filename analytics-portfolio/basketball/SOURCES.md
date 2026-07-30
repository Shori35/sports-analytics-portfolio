# Veri Kaynakları ve Referanslar — Basketball Modülü

## Birincil Veri Kaynağı
- **stats.nba.com** — NBA'in resmi istatistik sitesi. "Player Shot Locations"
  liderlik tablosu, her oyuncunun şutlarını NBA'in resmi bölge tanımlarına göre
  (Restricted Area, In The Paint (Non-RA), Mid-Range, Left/Right Corner 3,
  Above the Break 3) FGM/FGA olarak verir.
  - https://www.nba.com/stats/players/shots-general

## Veri Erişim Aracı
- **nba_api** (açık kaynak Python kütüphanesi) — stats.nba.com uç noktalarını sarmalar.
  - https://github.com/swar/nba_api
  - Kullanılan uç nokta:
    - `leaguedashplayershotlocations.LeagueDashPlayerShotLocations(season, per_mode_detailed="Totals")`

## Metrik Tanımları
- **eFG% (Effective Field Goal % / Efektif Saha İsabeti):** 3 sayılık isabetin fazladan
  değerini yansıtan FG verimliliği. eFG% = (FGM + 0.5 × 3PM) / FGA.
  - https://www.nba.com/stats/help/glossary (Effective Field Goal Percentage)
- **Beklenen eFG% (Expected eFG%, bu çalışmanın türetilmiş metriği):** Her bölgenin lig
  ortalaması FG%'si, oyuncunun şut dağılımına uygulanır = şut seçimi kalitesi.
- **Gap (Şut yapıcılığı):** Gerçek eFG% − Beklenen eFG%. Konum zorluğundan arındırılmış
  bitiricilik/şutörlük.

## Kavramsal Referans
- **"Mid-range verimsizdir" / Moreyball:** Modern NBA'de rim + 3 sayı vurgusu; mid-range
  şutların düşük beklenen değerine dayanan strateji.
- **Regression to the Mean / Persistence:** Tek sezonluk sapmaların bir kısmı yetenek
  (kalıcı), bir kısmı varyans (regrese olur). Bu çalışma ikisini ayırır.

## Bu Analizin Baseball ile Paralelliği
| Baseball (xwOBA) | Basketball (bu çalışma) |
|---|---|
| xwOBA (kontak kalitesinden beklenen) | Beklenen eFG% (şut konumundan beklenen) |
| wOBA (gerçek sonuç) | Gerçek eFG% |
| Gap = xwOBA − wOBA (şans) | Gap = gerçek − beklenen eFG% (şut yapıcılığı) |

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/shotlocations_2024-25.csv` | Ham bölge bazlı FGM/FGA (analiz sezonu) |
| `data/shotlocations_2025-26.csv` | Ham bölge bazlı FGM/FGA (doğrulama sezonu) |
| `data/efg_analysis_2024-25.csv` | Beklenen/gerçek eFG + gap + atış diyeti |
| `data/efg_analysis_2025-26.csv` | Aynısı, doğrulama sezonu |
| `data/validation_2024-25_vs_2025-26.csv` | Eşleşmiş doğrulama tablosu |
| `figures/*.png` | Grafikler (fig1–fig5) |
| `report/basketball_efg_report.pdf` | Nihai Japonca rapor (7 sayfa) |

> Tüm veriler **kamuya açık**tır ve kod ile birebir yeniden üretilebilir.
> Erişim tarihi: 2026-07 (2024-25 ve 2025-26 tamamlanmış sezonlar).
