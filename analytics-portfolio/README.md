# 🏅 Spor Analitiği Portfolyosu

Dört branşta (beyzbol · basketbol · futbol · Amerikan futbolu), **gerçek açık veriye** dayalı,
**tamamen tekrar üretilebilir** analiz modülleri. Her modül: Python pipeline + ham veri +
grafikler + Japonca PDF rapor.

## ⭐ İmza Projeleri (öne çıkan derinlemesine çalışmalar)
Analitiğin iki temel direğini gösteren iki derin proje:
- **[osimhen-impact](osimhen-impact/) — Nedensel Çıkarım:** Galatasaray'ın Osimhen'li/siz farkını
  bootstrap güven aralıkları, permütasyon testi ve Poisson regresyonuyla test eder. Dürüst sonuç:
  nokta tahminleri Osimhen lehine (+%36 gol) ama 12 maçlık örneklem *istatistiksel olarak* yetmiyor.
- **[mlb-woba-forecast](mlb-woba-forecast/) — Tahmin Modelleme:** Statcast implicit skill sinyallerinden
  gelecek sezon wOBA tahmini; zaman-bazlı doğrulama, naif tahmine karşı ~%16 daha düşük hata,
  2026 buy-low/sell-high adayları.

## 🛠️ Analitik Mühendislik Katmanı
Analizlerin ötesinde uçtan-uca veri iş akışı:
- **[warehouse/](warehouse/)** — analizlerin çıktısını temiz "data mart"lara toplayan ETL.
- **[sql/](sql/)** — PostgreSQL şeması + ETL yükleme + pencere fonksiyonları/CTE içeren analitik SQL vitrini.
- **[tableau/](tableau/)** — tek `.hyper` extract + interaktif dashboard planı (Tableau Public'e hazır).

| Modül | Konu | Veri Kaynağı | Durum |
|-------|------|--------------|-------|
| ⚾ **Baseball** | xwOBA sapması → "şanslı/şanssız" vurucular (2025) + 2026 doğrulama | MLB Statcast (pybaseball) | ✅ **Tamamlandı** |
| ⚾ **Baseball — Bat Tracking 2026** | Savırma hızı → güç mü şans mı; "blast" (hız×isabet) üretimi öngörür (r=0.68) | Baseball Savant / Statcast | ✅ **Tamamlandı** |
| ⚾ **Baseball — Atıcı Şans/Regresyon 2026** | ERA vs xERA: şanslı/şanssız atıcılar, gerçek elit (regresyon adayları) | Baseball Savant / Statcast | ✅ **Tamamlandı** |
| ⚾ **Baseball — Atış Cephanesi 2026** | Hangi球種 bat kaçırır (whiff), kullanım, en ölümcül atışlar (stuff) | Baseball Savant / Statcast | ✅ **Tamamlandı** |
| ⚾ **Baseball — Plate Discipline 2026** | Chase (O-Swing) & contact: zonu kim kontrol ediyor; temas ≠ üretim | Statcast + Savant | ✅ **Tamamlandı** |
| 🏀 **Basketball** | Beklenen vs gerçek eFG% → şut seçimi & şut yapıcılığı (2024-25) + 2025-26 doğrulama | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀💜💛 **Basketball — Lakers On/Off** | LeBron & Dončić: 4 senaryoda Lakers hücum verimliliği (2025-26) + robustluk | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀💜💛 **Basketball — Lakers Şut Profili & Savunma** | Bölge bazlı attığı vs verdiği şutlar (rim/mid/3P), lig kıyası (2025-26) | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀🇹🇷 **Basketball — Alperen Şengün** | Playmaking-pivot profili, percentil, on/off, Jokić/Sabonis kıyası (2025-26) | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀 **Basketball — Oyuncu Arketipleri** | k-means ile 6 pr-stil arketipi (PCA harita); pozisyonsuz sınıflama (2025-26) | stats.nba.com + scikit-learn | ✅ **Tamamlandı** |
| 🏀 **Basketball — Şut Seçimi & 3P Devrimi** | Lig şut karışımı 2013-14→2025-26; seçim artık verimliliği ayırmıyor | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀🌍 **NBA vs EuroLeague** | İki ligin stil farkı: tempo/şut saati, atış seçimi, verimlilik, fiziksellik (2024-25) | stats.nba.com + EuroLeague API | ✅ **Tamamlandı** |
| 🏀🇯🇵 **京都ハンナリーズ (B.League)** | Kyoto Hannaryz 2025-26: hücum/savunma verimliliği, ligdeki zayıflıklar, nasıl gelişilir | RealGM (B.League) | ✅ **Tamamlandı** |
| ⚽ **Football — WC2022 (xG)** | Beklenen vs gerçek gol (G−xG, PK'siz) → bitiricilik beceri mi şans mı; grup→eleme kalıcılık | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽ **Football — WC2026 (xG'siz)** | Çansa yaratma × bitiricilik; başarı hangisiyle ilişkili? (xG yok → dönüşüm yaklaşımı) | FBref (soccerdata) | ✅ **Tamamlandı** |
| ⚽ **Football — EURO 2024 gol analizi** | Kapsamlı gol yapısı: ne zaman / nereden / nasıl + takım duran-top bağımlılığı | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽🔴🟡 **Football — Galatasaray 2025-26** | Süper Lig vs UCL (iç sahada kral, Avrupa'da gerçeklik) **+ Osimhen ON/OFF** + **gol yaratım ağı** (assist network) | FBref (kullanıcı CSV export) | ✅ **Tamamlandı** |
| ⚽ **Football — EURO 2024 Chance Creation (xA)** | Kim şans yaratıyor (finish değil): xA, kilit pas; Lamine Yamal zirvede | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽🇪🇸 **Football — İspanya Pas Ağı (EURO 2024)** | Şampiyonun top circulation yapısı: pas ağı + saha hâkimiyeti | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽🔴🟡 **Football — Barış Alper Yılmaz (GS)** | Kariyer eğrisi (golcü→üretici), 2025-26 rol kartı, pozisyon esnekliği, assist ağı, gol zamanlaması (**milli takım hariç**) | FBref (kullanıcı CSV export) | ✅ **Tamamlandı** |
| 🏈 **NFL — QB EPA/CPOE 2025** | Değer (EPA/dropback) × doğruluk (CPOE): kim gerçek elit, kim doğruluğu aşan değer üretiyor (r=0.68) | nflverse (nfl_data_py) | ✅ **Tamamlandı** |
| ⚾ **Baseball — Savunma (OAA) 2026** | Outs Above Average: en iyi eldivenler; savunma değeri neden SS/CF'te en çok fark yaratıyor | Baseball Savant / Statcast | ✅ **Tamamlandı** |
| 🏀 **Basketball — Clutch (Reputation vs Reality)** | Son 5 dk/±5: hacim × verim; kim yükseliyor kim küçülüyor (2025-26) | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀 **Basketball — Yaşlanma Eğrileri** | Delta method ile yaş-performans: zirve ~26; hacim erken, verim geç düşer (12 sezon) | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| ⚽ **Football — EURO 2024 xT** | Expected Threat (veriden Markov ile): kim topu tehlikeli bölgeye taşıyor; Yamal zirvede | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽🧤 **Football — EURO 2024 Kaleci** | Önlenen gol (GSAA vekili): şut zorluğu (xG) düzeltmeli shot-stopping; Mamardashvili en iyi | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⭐🔴🟡 **Football — Osimhen Etkisi [İMZA]** | Nedensel çıkarım: bootstrap CI + permütasyon + Poisson; etki gerçek mi, 12-maç gürültüsü mü? | FBref (kullanıcı CSV) | ✅ **Tamamlandı** |
| ⭐⚾ **Baseball — wOBA Tahmin [İMZA]** | Gelecek sezon wOBA tahmini; zaman-bazlı CV, naife karşı −%16 hata, buy/sell adayları | Statcast (pybaseball) + sklearn | ✅ **Tamamlandı** |
| 🏈 **NFL — 4. Down Kararı** | Go/punt/FG: beklenen puan (EPA) & dönüşüm; go > punt (kısa mesafe), takım cesareti | nflverse (nfl_data_py) | ✅ **Tamamlandı** |
| ⚾ **Baseball — Atış Tahmini** | Sınıflandırma: durumdan atış türü (RF); %58 vs %56 baseline, sayı-bazlı speed oranı | Statcast + sklearn (RF) | ✅ **Tamamlandı** |
| ⚾ **Baseball — Pythagorean** | Şans vs beceri: averajdan beklenen galibiyet; en şanslı/şanssız takımlar (r=0.93) | MLB Stats API | ✅ **Tamamlandı** |
| 🏀 **Basketball — Hot Hand Testi** | Permütasyon hipotez testi: "sıcak el" yok (−1.95%, şut seçimi); Miller-Sanjurjo notu | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀 **Basketball — Benzer Oyuncu Motoru** | kNN + PCA stil parmak izi: "bu oyuncuya benzeyen 10 kişi"; stil haritası | stats.nba.com + sklearn | ✅ **Tamamlandı** |
| ⚽🥅 **Football — Penaltı Analizi** | Mekansal: kaledeki varış noktası × gol oranı; köşe & alçak tercih, üst köşe en yüksek | StatsBomb (5 turnuva) | ✅ **Tamamlandı** |
| 🏀⏱️ **Basketball — Şut Saati Index** | Takım+süperstar bazlı shot-clock kullanımı; Grizzlies erken, Harden/Şengün geç; verim 59%→36% | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀 **Basketball — Lineup Optimizasyonu** | En iyi/kötü 5'li net rating; az kullanılan cevherler vs fazla kullanım (2024-25) | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀 **Basketball — Win Probability** | Skor farkı×kalan süreden canlı kazanma olasılığı (lojistik, AUC 0.86); geri dönüş eğrileri | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀🇹🇷 **Basketball — EuroLeague Efficiency** | Off/def verim + Four Factors; Efes verim elifi (2.) ama 6., Fenerbahçe kazanıyor (2024-25) | EuroLeague API | ✅ **Tamamlandı** |
| ⚾ **Baseball — Elo Güç Reytingi** | Maç-maç Elo; sezon gidişat + tahmin doğrulama (ev-baseline'ı geçer, r=0.95) | MLB Stats API | ✅ **Tamamlandı** |
| ⚾ **Baseball — Pitch-Clock Etkisi** | 2023 kural doğal deneyi: maç −28 dk, çalma +%50, ofans sabit | MLB Stats API | ✅ **Tamamlandı** |
| ⚾🎲 **Baseball — Playoff Monte Carlo** | Elo'dan postseason simülasyonu (20k); Brewers %19.8 favori, kısa seri belirsizliği | MLB Stats API + Elo | ✅ **Tamamlandı** |
| ⚾📊 **Baseball — True Talent (Bayes)** | Empirical Bayes shrinkage: küçük örneklem .400'ü düzelt; Judge gerçek zirve | MLB Stats API | ✅ **Tamamlandı** |
| ⚾📈 **Baseball — Trend Tahmini (ARIMA)** | Strikeout çağı 2000-2025 + ARIMA öngörü; %16.5→%23.4 zirve→plato | MLB Stats API | ✅ **Tamamlandı** |
| 🏈 **NFL — Alıcı Değeri (Air/YAC)** | aDOT vs YAC arketipleri, EPA/target; Nacua en verimli, RB'ler YAC kralı | nflverse (nfl_data_py) | ✅ **Tamamlandı** |
| 🏀🇹🇷 **EuroLeague — Oyuncu Değeri (PIR)** | PIR / 40-dk verim / hacim×TS%; Vezenkov lider, Hayes-Davis Türk kulüpleri başı | EuroLeague API | ✅ **Tamamlandı** |
| 🏀 **NBA — Hustle Index** | 6 çaba metriği (deflection/screen/box-out…) z-skor bileşik; Şengün lider | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| ⚽⏱️ **Football — CL Topun Oyunda Kalma** | 15 CL finali: efektif oyun süresi (~%63) + durak yapısı (faul/taç en çok) | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚾🇯🇵 **NPB — Takım Verimi (Pythagorean)** | Japon beyzbolu 12 takım: averaj→beklenen galibiyet, şans; Hawks +217 | npb.jp | ✅ **Tamamlandı** |
| ⚾🇯🇵 **NPB — Lig Stili (Small-ball)** | Seri vs Pasifik + NPB vs MLB: bant %8× fazla, güç yarısı, temas fazla | npb.jp + MLB API | ✅ **Tamamlandı** |
| 🏀🇯🇵 **B.League — Lig Verimi** | 26 Japon takımı off/def rating; Nagasaki lider, Kyoto zayıf (−9.1) | RealGM (in-app browser) | ✅ **Tamamlandı** |

## Ortam

Tüm modüller portfolyo kökündeki tek bir sanal ortamı paylaşır:

```
analytics-portfolio/
├── .venv/                 # Python 3.12 sanal ortamı (paylaşımlı)
├── baseball/              # ✅ MLB xwOBA şanslı/şanssız vurucular
├── mlb-bat-tracking/      # ✅ MLB 2026 bat tracking (savırma hızı → güç/temas)
├── mlb-pitcher-luck/      # ✅ MLB 2026 atıcı ERA vs xERA (şans/regresyon)
├── mlb-fielding-oaa/      # ✅ MLB 2026 savunma (Outs Above Average)
├── basketball/            # ✅ NBA eFG şut analizi
├── basketball-lakers/     # ✅ Lakers LeBron & Dončić on/off
├── lakers-shot-profile/   # ✅ Lakers şut profili & savunma (bölge bazlı)
├── sengun-deep-dive/      # ✅ Alperen Şengün derinlemesine
├── nba-player-archetypes/ # ✅ Oyuncu arketipleri (k-means/PCA)
├── nba-shot-selection/    # ✅ Şut seçimi & 3P devrimi
├── nba-clutch/            # ✅ Clutch: reputation vs reality
├── nba-aging-curves/      # ✅ Yaşlanma eğrileri (delta method, 12 sezon)
├── nba-shot-clock/        # ✅ Şut saati kullanım index'i (takım+süperstar)
├── nba-lineups/           # ✅ 5'li lineup optimizasyonu
├── nba-win-prob/          # ✅ Canlı win probability modeli
├── euroleague-vs-nba/     # ✅ NBA vs EuroLeague stil
├── euroleague-efficiency/ # ✅ EuroLeague verim + Four Factors (Türk ekipleri)
├── mlb-elo/               # ✅ MLB Elo güç reytingi
├── mlb-pitch-clock/       # ✅ MLB pitch-clock (2023) etkisi
├── mlb-playoff-sim/       # ✅ Playoff Monte Carlo (Elo tabanlı)
├── mlb-true-talent/       # ✅ Empirical Bayes true-talent
├── mlb-trends-forecast/   # ✅ ARIMA lig trend tahmini
├── npb-team-efficiency/   # ✅ NPB (Japon beyzbol) Pythagorean
├── npb-league-style/      # ✅ NPB small-ball (Seri/Pasifik, NPB vs MLB)
├── nfl-receiving/         # ✅ NFL alıcı değeri (air/YAC)
├── nba-hustle/            # ✅ NBA hustle index
├── euroleague-players/    # ✅ EuroLeague oyuncu değeri (PIR)
├── bleague-efficiency/    # ✅ B.League lig-geneli verim
├── football-ball-in-play/ # ✅ CL topun oyunda kalma süresi
├── kyoto-hannaryz/        # ✅ B.League takım analizi (Japonca)
├── nfl-qb-epa/            # ✅ NFL QB EPA/CPOE (4. branş)
├── nfl-4th-down/          # ✅ NFL 4. down karar analizi (EPA)
├── mlb-pitch-prediction/  # ✅ MLB atış türü tahmini (RF sınıflandırma)
├── mlb-pythagorean/       # ✅ MLB Pythagorean (şans vs beceri)
├── nba-hot-hand/          # ✅ NBA hot-hand hipotez testi
├── nba-similarity/        # ✅ NBA benzer oyuncu motoru (kNN+PCA)
├── football/              # ✅ WC2022/WC2026/EURO2024(gol,xA,pas ağı,xT,kaleci)/Galatasaray(+Osimhen/assist)/Barış Alper (GS)
├── football-penalties/    # ✅ Penaltı mekansal analizi (5 turnuva)
├── osimhen-impact/        # ⭐ İMZA: Osimhen nedensel etki (bootstrap/permütasyon/Poisson)
├── mlb-woba-forecast/     # ⭐ İMZA: wOBA tahmin modeli (zaman-bazlı CV)
├── warehouse/             # 🛠️ ETL → data marts (SQL + Tableau kaynağı)
├── sql/                   # 🛠️ PostgreSQL şema + yükleme + analitik sorgular
├── tableau/               # 🛠️ .hyper extract + dashboard planı
└── README.md              # bu dosya
```

Her modülün kendi `README.md`, `requirements.txt` ve `SOURCES.md` dosyası vardır.

## Tasarım İlkeleri

1. **Gerçek veri** — sadece kamuya açık, resmi/otoriter kaynaklar.
2. **Tekrar üretilebilirlik** — rapordaki her sayı ve grafik koddan otomatik gelir.
3. **Şablon tutarlılığı** — baseball modülü referans şablondur; basketball ve
   football aynı kalite ve yapıda üretilecektir.
4. **İş odaklı çıkarım** — her analiz "ne yapmalı?" sorusuna somut yanıt verir.

---
*50 analiz tamamlandı — **beyzbol (5):** xwOBA vurucu, bat tracking, atıcı ERA/xERA,
atış cephanesi, plate discipline; **basketbol (8):** eFG, Lakers on/off, Lakers şut profili,
Şengün, oyuncu arketipleri, şut seçimi/3P devrimi, NBA vs EuroLeague, 京都ハンナリーズ B.League;
**futbol (7):** WC2022 xG, WC2026, EURO2024 gol, Galatasaray (sezon+Osimhen+assist),
EURO2024 xA, İspanya pas ağı.*
