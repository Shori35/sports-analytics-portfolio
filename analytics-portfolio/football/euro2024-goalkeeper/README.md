# ⚽🧤 EURO 2024 — Goalkeeper Shot-Stopping (Goals Prevented)

Yediği gol sayısı **takım savunmasının** sonucudur, kalecinin bireysel yeteneğini ölçmez. Bu
analiz her kalecinin **karşılaştığı isabetli şutların zorluğunu (xG)** ile **gerçek yediği
golü** kıyaslayıp "ortalama bir kaleci kaç gol yerdi"ye göre **önlenen golü** (GSAA benzeri)
tahmin eder.

## 📌 Ana Bulgular
- **Turnuvanın en iyi kalecisi: Giorgi Mamardashvili (Gürcistan, +2.5 önlenen gol)** — 36
  isabetli şut (en çok) yerken beklenenden fazlasını kurtardı; Gürcistan'ın sürpriz turunun perde arkası.
- **Güçlülerin sağlamlığı da doğrulanıyor:** Maignan (Fransa +2.2), Oblak (Slovenya +1.9),
  Casteels (Belçika +1.4), Unai Simón (İspanya +1.0).
- **"Hacim" vs "kalite" ayrımı:** Çok şut yiyen ile zor şutu kurtaran farklı şeydir; sadece save%
  ilkini abartır — xG ile zorluk düzeltmesi gerçek resmi verir. (Günok/Türkiye hafif artıda: +0.2.)
- **Eksi kaleciler:** Beklenen xG'ye göre fazla gol yiyenler (dikkat: küçük örneklem + savunmanın
  yedirdiği şut kalitesi).

## 📂 Çalıştırma
```
# Veri, paylaşımlı fetch tarafından üretilir:
.venv\Scripts\python.exe football\euro2024-xt\01_fetch.py        # → ../euro2024-goalkeeper/data/keeper_shots.csv
.venv\Scripts\python.exe football\euro2024-goalkeeper\01_analyze.py   # → fig/fig1-3 + results_gk.json
.venv\Scripts\python.exe football\euro2024-goalkeeper\02_report.py    # → report/euro2024_goalkeeper_report.pdf
```

## 📊 Grafikler
1. **fig1_goals_prevented** — önlenen gol sıralaması (yeşil iyi / kırmızı kötü, save% etiketli).
2. **fig2_xg_vs_goals** — beklenen (kalibre) vs gerçek yenen gol (köşegen altı = iyi).
3. **fig3_difficulty_savepct** — şut zorluğu × save% (sağ-üst = zor şutu kurtaran gerçek iyi).

## ⚠️ Sınırlamalar
**Önemli:** Açık veride **post-shot xG (PSxG) yok**; pre-shot xG, turnuvanın isabetli şut gol
oranıyla kalibre edilerek "beklenen yenen gol" yaklaşıklandı → gerçek shot-stopping metriğinin
(PSxG−gol) vekilidir. Penaltı seansı ve in-play penaltılar hariç. Küçük örneklem (kaleci başına
≤7 maç). *Detay: SOURCES.md*
