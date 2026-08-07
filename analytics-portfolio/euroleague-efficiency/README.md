# 🏀🇹🇷 EuroLeague 2024-25 Team Efficiency (v2 — Four Factors Regresyonu)

Sıralama sonucu gösterir; gerçek güç **100 possession başına averaj (verim)** ile ölçülür. Bu analiz
tüm takımları hücum/savunma verimiyle değerlendirir, **Four Factors** ile ayrıştırır, Türk devleri
**Fenerbahçe Beko** + **Anadolu Efes**'i öne çıkarır.

### 🆕 v2 güçlendirmesi — hangi faktör kazandırıyor? (regresyon)
"Four Factors önemli" demek yetmez; **hangisi ne kadar** önemli, veriyle test edilmeli:
- **Standardize çoklu regresyon** (ORtg ~ 4 faktör): 4 faktör tek başına hücum veriminin
  **%94'ünü açıklıyor** (R²=0.94).
- Standartlaştırılmış katsayılar: **eFG% (β=+0.75, p<0.001) ≫ TOV% (−0.44, p<0.001) > OREB% (+0.16) ≈
  FT% (+0.14)** → Dean Oliver'ın klasik **40/25/20/15** ağırlıklandırmasının sırasını **veri doğruluyor**
  (n=18 az olduğu için alttaki 2 faktör sınırda anlamlı).
- Net rating ↔ gerçek galibiyet oranı **r=0.93** = yapı geçerliliği.

## 📌 Ana Bulgular
- **Efes = "verim elifi":** net rating **+6.3** (lig 2.si) ama sıralamada **6.** (yakın maç şansı).
- **Fenerbahçe "kazanmayı biliyor":** net +2.8 ile regular season **2.si**.
- **Hangi faktör:** eFG% açık ara en belirleyici, ardından top kaybı — "önce şutu vur, sonra topu kaybetme".
- **Lig yüksek-verimli & dengeli:** ortalama hücum/savunma ~115.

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
4. **fig4_four_factor_regression** 🆕 — standardize regresyon katsayıları (hangi faktör kazandırıyor + CI).

## ⚠️ Sınırlamalar
Possession tahmindir (Dean Oliver); savunma verimi için rakip poss ≈ kendi poss varsayıldı.
Regresyon yalnız hücum 4 faktörünü kullanır (bu veride savunma versiyonu yok); n=18 az → alt faktör
katsayıları belirsiz (CI geniş). Yalnız regular season, tek sezon. *Detay: SOURCES.md*
