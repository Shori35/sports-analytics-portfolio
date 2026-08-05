# 🏀 NBA 2025-26 Oyuncu Arketipleri (v2 — Küme Geçerliliği)

Oyuncuları pozisyona göre değil, **gerçek oyun stiline** göre k-means ile 6 arketipe ayıran
makine-öğrenmesi analizi (rate-tabanlı 9 metrik + PCA harita).

### 🆕 v2 güçlendirmesi — kümeleme gerçekten anlamlı mı?
k-means'te "kaç küme?" ve "kümeler gerçek mi?" soruları çoğu portföyde atlanır. İki testle doğruladım:
- **Silhouette (k=2..10):** en iyi k=3 (0.24); seçtiğimiz K=6 (0.17) daha granüler ama
  **yorumlanabilirlik için** bilinçli bir tercih.
- **Bootstrap kararlılık (200 tekrar, ortalama max-Jaccard):** **6 arketibin hepsi ≥0.60 (kararlı)**;
  en net **Rim-protector 0.84** ve **Scorer 0.81**, en bulanık combo tip (Secondary handler) 0.60.
  Genel ARI=0.61 → sınıflandırma tesadüf değil, **tekrarlanabilir**.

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

## 📊 Grafikler
1. **fig1_map** — PCA arketip haritası. 2. **fig2_profiles** — standart profil ısı haritası.
3. **fig3_sizes** — arketip başına oyuncu sayısı. 4. **fig4_validity** 🆕 — silhouette-vs-k + bootstrap kararlılık.

## ⚠️ Sınırlamalar
k=6 yoruma göre seçildi (silhouette k=3'ü tercih ediyor; v2'de bootstrap kararlılık + ARI ile
geçerlilik gösterildi); özellikler hücum-rate + STL/BLK (savunma tracking yok); tek sezon; PCA 9→2.

*Veri: stats.nba.com (nba_api). Detay: SOURCES.md*
