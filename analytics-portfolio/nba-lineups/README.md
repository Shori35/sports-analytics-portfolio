# 🏀 NBA 5-Man Lineup Optimization

Basketbolda başarı **hangi 5'liyi birlikte sahaya sürdüğüne** bağlı. Bu analiz her 5'li birimin
**net rating**'i (100 possession başına averaj) ile en iyi/en kötü birimleri bulur ve asıl
faydalı kısmı — **iyi birimlere yeterince süre verilmiş mi** — optimizasyon açısından test eder.

## 📌 Ana Bulgular
- **En güçlü 5'li:** Jackson / Morant / Bane / Edey / Wells (MEM, Net **+26.4**) — 100 poss'ta rakibi
  ezici farkla geçiyor. Minnesota 5'lileri de zirvede.
- **Az kullanılan cevherler (az süre × yüksek net):** Conley/Gobert/Reid/Edwards/McDaniels (MIN, 114 dk,
  +26); Irving/Thompson/Washington/Dončić/Lively (DAL, +23.5) — daha çok kullanılabilir.
- **Fazla kullanılan (çok süre × eksi net):** Kuzma/Poole/Coulibaly/Sarr/Carrington (WAS, 208 dk, **−33.5**);
  Grant/Simons/Ayton/Avdija/Camara (POR, 251 dk, −13.6) → gelişim alanı.
- **Attack-defense dengesi:** en iyi birimler her iki uçta da ortalama üstü; tek yönlü birimler rakibe göre işlemiyor.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-lineups\01_fetch.py     # 5-man lineups Advanced (nba_api)
.venv\Scripts\python.exe nba-lineups\02_analyze.py   # → fig/fig1-3 + data/results_lineups.json
.venv\Scripts\python.exe nba-lineups\03_report.py    # → report/nba_lineups_report.pdf
```

## 📊 Grafikler
1. **fig1_best_worst** — net rating'e göre en iyi 12 & en kötü 6 birim.
2. **fig2_minutes_vs_net** — süre vs kalite (sol-üst=cevher, sağ-alt=fazla kullanım).
3. **fig3_off_def** — birimlerin off×def dengesi (renk=net, boyut=süre).

## ⚠️ Sınırlamalar
Küçük örneklem (≥100 dk bile birkaç yüz poss) → net rating varyansı yüksek; rakip kalitesi/çöp-zaman
kontrol edilmedi. "Az kullanılan cevher"in az süresi sakatlık/eşleşme kaynaklı olabilir — düz "kullan"
demek doğru olmayabilir. Tek sezon. *Detay: SOURCES.md*
