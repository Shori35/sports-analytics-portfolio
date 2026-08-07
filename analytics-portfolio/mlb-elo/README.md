# ⚾ MLB Elo Power Ratings (v2 — Kalibrasyon & Adil Skorlama, 2025)

Elo sistemi: her maçta rakibin gücünü hesaba katıp sonuca göre puan aktarır. 2025 MLB'nin **tüm
maçlarını kronolojik** işleyip her takımın **Elo** reytingini kurar (ev-sahibi + sayı-farkı düzeltmeli).

### 🆕 v2 güçlendirmesi — tahmin modelini düzgün değerlendir
Sadece "isabet %" değil, bir data-analyst'in model değerlendirmesinde beklediği araçlar:
- **Bootstrap %95 CI:** Elo isabeti %55.5 [53.5, 57.5]; ev-baseline'a **üstünlük +1.2pt ama
  p=0.13 → anlamlı değil**. Beyzbolda tek-maç tahmini tavana yakın; bunu dürüstçe gösteriyoruz.
- **Brier Skill Score / log-loss:** BSS +0.014, Brier 0.245 < baseline 0.248 → olasılık kalitesi
  ancak kıl payı üstün.
- **Kalibrasyon eğrisi:** tahmin edilen ev-galibiyet olasılığı (onlu bin) ↔ gerçek oran ~köşegende
  → model **iyi kalibre** (olasılık olarak güvenilir, tekil-maç ayrımı sınırlı olsa da).

## 📌 Ana Bulgular
- **Final zirve:** Brewers (1564), Yankees (1559), Phillies (1554); en dip Rockies (1355).
- **Geçerlilik:** final Elo ↔ gerçek galibiyet oranı **r=0.95** (öz gücü iyi yakalıyor).
- **Tahmin (dürüst):** Elo %55.5 vs ev-baseline %54.3 → üstünlük **anlamlı değil** (p=0.13, BSS +0.014);
  ama olasılıklar iyi kalibre. "Sistematik avantaj çok küçük" demek, dürüst model değerlendirmesidir.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-elo\01_fetch.py     # MLB Stats API 2025 maç sonuçları
.venv\Scripts\python.exe mlb-elo\02_analyze.py   # Elo kur + doğrula → fig/fig1-4 + results
.venv\Scripts\python.exe mlb-elo\03_report.py    # → report/mlb_elo_report.pdf
```

## 📊 Grafikler
1. **fig1_trajectories** — 5 takımın sezon-içi Elo gidişatı.
2. **fig2_ranking** — final Elo güç sıralaması (30 takım).
3. **fig3_accuracy** — Elo isabeti vs coin-flip / ev-baseline **+ bootstrap %95 CI**.
4. **fig4_elo_vs_wins** — final Elo vs gerçek galibiyet oranı (geçerlilik).
5. **fig5_calibration** 🆕 — kalibrasyon eğrisi (tahmin olasılığı vs gerçek oran).

## ⚠️ Sınırlamalar
Elo hiperparametreleri (K=4, HFA=24) basit/optimize edilmemiş; başlangıç atıcısı/sakatlık yok.
Beyzbolda tek-maç tahmininin tavanı düşük — **bu analizde de ev-baseline'a anlamlı üstünlük
gösterilemedi** (dürüst bulgu). Değerlendirme online/prequential + bootstrap CI + adil skorlama.
Tek sezon. *Detay: SOURCES.md*
