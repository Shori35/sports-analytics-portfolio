# 🏀 NBA Player Similarity Engine (kNN + PCA)

Scouting'in klasik sorusu: **"Bu oyuncuya benzeyen kim?"** Bu araç her rotasyon oyuncusunu
**100 possession başına üretim + advanced oranlar** (sayı, asist, ribaund, savunma, 3P/FT
frekansı, TS%, USG%, AST%) ile 12-boyutlu bir "stil parmak izi"ne dönüştürür; standartlaştırıp
**en yakın komşu (kNN)** ile benzer oyuncuları, **PCA** ile genel haritayı çıkarır. (Yeni teknik:
benzerlik/tavsiye + boyut indirgeme.)

## 📌 Ana Bulgular (örnek)
- **Jokić →** LeBron, Dončić, Harden, Cunningham → yüksek-USG playmaker (guard gibi üreten big/forward).
- **Şengün →** **Adebayo**, Barnes, Valančiūnas, Avdija → pas dağıtan big; en yakın komşu Adebayo,
  rol tanımını doğruluyor.
- **SGA →** Dončić, Brunson, Wagner, Lillard, Mitchell → yüksek-USG skorer guard.
- **Stil haritası:** PCA'nın iki ekseni kabaca "kullanım/üretim (PC1)" ve "big⇔guard (PC2)";
  playmaker-big / skorer-guard / shooter / rim-protector doğal olarak ayrışıyor.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-similarity\01_fetch.py     # per-100 + advanced profiller (nba_api)
.venv\Scripts\python.exe nba-similarity\02_analyze.py   # kNN + PCA → fig/fig1-3 + results
.venv\Scripts\python.exe nba-similarity\03_report.py    # → report/nba_similarity_report.pdf
```

## 📊 Grafikler
1. **fig1_pca_map** — stil haritası (PCA 2D, 6 stil kümesi renkli, yıldızlar etiketli).
2. **fig2_comps** — 3 oyuncu için en benzer 8 (benzerlik skoru).
3. **fig3_radar** — sorgu oyuncusu vs en yakın komşu (standartlaştırılmış profil).

## ⚠️ Sınırlamalar
Benzerlik **stil (üretim profili)** yakınlığıdır; kalite/galibiyet katkısı değil (benzer olan
daha iyi olmayabilir). Şut konumu/savunma kalitesi/bağlam yok. Tek sezon, rotasyon oyuncuları.
Özellik seçimi sonucu etkiler (tasarım-bağımlı). Curry gibi uç profiller iyi eşleşmeyebilir.
*Detay: SOURCES.md*
