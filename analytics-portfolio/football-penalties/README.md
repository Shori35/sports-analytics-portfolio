# ⚽🥅 Penalty Placement & Conversion (v2) — Mekansal + Anlamlılık

Penaltı 1'e 1 psikolojik savaştır; **nereye nişan alındığı** sonucu büyük ölçüde belirler. Bu
analiz 5 turnuvadan 272 penaltının **kaledeki varış noktasını** (yatay × yükseklik) mekansal
olarak haritalar ve bölgeye göre gol oranını hesaplar.

### 🆕 v2 güçlendirmesi — "bu fark gerçek mi?"
Zone gol oranları çekici ama her zone'da n küçük (13-103). Hangi farkın gerçek olduğunu test ettim:
- **Wilson %95 CI** her zone'a → sadece **sol-üst köşe** (%89) güven aralığı genel çizgiyi (%68)
  net aşıyor; diğer zone farkları örtüşüyor (küçük örneklem).
- **Lojistik regresyon** (goal ~ yüksek + merkez): **yükseğe nişan almak anlamlı** (OR **2.26**,
  95%CI [1.21, 4.24], p=0.011) → gol oddsunu ~2 katına çıkarıyor. Global χ² p=0.019 (yerleşim önemli).
- **Çürütülen aşırı-yorumlar:** "merkez kötü" (OR 1.2, p=0.67) ve "shootout baskısı düşürür"
  (%67 vs %69, p=0.69) **istatistiksel olarak desteklenmiyor**.

## 📌 Ana Bulgular
- **Genel gol oranı %68, isabet %94.** Seri (%67) ile maç-içi (%69) farkı **anlamlı değil** (p=0.69).
- **Kıcı köşe & alçak tercih ediliyor:** merkez sadece %11 seçiliyor; alçak %71.
- **Yüksek = anlamlı avantaj** (OR 2.26, p=0.011); sol-üst köşe %89 tek başına anlamlı üstün.
- **"Merkez kötü" kanıtlanamıyor:** az seçiliyor ama gol oranı düşüklüğü örneklem gürültüsü içinde.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe football-penalties\01_fetch.py     # 5 turnuvadan penaltılar (StatsBomb, birkaç dk)
.venv\Scripts\python.exe football-penalties\02_analyze.py   # → fig/fig1-3 + data/results_pen.json
.venv\Scripts\python.exe football-penalties\03_report.py    # → report/football_penalties_report.pdf
```

## 📊 Grafikler
1. **fig1_placement** — kale çerçevesinde varış noktaları (yeşil gol / kırmızı kurtarış / gri auta).
2. **fig2_zone_conversion** — 6 bölgeye göre gol oranı ısı haritası.
3. **fig3_density** — varış noktası yoğunluğu (hexbin) — nereye nişan alınıyor.
4. **fig4_significance** 🆕 — zone gol oranları + Wilson %95 CI + lojistik (yüksek/merkez) + χ².

## ⚠️ Sınırlamalar
Varış noktası topun ulaştığı yerdir, kıcının **niyeti** değil (kaçıran = nişan sapmış). Kalecinin
zıpladığı yön / kıcının ayak tercihi kırılımı sınırlı. Seri ve maç-içi penaltılar birleştirildi
(fark anlamsız çıktı ama psikolojik bağlam farklı olabilir). Yön sabit-kamera referansı.
*Detay: SOURCES.md*
