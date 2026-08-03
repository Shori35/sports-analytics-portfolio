# Kaynaklar — NBA 2025-26 Oyuncu Arketipleri

## Veri Kaynağı
- **stats.nba.com** (`nba_api`): `leaguedashplayerstats` Base + Advanced (PerGame), 2025-26.

## Yöntem
- Örneklem: 主力 (GP≥40 & MIN≥15), 305 oyuncu.
- Özellikler (rate-tabanlı): USG%, AST%, REB%, TS% (Advanced) + 3PAr=FG3A/FGA,
  FTr=FTA/FGA, STL/36, BLK/36, PTS/36 (Base'den).
- Pipeline: `StandardScaler` → `KMeans(k=6, random_state=7)` → `PCA(2)` (scikit-learn).
- Arketip isimleri: küme merkez z-skorlarına göre sıralı kurallarla atandı.

## Arketipler (isim: n)
主力スコアラー・クリエイター 42 / 万能フォワード 57 / 3&Dシューター 56 /
セカンダリー・ハンドラー 68 / 守備型ガード 52 / リムプロテクター・ビッグ 30.

## Üretilen Dosyalar
`data/league_base.csv`, `league_adv.csv`, `results_arch.json`; `fig/fig1-3_*.png`
(PCA harita / profil heatmap / boyutlar); `report/nba_player_archetypes_report.pdf`.

## Sınırlamalar
k=6 yoruma göre; sınır oyuncuları çok-tipli; özellikler hücum-rate + STL/BLK (savunma detayı yok);
tek sezon; PCA 2D projeksiyon.

> Erişim 2026-08. Atıf: **NBA / stats.nba.com**. Yöntem: scikit-learn (KMeans/PCA).
