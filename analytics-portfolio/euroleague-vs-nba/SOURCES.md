# Veri Kaynakları ve Referanslar — NBA vs EuroLeague Modülü

## Birincil Veri Kaynakları
- **stats.nba.com** — NBA resmi istatistikleri (takım sezon toplamları + oyuncu şut
  konumları).
  - https://www.nba.com/stats
- **EuroLeague Basketball resmi feed'leri** — takım sezon istatistikleri + atış-atış
  koordinat verisi.
  - https://www.euroleaguebasketball.net/euroleague/

## Veri Erişim Araçları
- **nba_api** (açık kaynak) — https://github.com/swar/nba_api
  - `leaguedashteamstats.LeagueDashTeamStats(measure="Base")` — takım sezon toplamları
  - `leaguedashplayershotlocations.LeagueDashPlayerShotLocations` — bölge bazlı şut
- **euroleague-api** (açık kaynak) — https://github.com/giasemidis/euroleague_api
  - `team_stats.TeamStats("E").get_team_stats_single_season("traditional", 2024, statistic_mode="Accumulated")`
  - `shot_data.ShotData("E").get_game_shot_data_single_season(2024)` — atış koordinatları

## Metrik Tanımları
- **Possession (tahmin):** FGA + 0.44×FTA − OREB + TOV (Dean Oliver / standart yaklaşım).
- **Offensive Rating:** 100 possession başına sayı.
- **eFG%** = (FGM + 0.5×3PM)/FGA ; **TS%** = PTS/(2×(FGA+0.44×FTA)).
- **Pace (40dk):** possession / takım-maç × (40 / ortalama takım-maç dakikası).
- **Ort. possession süresi (sn):** (toplam maç saniyesi) / (possession).
- **Rim:** NBA = Restricted Area; EuroLeague = basket merkezinden ≤150 cm (koordinat).
- **Four Factors bileşenleri:** eFG%, TOV%, OREB%, FTr (FTA/FGA).

## Kural / Yapı Farkları (bağlam)
| Öğe | NBA | EuroLeague (FIBA) |
|---|---|---|
| Maç süresi | 48 dk (12×4) | 40 dk (10×4) |
| Şut saati | 24 sn | 24 sn (aynı) |
| 3P çizgisi | 7.24m (köşe 6.70m) | 6.75m (köşe 6.60m) |
| Zone savunma | Sınırlı (DF 3sn kuralı) | Tamamen serbest |
| Saha | 28.65m × 15.24m | 28m × 15m |

## Önemli Uyarılar (metodolojik)
- Possession **tahmindir**; mutlak OffRtg/pace resmi lig değerlerinden hafif sapabilir.
  İki lige **aynı formül** uygulandığı için karşılaştırma adildir.
- Rim/mid tanımları liglerde birebir aynı değil (yukarıda).
- Tek sezon (2024-25 Regular Season); playoff'lar hariç.

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/nba_team_totals_2024-25.csv` | NBA takım sezon toplamları |
| `data/el_team_totals_2024.csv` | EuroLeague takım sezon toplamları |
| `data/el_shots_2024.csv` | EuroLeague ham atış verisi (önbellek) |
| `figures/*.png` | Grafikler (fig1–fig3) |
| `report/euroleague_vs_nba_report.pdf` | Nihai Japonca rapor (6 sayfa) |

> Tüm veriler **kamuya açık**tır ve kod ile yeniden üretilebilir.
> Erişim tarihi: 2026-07 (2024-25 Regular Season).
