# ⚽ EURO 2024 — Expected Threat (xT)

Gol ve asist sadece **sonucu** ölçer; gole giden **süreç katkısını** kaçırır. **Expected Threat
(xT)** sahayı bölgelere ayırıp her bölgeden gole ulaşma beklentisini hesaplar ve "topu daha
tehlikeli bölgeye taşıyan" oyunu ödüllendirir. xT'yi **turnuvanın kendi verisinden** (12×8
grid, Markov zinciri) sıfırdan hesapladık — hazır dış grid kullanılmadı.

## 📌 Ana Bulgular
- **En büyük tehdit kaynağı: Lamine Yamal (İspanya, toplam xT 1.98)** — 17 yaşındaki yıldız,
  EURO'da topu en çok tehlikeli bölgeye taşıyan oyuncu. (Aynı turnuvadaki xA analizinde de zirvedeydi.)
- **Derin playmaker değeri:** Kroos (1.92) 2. — gol/asiste yansımayan "geriden ilerletme"
  katkısı görünür hale geliyor.
- **Takımda İspanya lider (9.1),** Almanya (8.0) ve Fransa (7.3) takip ediyor — şampiyon İspanya
  topu en etkili ilerleten takım.
- **İlerletme "tipi" ayrışıyor:** Kroos/Eriksen **pasla**, Mbappé/Doku **top taşıyarak** xT
  üretiyor — aynı katkı, farklı stil. (Güler de listede.)

## 📂 Çalıştırma
```
.venv\Scripts\python.exe football\euro2024-xt\01_fetch.py     # StatsBomb events (51 maç, ~3 dk)
.venv\Scripts\python.exe football\euro2024-xt\02_analyze.py   # Markov xT → fig/fig1-3 + results
.venv\Scripts\python.exe football\euro2024-xt\03_report.py    # → report/euro2024_xt_report.pdf
```
> Not: `01_fetch.py` paylaşımlı — kaleci analizi için `../euro2024-goalkeeper/data/keeper_shots.csv`
> dosyasını da yazar (tek event çekişiyle iki analiz beslenir).

## 📊 Grafikler
1. **fig1_xt_surface** — xT saha değeri ısı haritası (savunma ~0, ceza sahası zirve).
2. **fig2_top_players** — toplam xT ilk 15.
3. **fig3_pass_vs_carry** — xT'nin pas vs top-taşıma kırılımı (playmaker vs dribbler).

## ⚠️ Sınırlamalar
xT yalnızca bu turnuva verisinden kalibre edildi (sınırlı örneklem → bölge tahmininde gürültü).
Top pozisyon geçişine dayanır; pasın zorluğunu/alıcı durumunu ölçmez. Penaltı seansı (5. periyot)
hariç. *Detay: SOURCES.md*
