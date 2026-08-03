# Veri Kaynakları ve Referanslar — NBA Player Similarity Engine

## Birincil Veri Kaynağı
- **stats.nba.com**, `nba_api` (`leaguedashplayerstats`):
  - `Base` / **Per100Possessions** → 100 poss başına PTS, AST, OREB, DREB, STL, BLK, TOV, FG3A, FTA...
  - `Advanced` / PerGame → TS_PCT, USG_PCT, AST_PCT, OREB_PCT, DREB_PCT, PACE.
  - PLAYER_ID ile birleştirilip `data/player_profiles.csv` (569 oyuncu).
- Filtre: MIN ≥ 20 ve GP ≥ 40 → 352 rotasyon oyuncusu.

## Yöntem
- **Stil parmak izi (12 özellik):** PTS, AST, OREB, DREB, STL, BLK, TOV, FG3A, FTA (per-100) +
  TS_PCT, USG_PCT, AST_PCT. StandardScaler ile z-skor.
- **Benzerlik:** `NearestNeighbors` (euclidean) → her oyuncunun en yakın 10 komşusu.
  Benzerlik skoru = `1/(1+uzaklık)` (0-1). Euclidean, "stil + seviye" birlikte yakınlığı yakalar
  (kosinüs sadece yön/şekil → uç skorerları yanlış eşleyebilir).
- **Harita:** PCA (2 bileşen) → 2D projeksiyon; KMeans (k=6) sadece görsel renklendirme için.
- **İsim eşleme:** aksan-duyarsız (unicodedata NFKD) → "Sengun"↔"Şengün".

## Önemli Sınırlar
- Benzerlik **üretim profili** yakınlığıdır; oyuncunun **kalitesini/galibiyet katkısını** ölçmez
  (benzer profil ≠ eşit değer).
- Şut konumu, savunma kalitesi, oyun bağlamı yansıtılmaz. Tek sezon, rotasyon oyuncuları.
- Özellik kümesi seçimi sonuçları değiştirir (tasarım-bağımlı); Curry gibi istatistiksel uç
  profiller için "iyi komşu" olmayabilir (gerçek bir bulgu).

## Referanslar
- nba_api: https://github.com/swar/nba_api ; scikit-learn (NearestNeighbors, PCA, KMeans).
- Benzer oyuncu/comp fikri: Basketball-Reference "Similarity Scores", FiveThirtyEight CARMELO comps.
