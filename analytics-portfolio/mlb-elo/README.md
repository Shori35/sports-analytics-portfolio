# ⚾ MLB Elo Power Ratings (2025)

Elo (satrançtan gelen) sistem: her maçta rakibin gücünü hesaba katıp galibiyet/mağlubiyete göre
puan aktarır. Bu analiz 2025 MLB'nin **tüm maçlarını kronolojik** işleyip her takımın **Elo (öz
gücü)** reytingini kurar; ev-sahibi düzeltmesi + sayı farkı (fark büyükse büyük hareket) içerir,
sezon-içi gidişat + final sıralama + **tahmin doğrulaması** ile birlikte. (Yeni teknik: reyting/güç modeli.)

## 📌 Ana Bulgular
- **Final zirve:** Brewers (Elo 1564), Yankees (1559), Phillies (1554). En dip: Rockies (1355).
- **Geçerlilik:** final Elo ↔ gerçek galibiyet oranı **r=0.95** → Elo öz gücü iyi yakalıyor.
- **Tahmin ev-sahibi baseline'ı geçiyor:** Elo isabet %55.5 > ev-sahibi %54.3 (Brier 0.245).
  Beyzbolda tek maç yüksek varyanslı (güçlü takım bile %40 kaybeder) → mutlak isabet düşük ama
  Elo'nun sistematik avantajı net.
- **Gidişat hikaye anlatır:** Brewers'ın ikinci-yarı yükselişi, Rockies'in tüm sezon çöküşü tek çizgide.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-elo\01_fetch.py     # MLB Stats API 2025 maç sonuçları
.venv\Scripts\python.exe mlb-elo\02_analyze.py   # Elo kur + doğrula → fig/fig1-4 + results
.venv\Scripts\python.exe mlb-elo\03_report.py    # → report/mlb_elo_report.pdf
```

## 📊 Grafikler
1. **fig1_trajectories** — 5 takımın sezon-içi Elo gidişatı.
2. **fig2_ranking** — final Elo güç sıralaması (30 takım).
3. **fig3_accuracy** — Elo tahmin isabeti vs coin-flip / ev-sahibi baseline.
4. **fig4_elo_vs_wins** — final Elo vs gerçek galibiyet oranı (geçerlilik).

## ⚠️ Sınırlamalar
Elo hiperparametreleri (K=4, HFA=24, sayı-farkı çarpanı) basit/optimize edilmemiş; başlangıç
atıcısı/sakatlık/seyahat yok. 1500 başlangıç → sezon başı gürültülü. Beyzbolda tek-maç tahmininin
tavanı düşüktür. Tek sezon. *Detay: SOURCES.md*
