# 🏀 NBA 2024-25 Hustle Analysis — the "Dirty Work" Index

Sayı/asiste yansımayan ama maçı etkileyen **çaba oyunları**: deflection (pas kesme), contest
(şuta baskı), loose ball, charge aldırma, screen assist, box-out. Bu analiz bu 6 metriği
standartlaştırıp birleştiren bir **hustle index** ile "kirli işi" yapanları görünür kılar.
*(NBA konusu bana bırakıldı — intangibles.)*

## 📌 Ana Bulgular
- **Hustle index zirvesi:** **Şengün (11.3)**, Sabonis, Camara, Draymond Green, Jokić — ekran/box-out/
  baskıyı tek başına üstlenen big'ler önde.
- **Hustle role'e göre bölünür:** guard'lar deflection/loose ball, big'ler screen/box-out ile katkı verir.
- **Görünmeyen değer:** bu oyunlar box score'da yok ama ekran (takım sayısı yaratır) ve contest/
  deflection (rakip sayısını engeller) doğrudan sonuca etki eder.
- **Uygulama:** geleneksel statlarda hafife alınan "glue" (yapıştırıcı) oyuncuların değerini ölçer.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-hustle\01_fetch.py     # leaguehustlestatsplayer (nba_api)
.venv\Scripts\python.exe nba-hustle\02_analyze.py   # hustle index → fig/fig1-3 + results
.venv\Scripts\python.exe nba-hustle\03_report.py    # → report/nba_hustle_report.pdf
```

## 📊 Grafikler
1. **fig1_index** — hustle index (6 z-skor toplamı) ilk 15.
2. **fig2_type** — perimeter vs interior hustle (guard vs big tipi).
3. **fig3_categories** — 6 kategori için maç-başı liderler (2×3).

## ⚠️ Sınırlamalar
Hustle statları pozisyon/taktik/süreye bağlıdır (big'ler yapısal olarak daha çok ekran/box-out).
Bileşik index 6 metriğe eşit ağırlık verir (keyfi). Tek sezon. *Detay: SOURCES.md*
