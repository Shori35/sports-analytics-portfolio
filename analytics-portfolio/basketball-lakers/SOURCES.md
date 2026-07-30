# Veri Kaynakları ve Referanslar — Lakers On/Off Modülü

## Birincil Veri Kaynağı
- **stats.nba.com** — NBA resmi istatistikleri. Beşli (5-man lineup) bazlı takım
  istatistikleri: her beşli için dakika, possession, offensive/defensive rating,
  Four Factors bileşenleri ve ham şut implerini verir.
  - https://www.nba.com/stats/lineups/advanced

## Veri Erişim Aracı
- **nba_api** (açık kaynak Python) — stats.nba.com uç noktalarını sarmalar.
  - https://github.com/swar/nba_api
  - Kullanılan uç noktalar:
    - `leaguedashlineups.LeagueDashLineups(team_id_nullable=1610612747, group_quantity=5,
      measure_type_detailed_defense="Base" / "Advanced", date_from_nullable=...)`
    - `leaguedashteamstats.LeagueDashTeamStats(measure_type="Advanced")` — lig ortalaması

## Kimlikler
- Los Angeles Lakers team_id: **1610612747**
- LeBron James player_id: **2544**
- Luka Dončić player_id: **1629029**
- Dončić'in Lakers'taki ilk maçı (transfer sonrası başlangıç): **2025-02-10**

## Metrik Tanımları
- **Offensive Rating:** 100 possession başına atılan sayı. Pace'ten bağımsız hücum
  verimliliği standardı.
  - https://www.nba.com/stats/help/glossary
- **Four Factors (Dean Oliver):** Kazanmayı açıklayan 4 faktör:
  - **eFG%** = (FGM + 0.5×3PM) / FGA
  - **TOV%** = TOV / (FGA + 0.44×FTA + TOV)
  - **OREB%** = ofansif ribaund yüzdesi (possession-ağırlıklı)
  - **FTr** = FTA / FGA (serbest atış üretimi)
  - Ref: Dean Oliver, *Basketball on Paper* (2004).
- **On/Off:** Bir oyuncunun sahada olduğu vs olmadığı zamanların takım istatistikleri.

## Önemli Uyarı (metodolojik)
On/Off ve lineup farkları **betimleyicidir, nedensel değildir**: rakip kalitesi,
birlikte sahada olan diğer oyuncular, garbage time ve rotasyon kalıpları gibi
karıştırıcı (confounding) etkenleri de yansıtır. Nedensel yorum için RAPM / adjusted
plus-minus gibi düzeltilmiş yöntemler gerekir.

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/lineups_base_*.csv` | Ham beşli verisi (impler) |
| `data/lineups_adv_*.csv` | Ham beşli verisi (POSS/rating/Four Factors) |
| `data/groups_*.csv` | 4 senaryonun toplu metrikleri |
| `figures/*.png` | Grafikler (fig1–fig3) |
| `report/lakers_onoff_report.pdf` | Nihai Japonca rapor (6 sayfa) |

> Tüm veriler **kamuya açık**tır ve kod ile birebir yeniden üretilebilir.
> Erişim tarihi: 2026-07 (2025-26 tam sezon; 2024-25 transfer sonrası).
