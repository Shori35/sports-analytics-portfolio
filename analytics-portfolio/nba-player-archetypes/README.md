# 🏀 NBA 2025-26 Oyuncu Arketipleri (Kümeleme)

Oyuncuları pozisyona göre değil, **gerçek oyun stiline** göre k-means ile 6 arketipe ayıran
makine-öğrenmesi analizi (rate-tabanlı 9 metrik + PCA harita).

## 📌 6 Arketip
1. **主力スコアラー・クリエイター** (42) — Dončić, Jokić, SGA, **Şengün** (yüksek kullanım×asist).
2. **万能フォワード（ツーウェイ）** (57) — Amen Thompson, Barnes, OG Anunoby.
3. **3&Dシューター** (56) — Camara, Braun, Cameron Johnson.
4. **セカンダリー・ハンドラー** (68) — Derrick White, Bane, Trey Murphy.
5. **守備型ガード（ボールホーク）** (52) — Dyson Daniels, Mikal Bridges, Marcus Smart.
6. **リムプロテクター・ビッグ** (30) — Gobert, Wembanyama, Holmgren.

Şengün'ün skorer-kreatör kümesine düşmesi, deep-dive'daki "ball-dominant pivot" sonucunu doğrular.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-player-archetypes\01_fetch_data.py  # nba_api base+adv
.venv\Scripts\python.exe nba-player-archetypes\02_analyze.py     # StandardScaler+KMeans+PCA → fig/, json
.venv\Scripts\python.exe nba-player-archetypes\03_report.py      # → report/nba_player_archetypes_report.pdf
```

## 🔬 Yöntem
Özellikler: USG%, AST%, REB%, TS%, 3PAr, FTr, STL/36, BLK/36, PTS/36 → StandardScaler →
KMeans (k=6) → PCA (2D görselleştirme). 主力 (GP≥40, 15+ dk), 305 oyuncu.

## ⚠️ Sınırlamalar
k=6 yoruma göre seçildi (sınırdaki oyuncular çok-tipli); özellikler hücum-rate + STL/BLK
(savunma tracking yok); tek sezon; PCA 9→2 boyut projeksiyonu.

*Veri: stats.nba.com (nba_api). Detay: SOURCES.md*
