# ⚽🇯🇵 Football (Soccer) v2 — Dünya Kupası Finishing Analizi (+ Monte Carlo anlamlılık)

Spor analitiği portfolyosunun **futbol modülü**. Diğer sporlarla aynı **"beklenen vs
gerçek"** çerçevesini kullanır. İki turnuva kapsanır:

- **2022 Dünya Kupası (xG'li):** StatsBomb açık verisiyle her şuta atanan **xG** ile
  gerçek golü karşılaştırıp **finishing 収支 (G − xG)** ölçülür; bitiriciliğin grup→eleme
  **kalıcılığı** test edilir → "beceri mi, şans mı?"
- **2026 Dünya Kupası (xG'siz):** FBref'te 2026 için xG **henüz yayınlanmadığından**,
  gol **çansa yaratma (SoT hacmi) × bitiricilik (SoT dönüşümü)** olarak ayrıştırılır;
  başarının (turnuva ilerlemesi) hangisiyle daha çok ilişkili olduğu sınanır.

Her ikisi de tamamen tekrar üretilebilir pipeline + otomatik **6 sayfalık Japonca PDF**.

> **Ortak tema:** "Bitiricilik gerçek bir beceri mi, yoksa şans mı?" — İki turnuvada da
> **çansa yaratmak (süreç) bitiricilikten (varyans) daha kalıcı/anlamlı** çıkıyor.

---

## 📌 Ana Bulgular (finishing analizi **penaltısız / npxG** temelinde)

- **Turnuva geneli (PK hariç):** 152 gol / 137.9 xG → 収支 **+14.1** (~%10 aşırı-performans).
  Dünyanın en iyi oyuncularının olduğu bir turnuvaya yakışır, beklentinin biraz üstünde
  bitiricilik. (Penaltı dahil bağlam: 169 gol / 155.9 xG.)
- **Oyuncu bazlı (açık oyun):** En yüksek finishing → **Mbappé (+3.3)**, ardından
  J. Álvarez, Morata, Rashford, Richarlison. En düşük → **Lautaro Martínez (−2.1,
  açık oyunda 0 gol)**, Lukaku (−1.7), Ronaldo (−1.2). *(Not: penaltılar dahil edilseydi
  Messi "decidedlik lideri" görünürdü — 5 penaltıda 4 gol; bu yüzden penaltısız bakıyoruz.)*
- **🆕 v2 — Monte Carlo anlamlılık (her şut ~ Bernoulli(xg), 20k tekrar):**
  - **Oyuncu:** xG'yi aşan 28 aday içinde "şansı gerçekten aşan" (anlamlı) **yalnızca 1**:
    Mbappé (p=0.06). J. Álvarez (p=0.20), Morata (p=0.14) dahil herkes **kendi %90 şans bandının
    içinde**. Under tarafında (Lautaro 0/2.12 dahil) **0** anlamlı.
  - **Turnuva geneli:** +14.1 収支 bile **anlamlı değil** (p=0.18; %95 sim aralığı [118, 158]
    gözlenen 152'yi içeriyor). "En iyiler olduğu için %10 aştı" görünümü, xG modelinin kendi
    rastgeleliğiyle açıklanabiliyor.
- **Kalıcılık:** Grup 1-şut-başı 収支 ile eleme turu 収支 korelasyonu **r ≈ 0.04 (p=0.87, n=16)**
  → neredeyse sıfır; grupta en çok "bitiren" grup elemede ortalamaya çöktü (+0.096 → +0.009).
- **Sonuç:** Tek turnuvalık finishing 収支'nin büyük kısmı **şans/küçük örneklem varyansı** —
  artık hem **entity-bazlı anlamlılık** hem **kalıcılık** ile gösteriliyor. xG, şut *kalitesini*
  ölçmede güvenilir; "bitiricilik"i kalıcı beceri saymak için çok daha fazla maç gerekir.

> **Spor-arası bağ:** Beyzbolun xwOBA farkı ve futbolun finishing 収支'si **şans-baskın
> ve ortalamaya dönüyor**; basketbolun "şut yapma" becerisi ise **kısmen kalıcı**. Aynı
> çerçevede bile "beceri vs şans" oranı spora göre değişiyor.

---

## 📌 Ana Bulgular — 2026 Dünya Kupası (xG'siz analiz)

> FBref'te 2026 için **xG yok**; gol = *çansa yaratma (SoT hacmi) × bitiricilik (SoT
> dönüşümü)* olarak ayrıştırıldı. Şampiyon: **İspanya** (Final: İspanya 1–0 Arjantin).

- **Turnuva geneli:** 104 maç, 295 gol (2.84/maç). 2578 şut, 886 isabetli (%34),
  ortalama isabetli-şut dönüşümü **%31.5**.
- **Başarı neyle ilişkili? (çekirdek) — 🆕 bootstrap CI ile:** ilerlemeyle Spearman ρ:
  **çansa yaratma ρ=0.57 [0.34, 0.74]** ve **bitiricilik ρ=0.32 [0.06, 0.55]** — **ikisi de** anlamlı
  (CI'lar 0'ı dışlıyor). Yaratma katsayısı daha büyük **ama fark (+0.24) anlamlı değil** (p=0.095,
  48 takım ayırmaya yetmiyor) → "yaratma > bitiricilik" bir **eğilim**, kesin değil (dürüst nüans).
- **Şampiyon paradoksu:** İspanya en çok isabetli şutu (54) attı ama dönüşümü ortalama-altı
  (%22, 収支 **−5.0**) — **hacimle/süreçle kazandı**, klinik bitiricilikle değil.
- **En iyi bitirici:** Japonya (%62 dönüşüm) 🇯🇵. **Gol kralı:** Mbappé (9), Messi (8).
- **2022 ile örtüşme:** iki turnuvada da bitiricilik varyans-baskın; "yaratmak" eğilimsel olarak öne çıkıyor.

⚠️ *2026 xG'siz olduğundan bu bir **yaklaşımdır** (dönüşüm oranı, şut kalitesini/xG'yi göz
ardı eder). xG yayınlanınca 2022 ile birebir aynı analize güncellenmeli.*

---

## 📂 Klasör Yapısı

```
football/
├── 2022 (xG'li) — StatsBomb
│   ├── 01_fetch_shots.py   # Tüm şutları çek (PK serisi hariç) → data/wc2022_*.csv
│   ├── 02_analyze.py       # npxG 収支 + Monte Carlo anlamlılık + kalıcılık → fig1-4,9,10, results.json
│   └── 03_report.py        # → report/football_xg_report.pdf (7 sayfa)
├── 2026 (xG'siz) — FBref
│   ├── 04_fetch_2026.py    # FBref'ten sonuç/şut/SoT çek → data/wc2026_*.csv
│   ├── 05_analyze_2026.py  # çansa yaratma×bitiricilik + başarı korelasyonu → fig/fig5-8
│   └── 06_report_2026.py   # → report/football_2026_report.pdf
├── data/    # wc2022_*.csv, wc2026_*.csv, results.json, results_2026.json
├── fig/     # fig1-4 (2022), fig5-8 (2026)
├── report/
│   ├── football_xg_report.pdf     # ✅ 2022 — 6 sayfa Japonca PDF
│   └── football_2026_report.pdf   # ✅ 2026 — 6 sayfa Japonca PDF
├── euro2024/              # ✅ EURO 2024 kapsamlı GOL analizi (kendi README/SOURCES'u)
│   ├── 07-09_*.py · data/ · fig/ · report/euro2024_goals_report.pdf
│   └── (ne zaman/nereden/nasıl + takım duran-top; StatsBomb)
├── galatasaray/           # ✅ Galatasaray 2025-26: Süper Lig vs UCL (kendi README/SOURCES'u)
│   ├── 12-13_*.py · data/ (FBref export) · fig/ · report/galatasaray_2025_26_report.pdf
│   └── (atak/savunma/şut farkı/gol zamanlaması/stil/golcüler; xG yok — FBref export)
├── euro2024-chance-creation/  # ✅ EURO2024 xA (chance creation) — StatsBomb, kendi README'si
│   └── (kim şans yaratıyor: xA/kilit pas; Lamine Yamal zirvede)
├── euro2024-passing-network/  # ✅ İspanya pas ağı (EURO2024) — StatsBomb, kendi README'si
│   └── (şampiyonun top circulation yapısı; pas ağı + saha hâkimiyeti)
├── README.md
└── SOURCES.md
```

> **Not:** `euro2024-chance-creation/01_fetch_data.py` EURO2024 event'lerini bir kez çeker ve
> `euro2024-passing-network/data/spain_passes.csv`'yi de üretir (paylaşımlı fetch).

> **Not:** `euro2024/` aslında J.League için istenmişti; J.League'de ücretsiz olay-düzeyi
> veri (konum/tip) olmadığından (StatsBomb kapsamıyor; FBref J1 CAPTCHA veriyor) aynı
> analiz StatsBomb'un eksiksiz kapsadığı EURO 2024'e uygulandı. Detay: `euro2024/README.md`.

---

## ▶️ Nasıl Çalıştırılır

```bash
# 2022 (StatsBomb), portfolyo kökünden sırayla:
.venv\Scripts\python.exe football\01_fetch_shots.py
.venv\Scripts\python.exe football\02_analyze.py
.venv\Scripts\python.exe football\03_report.py
```

```bash
# 2026 (FBref) — fetch selenium/Chrome kullanır, yavaş olabilir:
.venv\Scripts\python.exe football\04_fetch_2026.py
.venv\Scripts\python.exe football\05_analyze_2026.py
.venv\Scripts\python.exe football\06_report_2026.py
```

`01`/`04` veriyi çeker (internet gerekir), diğerleri kaydedilmiş CSV'den çalışır.
Paketler: `statsbombpy`, `soccerdata`, `pandas`, `numpy`, `scipy`, `matplotlib`,
`reportlab` (portfolyo `.venv`'inde kurulu). `soccerdata` FBref için Chrome/selenium
indirir (ilk çalıştırmada otomatik).

---

## 🔬 Metodoloji (özet)

1. **Veri:** StatsBomb Open Data — WC2022 (comp 43 / season 106), event düzeyi tüm şutlar.
   PK serisi (`period 5`) **ve** maç-içi penaltılar (`type == 'Penalty'`) çıkarıldı →
   analiz açık-oyun + serbest vuruş şutları (npxG) üzerinde.
2. **Metrik:** 収支 = npG − npxG (oyuncu/takım). Pozitif = xG üstünde bitirdi.
3. **🆕 Monte Carlo anlamlılık (2022):** Her oyuncu/takım/turnuva için, o birime ait şutları
   kendi xG'leriyle Bernoulli deneyi olarak 20,000 kez simüle edip gözlenen 収支'nin "xG modelinin
   şansı" ile ne kadar olası olduğunu test eder (çift-taraflı p, %90 "şans bandı"). fig9 (turnuva)
   + fig10 (oyuncu bantları).
4. **Kalıcılık testi (2022):** Eleme turuna kalan 16 takım için grup 1-şut-başı 収支 vs
   eleme 1-şut-başı 収支 korelasyonu + tercile (üçlü grup) ortalamaya dönüş analizi.
4. **2026 (xG'siz):** çansa yaratma (SoT/maç) ve bitiricilik (SoT dönüşümü) ayrı ayrı,
   turnuva ilerlemesiyle (GL=1 … şampiyon=7) Spearman ρ korelasyonu. Bitiricilik "収支"
   için xG yerine *beklenen = SoT × ortalama dönüşüm* yaklaşımı kullanıldı.

## ⚠️ Sınırlamalar

- **2022:** xG StatsBomb model tahmini; post-shot xG (xGOT) dahil değil.
- **2026:** xG **yok** → dönüşüm oranı yaklaşımı kullanıldı; bu şut kalitesini göz ardı
  eder (kolay isabetli şutu çok olan avantajlı görünür). xG yayınlanınca güncellenmeli.
- Tek turnuva → küçük örneklem; oyuncu/takım bazlı 収支 özellikle oynak.
- Betimleyici; kaleci kalitesi/rakip gücü/maç bağlamı düzeltilmedi.

## 🚀 Olası Geliştirmeler

- ✅ **(v2'de yapıldı)** Oyuncu/takım/turnuva bazında Monte Carlo anlamlılık testi
  (収支 şansı aşıyor mu?) — 28 oyuncudan yalnız 1'i anlamlı çıktı.
- Post-shot xG (xGOT) ile "gerçek bitiricilik"i ayırma (ücretli veri gerekir).
- Çok turnuvalı birikimle (EURO2024, Copa2024) kalıcılığı yeniden ölçme (örneklem büyütme).

---
*Spor Analitiği Portfolyosu · Futbol modülü · Veri: StatsBomb Open Data*
