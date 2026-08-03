# ⚾ MLB Pythagorean Expectation — Şans mı, Beceri mi?

Beyzbolda galibiyet büyük ölçüde **averaj (RS−RA)** ile belirlenir. Bill James'in **Pythagorean
beklenen galibiyeti** (RS^k/(RS^k+RA^k)) sayı üretim/engellemeden "olması gereken" rekoru tahmin
eder; gerçek rekorla farkı = yakın maç şansı / bullpen tesadüfü gibi **taşınmayan "şans"** payı.

## 📌 Ana Bulgular
- **Averaj galibiyeti neredeyse belirler:** averaj↔galibiyet korelasyonu **r=0.93**; Pythagorean
  ortalama hatası sadece ~3.7 galibiyet → rekorun çoğu beceriyle (averaj) açıklanıyor.
- **En şanslı: Guardians (+7.7)** (gerçek > beklenen; yakın maçları kazandı → regrese olabilir).
- **En şanssız: White Sox (−10.9)**, Rangers (−9), Rays (−7) → averajlarından az kazandılar,
  tepki (bounce-back) potansiyeli.
- **Uygulama:** yalnız puan durumuna bakmak yanıltır; beklenen galibiyet "gerçekten güçlü" ile
  "bu yıl şanslı" takımı ayırır (değerlendirme/kadro kararı).

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-pythagorean\01_fetch.py     # MLB Stats API standings 2025
.venv\Scripts\python.exe mlb-pythagorean\02_analyze.py   # → fig/fig1-3 + data/results_pyth.json
.venv\Scripts\python.exe mlb-pythagorean\03_report.py    # → report/mlb_pythagorean_report.pdf
```

## 📊 Grafikler
1. **fig1_actual_vs_pyth** — gerçek vs beklenen galibiyet oranı (köşegen üstü=şanslı).
2. **fig2_luck_ranking** — şans (gerçek−beklenen galibiyet) sıralaması.
3. **fig3_rundiff_wins** — averaj → galibiyet regresyonu (~10 sayı ≈ 1 galibiyet).

## 🔧 Veri notu
Baseball-Reference `standings`/`schedule_and_record` ve FanGraphs team verisi şu an **bloklu (403)**
→ resmi **MLB Stats API** (statsapi.mlb.com, auth yok) kullanıldı.

## ⚠️ Sınırlamalar
Pythagorean bir yaklaşımdır (üstel k ortam-bağımlı; Pythagenpat daha rafine). Tek sezon; "şans"
bir miktar tekrarlanabilir öğe (bullpen yönetimi/menajer) de içerebilir — saf tesadüf değil. *Detay: SOURCES.md*
