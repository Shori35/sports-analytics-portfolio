# 🏀🇹🇷 EuroLeague 2024-25 Team Efficiency (Turkish Clubs Focus)

Sıralama sonucu gösterir; gerçek güç **100 possession başına averaj (verim)** ile daha iyi ölçülür.
Bu analiz EuroLeague 2024-25'te tüm takımları hücum/savunma verimiyle değerlendirir, kaynağını
**Four Factors** (eFG% · TOV% · OREB% · FT%) ile ayrıştırır ve Türk devleri **Fenerbahçe Beko** +
**Anadolu Efes**'i öne çıkarır.

## 📌 Ana Bulgular
- **Efes = "verim elifi":** Anadolu Efes net rating **+6.3** (lig 2.si) — ezici; ama sıralamada **6.**
  Verimi kadar sıralama gelmemiş (yakın maç şansı; gerçek güç üst sıra).
- **Fenerbahçe "kazanmayı biliyor":** net +2.8 sağlam verimle regular season **2.si** — verimin
  ötesinde sıralama; galibiyet dayanıklılığı.
- **Lig yüksek-verimli & dengeli:** ortalama hücum/savunma ~115 (kapalı lig → ortalama eşit).
- **Güç kaynağı:** Four Factors'ta Türk ekipleri şut verimiyle (eFG%) avantaj kuruyor; top kaybı/
  ribaundda takıma göre gelişim alanı var.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe euroleague-efficiency\01_fetch.py     # standings + traditional + advanced
.venv\Scripts\python.exe euroleague-efficiency\02_analyze.py   # verim + Four Factors → fig/fig1-3 + results
.venv\Scripts\python.exe euroleague-efficiency\03_report.py    # → report/euroleague_efficiency_report.pdf
```

## 📊 Grafikler
1. **fig1_efficiency_map** — hücum vs savunma verim haritası (Türk ekipleri kırmızı, boyut=galibiyet).
2. **fig2_net_ranking** — net rating sıralaması (Türk ekipleri kırmızı).
3. **fig3_four_factors** — Fenerbahçe & Efes vs lig ortalaması (dört faktör).

## ⚠️ Sınırlamalar
Possession tahmindir (Dean Oliver); savunma verimi için rakip poss ≈ kendi poss varsayıldı.
Yalnız regular season, tek sezon. Verim; rakip/fikstür bağlamını tam kontrol etmez. *Detay: SOURCES.md*
