# Veri Kaynakları ve Referanslar — NPB League Style

## Birincil Veri Kaynağı
- **NPB:** `../npb-team-efficiency/data/npb_teams_2024.csv` (npb.jp'den, paylaşımlı fetch).
  Kullanılan alanlar: R, HR, SB, SH (犠打/feda bunt), SO, PA, OBP, SLG, G.
- **MLB referans:** MLB Stats API `teams/stats?season=2024&group=hitting` → lig toplamı
  (sacBunts, stolenBases, homeRuns, strikeOuts, plateAppearances, gamesPlayed). → `data/mlb_2024_ref.csv`.

## Metrik Tanımları (1 takım-maç başına)
- **犠打/maç (sac bunt):** SH/G. **HR/maç:** HR/G. **SB/maç:** SB/G. **得点/maç:** R/G.
- **三振率:** SO/PA. NPB için takım ortalaması; MLB için lig toplamı/oyun.
- Seri (Central) ve Pasifik (Pacific) ayrı ortalandı.

## Önemli Sınırlar
- Lig-toplamı karşılaştırması: saha boyutları, top canlılığı, DH kuralı (Pasifik'te var, Seri'de
  2024 itibarıyla yok), sezon uzunluğu (NPB 143 vs MLB 162) tam normalize edilemez → per-game ile
  hafifletildi ama mutlak seviyeler etkilenebilir.
- Tek sezon (2024). Betimleyici karşılaştırma.

## Referanslar
- npb.jp resmi istatistikleri; MLB Stats API (https://statsapi.mlb.com/). Small-ball / DH tartışması.
