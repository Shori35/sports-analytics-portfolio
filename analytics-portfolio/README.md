# 🏅 Spor Analitiği Portfolyosu

Üç branşta, **gerçek açık veriye** dayalı, **tamamen tekrar üretilebilir** analiz
modülleri. Her modül: Python pipeline + ham veri + grafikler + Japonca PDF rapor.

| Modül | Konu | Veri Kaynağı | Durum |
|-------|------|--------------|-------|
| ⚾ **Baseball** | xwOBA sapması → "şanslı/şanssız" vurucular (2025) + 2026 doğrulama | MLB Statcast (pybaseball) | ✅ **Tamamlandı** |
| 🏀 **Basketball** | Beklenen vs gerçek eFG% → şut seçimi & şut yapıcılığı (2024-25) + 2025-26 doğrulama | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀💜💛 **Basketball — Lakers On/Off** | LeBron & Dončić: 4 senaryoda Lakers hücum verimliliği (2025-26) + robustluk | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀🌍 **NBA vs EuroLeague** | İki ligin stil farkı: tempo/şut saati, atış seçimi, verimlilik, fiziksellik (2024-25) | stats.nba.com + EuroLeague API | ✅ **Tamamlandı** |
| 🏀🇯🇵 **京都ハンナリーズ (B.League)** | Kyoto Hannaryz 2025-26: hücum/savunma verimliliği, ligdeki zayıflıklar, nasıl gelişilir | RealGM (B.League) | ✅ **Tamamlandı** |
| ⚽ **Football — WC2022 (xG)** | Beklenen vs gerçek gol (G−xG, PK'siz) → bitiricilik beceri mi şans mı; grup→eleme kalıcılık | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽ **Football — WC2026 (xG'siz)** | Çansa yaratma × bitiricilik; başarı hangisiyle ilişkili? (xG yok → dönüşüm yaklaşımı) | FBref (soccerdata) | ✅ **Tamamlandı** |
| ⚽ **Football — EURO 2024 gol analizi** | Kapsamlı gol yapısı: ne zaman / nereden / nasıl + takım duran-top bağımlılığı | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽🔴🟡 **Football — Galatasaray 2025-26** | Süper Lig vs Şampiyonlar Ligi (iç sahada kral, Avrupa'da gerçeklik) **+ Osimhen ON/OFF** (LeBron on/off'un futbol versiyonu) | FBref (kullanıcı CSV export) | ✅ **Tamamlandı** |

## Ortam

Tüm modüller portfolyo kökündeki tek bir sanal ortamı paylaşır:

```
analytics-portfolio/
├── .venv/                 # Python 3.12 sanal ortamı (paylaşımlı)
├── baseball/              # ✅ tamamlandı — kendi README'sine bakın
├── basketball/            # ✅ tamamlandı (NBA eFG şut analizi)
├── basketball-lakers/     # ✅ tamamlandı (LeBron & Dončić on/off)
├── euroleague-vs-nba/     # ✅ tamamlandı (NBA vs EuroLeague stil)
├── kyoto-hannaryz/        # ✅ tamamlandı (B.League takım analizi, Japonca)
├── football/              # ✅ tamamlandı (WC2022 xG + WC2026 xG'siz finishing)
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
*9 analiz tamamlandı: baseball, basketball eFG, Lakers on/off, NBA vs EuroLeague,
京都ハンナリーズ B.League, football WC2022 (xG), WC2026 (xG'siz), EURO 2024 gol analizi
ve Galatasaray 2025-26. Üç branş da (beyzbol, basketbol, futbol) kapsanmıştır.*
