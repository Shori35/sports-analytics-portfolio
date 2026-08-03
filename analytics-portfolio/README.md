# 🏅 Spor Analitiği Portfolyosu

Üç branşta, **gerçek açık veriye** dayalı, **tamamen tekrar üretilebilir** analiz
modülleri. Her modül: Python pipeline + ham veri + grafikler + Japonca PDF rapor.

| Modül | Konu | Veri Kaynağı | Durum |
|-------|------|--------------|-------|
| ⚾ **Baseball** | xwOBA sapması → "şanslı/şanssız" vurucular (2025) + 2026 doğrulama | MLB Statcast (pybaseball) | ✅ **Tamamlandı** |
| ⚾ **Baseball — Bat Tracking 2026** | Savırma hızı → güç mü şans mı; "blast" (hız×isabet) üretimi öngörür (r=0.68) | Baseball Savant / Statcast | ✅ **Tamamlandı** |
| ⚾ **Baseball — Atıcı Şans/Regresyon 2026** | ERA vs xERA: şanslı/şanssız atıcılar, gerçek elit (regresyon adayları) | Baseball Savant / Statcast | ✅ **Tamamlandı** |
| 🏀 **Basketball** | Beklenen vs gerçek eFG% → şut seçimi & şut yapıcılığı (2024-25) + 2025-26 doğrulama | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀💜💛 **Basketball — Lakers On/Off** | LeBron & Dončić: 4 senaryoda Lakers hücum verimliliği (2025-26) + robustluk | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀💜💛 **Basketball — Lakers Şut Profili & Savunma** | Bölge bazlı attığı vs verdiği şutlar (rim/mid/3P), lig kıyası (2025-26) | stats.nba.com (nba_api) | ✅ **Tamamlandı** |
| 🏀🌍 **NBA vs EuroLeague** | İki ligin stil farkı: tempo/şut saati, atış seçimi, verimlilik, fiziksellik (2024-25) | stats.nba.com + EuroLeague API | ✅ **Tamamlandı** |
| 🏀🇯🇵 **京都ハンナリーズ (B.League)** | Kyoto Hannaryz 2025-26: hücum/savunma verimliliği, ligdeki zayıflıklar, nasıl gelişilir | RealGM (B.League) | ✅ **Tamamlandı** |
| ⚽ **Football — WC2022 (xG)** | Beklenen vs gerçek gol (G−xG, PK'siz) → bitiricilik beceri mi şans mı; grup→eleme kalıcılık | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽ **Football — WC2026 (xG'siz)** | Çansa yaratma × bitiricilik; başarı hangisiyle ilişkili? (xG yok → dönüşüm yaklaşımı) | FBref (soccerdata) | ✅ **Tamamlandı** |
| ⚽ **Football — EURO 2024 gol analizi** | Kapsamlı gol yapısı: ne zaman / nereden / nasıl + takım duran-top bağımlılığı | StatsBomb Open Data | ✅ **Tamamlandı** |
| ⚽🔴🟡 **Football — Galatasaray 2025-26** | Süper Lig vs UCL (iç sahada kral, Avrupa'da gerçeklik) **+ Osimhen ON/OFF** + **gol yaratım ağı** (assist network) | FBref (kullanıcı CSV export) | ✅ **Tamamlandı** |

## Ortam

Tüm modüller portfolyo kökündeki tek bir sanal ortamı paylaşır:

```
analytics-portfolio/
├── .venv/                 # Python 3.12 sanal ortamı (paylaşımlı)
├── baseball/              # ✅ MLB xwOBA şanslı/şanssız vurucular
├── mlb-bat-tracking/      # ✅ MLB 2026 bat tracking (savırma hızı → güç/temas)
├── mlb-pitcher-luck/      # ✅ MLB 2026 atıcı ERA vs xERA (şans/regresyon)
├── basketball/            # ✅ NBA eFG şut analizi
├── basketball-lakers/     # ✅ Lakers LeBron & Dončić on/off
├── lakers-shot-profile/   # ✅ Lakers şut profili & savunma (bölge bazlı)
├── euroleague-vs-nba/     # ✅ NBA vs EuroLeague stil
├── kyoto-hannaryz/        # ✅ B.League takım analizi (Japonca)
├── football/              # ✅ WC2022 xG + WC2026 + EURO2024 + Galatasaray (+Osimhen/assist)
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
*13 analiz tamamlandı — beyzbol: xwOBA vurucu, bat tracking, atıcı ERA vs xERA;
basketbol: eFG, Lakers on/off, Lakers şut profili, NBA vs EuroLeague, 京都ハンナリーズ
B.League; futbol: WC2022 xG, WC2026, EURO 2024 gol analizi, Galatasaray (sezon +
Osimhen on/off + assist ağı).*
