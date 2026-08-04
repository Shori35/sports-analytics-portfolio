# 🏀🇹🇷 EuroLeague 2024-25 Player Value (PIR)

EuroLeague'in resmi toplam katkı metriği **PIR (Performance Index Rating)** ile oyuncu değeri:
toplam PIR, **zaman-başına verim (PIR/40 dk)** ve **skorlama hacmi × verim (TS%)**. Türk kulüpleri
(Fenerbahçe, Efes) oyuncuları vurgulanır. *(EuroLeague konusu bana bırakıldı — takım verim
analizinden farklı olarak oyuncu-seviyesi.)*

## 📌 Ana Bulgular
- **Ligin en yüksek PIR'i:** Vezenkov (Olympiacos, 23.7), Shorts, Mirotic.
- **Türk kulüpleri lideri:** **Hayes-Davis (Fenerbahçe, 18.3)**, Larkin (Efes, 15.5) — takım
  başarısını bireyde de doğruluyor.
- **Zaman-başına verim (PIR/40):** az süre oynayıp yüksek verimli oyuncular ortaya çıkıyor
  (kullanım genişletme adayları).
- **Hacim × verim:** points/40 vs TS% ile "atıp da atan" gerçek skorcular ile verimli rol
  oyuncuları ayrışıyor.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe euroleague-players\01_fetch.py     # euroleague_api player traditional+advanced
.venv\Scripts\python.exe euroleague-players\02_analyze.py   # → fig/fig1-3 + results_elp.json
.venv\Scripts\python.exe euroleague-players\03_report.py    # → report/euroleague_players_report.pdf
```

## 📊 Grafikler
1. **fig1_pir** — PIR/maç liderleri (Türk kulüpleri kırmızı).
2. **fig2_pir40** — PIR/40 dk (zaman-başına verim).
3. **fig3_volume_eff** — points/40 vs TS% (boyut=PIR).

## ⚠️ Sınırlamalar
PIR bir çıktı-toplamıdır; savunma kalitesini/topsuz katkıyı tam yansıtmaz. ≥15 maç & ≥15 dk filtresi.
Regular season, tek sezon. *Detay: SOURCES.md*
