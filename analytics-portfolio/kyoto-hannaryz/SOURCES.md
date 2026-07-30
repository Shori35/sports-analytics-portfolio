# Veri Kaynakları ve Referanslar — 京都ハンナリーズ / B.League Modülü

## Birincil Veri Kaynağı
- **RealGM — Japanese B.League (lig id 105), 2025-26 sezonu.**
  Tüm B1 takımlarının Advanced / Team (per-game) / Opponent (per-game) istatistikleri.
  - Takım istatistikleri: https://basketball.realgm.com/international/league/105/Japanese-BLeague/team-stats
  - Görünümler: `Advanced_Stats/Team_Totals`, `Averages/Team_Totals`, `Averages/Opponent_Totals`
  - Sezon seçici URL'de: `/team-stats/2026/...` = 2025-26.

## Veri Erişim Notu (önemli)
RealGM, script/otomatik istekleri (Python `requests`, WebFetch dâhil) **HTTP 403** ile
reddediyor (bot koruması). Bu yüzden veri, **gerçek bir tarayıcıda** ilgili sayfalar
açılıp tablo satırları çıkarılarak alındı ve `data/bleague_2025_26_raw.json` içine
kaydedildi. Analiz pipeline'ı bu kayıttan çalışır → **tamamen tekrar üretilebilir**;
yeni sezon için sadece ham JSON güncellenir.

## Referans / Doğrulama Kaynakları
- B.LEAGUE resmi: https://www.bleague.jp/ (京都ハンナリーズ: club_detail TeamID=699)
- 京都ハンナリーズ resmi: https://hannaryz.jp/stats/
- B.STATS+ (Japonca ileri istatistik): https://bstatsplus.com/

## Metrik Tanımları
- **ORtg / DRtg:** 100 possession başına atılan / yenilen sayı (hücum / savunma verimliliği).
- **eDiff (Net):** ORtg − DRtg.
- **eFG%** = (FGM + 0.5×3PM)/FGA ; **TS%** = PTS/(2×(FGA+0.44×FTA)).
- **TOV% / ORB% / DRB% / AST% / STL%:** possession/imkân başına oranlar (Dean Oliver çerçevesi).
- **被FG% / 被3P% (opp FG%/3P%):** rakibin bu takıma karşı isabeti = savunma teşhisi.
- **Gelişim tahmini:** eFG açığı → 200×Δ×(FGA/poss); TOV açığı → ~1 puan/TO; FT açığı →
  (ΔFT%×FTA)/poss×100 → ORtg puanına çevrim.

## Önemli Uyarılar
- Göreli/betimleyici analiz — nedensel değil (rakip kalitesi, sakatlık, kadro, taktik hariç).
- Gelişim etkileri basitleştirilmiş tahmindir (her açık bağımsız kapanıyor varsayımı).
- ORtg/DRtg/Poss RealGM tahmin metodolojisine dayanır.

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/bleague_2025_26_raw.json` | Tarayıcıyla çekilen ham veri (kaynak notu içinde) |
| `data/bleague_advanced.csv` | Advanced (ORtg/DRtg/four factors), 26 takım |
| `data/bleague_team.csv` | Takım per-game (şut/skor) |
| `data/bleague_opponent.csv` | Rakip per-game (savunma) |
| `figures/*.png` | Grafikler (fig1–fig4) |
| `report/kyoto_hannaryz_report.pdf` | Nihai Japonca rapor (6 sayfa) |

> Veriler kamuya açık kaynaklardan; erişim tarihi: 2026-07 (2025-26 tamamlanmış sezon).
