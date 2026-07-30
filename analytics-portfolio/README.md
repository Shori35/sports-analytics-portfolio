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
| ⚽ **Football** | — (planlandı) | StatsBomb açık verisi / FBref | ⏳ Sırada (ertelendi) |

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
├── football/              # (ertelendi)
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
*5 modül tamamlandı (baseball, basketball eFG, Lakers on/off, NBA vs EuroLeague,
京都ハンナリーズ B.League). Football modülü (StatsBomb / FBref) istendiğinde
aynı şablonla üretilebilir.*
