# ⚾🎲 2025 MLB Playoff Monte Carlo Simulation

Kısa serili postseason'da "en güçlü = şampiyon" değildir. Bu analiz her takımın **Elo (öz güç)**
reytingi + **gerçek bracket/seed** ile Wild Card'dan World Series'e tüm serileri **Monte Carlo
(20,000 kez)** simüle eder; her takımın raunt-raunt ilerleme ve şampiyonluk olasılığını verir.
(Yeni teknik: simülasyon.)

## 📌 Ana Bulgular
- **Favori Brewers (%19.8)** — en iyi rekor + bye + en yüksek Elo. Yine de ~5'te 1.
- Ardından **Phillies (%15.6)**, **Blue Jays (%13.5)**, Mariners (%11.4).
- **Kısa seri belirsizliği:** en güçlü takım bile ~%20 ile sınırlı → postseason'da "güç"ten çok
  "şans" ağır basar; alt seed'lerin de ciddi şansı var.
- **Bye'ın değeri:** 1-2 seed'ler ilk turu atlar (DS'e %100 ulaşır) → ilerleme haritasında net avantaj.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-playoff-sim\01_fetch.py     # MLB Stats API playoff seed'leri
.venv\Scripts\python.exe mlb-playoff-sim\02_analyze.py   # Elo (../mlb-elo) + 20k simülasyon → fig/fig1-3
.venv\Scripts\python.exe mlb-playoff-sim\03_report.py    # → report/mlb_playoff_sim_report.pdf
```
> Elo, `../mlb-elo/data/games_2025.csv` game log'undan yeniden hesaplanır.

## 📊 Grafikler
1. **fig1_champ_odds** — WS şampiyonluk olasılığı (AL kırmızı / NL mavi).
2. **fig2_advancement** — DS/LCS/WS ulaşma + şampiyonluk ısı haritası.
3. **fig3_elo_vs_champ** — Elo (güç) vs şampiyonluk olasılığı.

## ⚠️ Sınırlamalar
Maç kazanma olasılığı yalnız Elo (başlangıç rotasyonu/sakatlık/eşleşme yok); Elo basit versiyon.
Ev sahipliği seed kuralıyla yaklaşıklandı. Bu **playoff öncesi olasılık**tır, sonuç tahmini değil.
*Detay: SOURCES.md*
