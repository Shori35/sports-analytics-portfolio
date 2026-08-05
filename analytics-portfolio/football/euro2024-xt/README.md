# ⚽ EURO 2024 (v2) — Expected Threat (xT) + Model Doğrulama

Gol ve asist sadece **sonucu** ölçer; gole giden **süreç katkısını** kaçırır. **Expected Threat
(xT)** sahayı bölgelere ayırıp her bölgeden gole ulaşma beklentisini hesaplar ve "topu daha
tehlikeli bölgeye taşıyan" oyunu ödüllendirir. xT'yi **turnuvanın kendi verisinden** (12×8
grid, Markov zinciri) sıfırdan hesapladık — hazır dış grid kullanılmadı.

### 🆕 v2 güçlendirmeleri (profesyonel review sonrası)
1. **Model doğrulama:** takım toplam xT'si gerçekle örtüşüyor mu? Takım xT ↔ **xG r=0.93**,
   ↔ **gol r=0.72** (24 takım) → xT gerçek gol üretimini yakalıyor (sadece bir formül değil).
2. **Bootstrap %95 CI (maç-bazlı):** top oyuncuların toplam xT'sine güven aralığı → tek turnuvada
   birey sıralamasının **belirsiz** olduğu (üst sıraların CI'ları büyük ölçüde örtüşüyor) gösterildi.
3. **Markov yakınsama:** iteratif çözümün tek noktaya **yakınsadığı** kanıtlandı (80 iter → 6.5e-8).

## 📌 Ana Bulgular
- **En büyük tehdit kaynağı: Lamine Yamal (İspanya, toplam xT 1.98)** — ama CI [0.52, 4.04];
  Kroos (1.92 [0.44, 3.89]) ile **istatistiksel olarak ayrışmıyor** (tek turnuva belirsizliği).
- **Derin playmaker değeri:** Kroos gol/asiste yansımayan "geriden ilerletme" katkısıyla 2.
- **Takımda İspanya lider (9.1),** Almanya (8.0), Fransa (7.3). **Doğrulama:** yüksek-xT takımlar
  gerçekten daha çok xG/gol üretti (r=0.93/0.72). Fransa yüksek xT-düşük gol = "yarat ama bitirme".
- **İlerletme "tipi" ayrışıyor:** Kroos **pasla**, Yamal/Dembélé **top taşıyarak** xT üretiyor.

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
2. **fig2_top_players** — toplam xT ilk 15 **+ bootstrap %95 CI**.
3. **fig3_pass_vs_carry** — xT'nin pas vs top-taşıma kırılımı (playmaker vs dribbler).
4. **fig4_validation** 🆕 — takım xT ↔ gerçek gol / xG (model doğrulama).
5. **fig5_convergence** 🆕 — Markov iterasyonunun yakınsaması (log ölçek).

## ⚠️ Sınırlamalar
xT yalnızca bu turnuva verisinden kalibre edildi (sınırlı örneklem → bölge tahmininde gürültü ve
**geniş bireysel CI**). Top pozisyon geçişine dayanır; pasın zorluğunu/alıcı durumunu ölçmez.
Penaltı seansı (5. periyot) hariç. *Detay: SOURCES.md*
