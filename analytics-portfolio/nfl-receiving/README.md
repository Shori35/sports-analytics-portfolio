# 🏈 NFL 2025 Receiver Value — Air Yards vs YAC

Aynı "receiving yards" farklı üretilir: derinden hava topuyla mı, yoksa kısa alıp **yakaladıktan
sonra (YAC)** koşarak mı? Bu analiz her alıcıyı **aDOT** (ortalama air yards) ve **YAC/reception**
ile sınıflar; **EPA/target** (verim) ve **target share** (kullanım) ile değerini ölçer.

## 📌 Ana Bulgular
- **En verimli alıcı:** Puka **Nacua (EPA/t 0.70)**, Diggs (0.69), Kittle (0.67) — hedef başına en çok
  beklenen puan.
- **Derinlik vs YAC:** en derin hedeflenen Pierce (aDOT 19.0), Watson (17.8); en çok YAC üreten
  Robinson (10.8), Taylor (9.4), Jeanty (8.2) — çoğu **running back** (kısa alıp koşar).
- **Yard kırılımı:** aynı toplam yard "hava tipi" vs "koşarak kazanan tipi" olarak ayrışıyor —
  şema/QB ilişkisini yansıtır.
- **Gerçek 1 numara = hacim × verim:** hem yüksek target share hem yüksek EPA/target olan alıcı.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nfl-receiving\01_fetch.py     # nflverse pbp 2025 targets
.venv\Scripts\python.exe nfl-receiving\02_analyze.py   # → fig/fig1-4 + data/results_wr.json
.venv\Scripts\python.exe nfl-receiving\03_report.py    # → report/nfl_receiving_report.pdf
```

## 📊 Grafikler
1. **fig1_style** — aDOT vs YAC/rec (renk=EPA/t, boyut=target); derinlik vs YAC arketipleri.
2. **fig2_epa_rank** — EPA/target ilk 15.
3. **fig3_air_vs_yac** — receiving yard kırılımı (hava vs YAC).
4. **fig4_volume_eff** — target share vs EPA/target (hacim vs verim).

## ⚠️ Sınırlamalar
Alıcı değeri QB/şema/kapama kalitesine bağlı; bireysel yetenek tam ayrıştırılamaz. ≥55 target
filtresi. Air yards/YAC nflfastR türevi. Tek sezon. *Detay: SOURCES.md*
