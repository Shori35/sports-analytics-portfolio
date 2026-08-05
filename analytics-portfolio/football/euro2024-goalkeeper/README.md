# ⚽🧤 EURO 2024 (v2) — Goalkeeper Shot-Stopping + Anlamlılık

Yediği gol sayısı **takım savunmasının** sonucudur. Bu analiz her kalecinin **karşılaştığı
isabetli şutların zorluğunu (xG)** ile **gerçek yediği golü** kıyaslayıp **önlenen golü**
(GSAA benzeri) tahmin eder.

### 🆕 v2 güçlendirmesi — "bu kurtarış şans mı beceri mi?"
Kaleci başına isabetli şut azdır (8-36). Her kalecinin önlenen golünün **şansı aşıp aşmadığını**
Monte Carlo ile test ettim (finishing analizindeki yöntemin savunma tarafı):
- Her kalecinin karşılaştığı şutlar, **kalibre xG'leriyle Bernoulli denemesi** olarak 20,000 kez
  simüle edilir → yenen gol dağılımı → %90 "şans bandı" + çift-taraflı p.
- **Sonuç:** 24 kaleciden **yalnız 1'i anlamlı** (o da büyük düşük-performans: Szczęsny). Mamardashvili
  (+2.5), Maignan (+2.2), Oblak (+1.9) dâhil **en iyi kalecilerin performansı bile şans bandının içinde**
  → tek turnuvada GSAA sıralaması **yön gösterir ama kanıt değildir**. (Finishing'de yalnız Mbappé
  anlamlıydı — birebir paralel: küçük örneklemde bireysel over/under çoğunlukla şans.)

## 📌 Ana Bulgular
- **En iyi (nokta tahmini): Mamardashvili (+2.5)**, Maignan (+2.2), Oblak (+1.9) — ama hiçbiri
  istatistiksel olarak şansı aşmıyor (az şut).
- **"Hacim" vs "kalite":** save% çok şut yiyeni abartır; xG ile zorluk düzeltmesi gerçek resmi verir.
- **Anlamlı tek kaleci:** Szczęsny (Polonya) — anlamlı biçimde beklenenin altında.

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
4. **fig4_significance** 🆕 — önlenen gol + %90 şans bandı (Monte Carlo); şansı aşan var mı.

## ⚠️ Sınırlamalar
**Önemli:** Açık veride **post-shot xG (PSxG) yok**; pre-shot xG, turnuvanın isabetli şut gol
oranıyla kalibre edilerek "beklenen yenen gol" yaklaşıklandı → gerçek shot-stopping metriğinin
(PSxG−gol) vekilidir. Penaltı seansı ve in-play penaltılar hariç. Küçük örneklem (kaleci başına
≤7 maç). *Detay: SOURCES.md*
