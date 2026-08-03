# ⚽🥅 Penalty Placement & Conversion (Spatial)

Penaltı 1'e 1 psikolojik savaştır; **nereye nişan alındığı** sonucu büyük ölçüde belirler. Bu
analiz 5 turnuvadan 272 penaltının **kaledeki varış noktasını** (yatay × yükseklik) mekansal
olarak haritalar ve bölgeye göre gol oranını hesaplar. (Mekansal analiz tekniği.)

## 📌 Ana Bulgular
- **Genel gol oranı %68, isabet %94.** Seri (shootout) %67 ile maç-içi %69 neredeyse aynı.
- **Kıcı köşe & alçak tercih ediliyor:** yatayda sol %48 / sağ %41'e karşı **merkez sadece %11**;
  yükseklikte alçak %71. Kalecinin ulaşamadığı köşe standart taktik.
- **En çok gol: üst köşe** (sol-üst %89) — kaleci neredeyse ulaşamaz (ama direkten kaçırma riski).
- **Merkez az seçiliyor ama etkili:** merkez-alçak gol oranı yüksek (kaleci zıpladığı için), fakat
  az deneniyor → "ortayı tutturmak cesaret ister" psikolojisi.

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

## ⚠️ Sınırlamalar
Varış noktası topun ulaştığı yerdir, kıcının **niyeti** değil (kaçıran = nişan sapmış). Kalecinin
zıpladığı yön / kıcının ayak tercihi kırılımı sınırlı. Seri ve maç-içi penaltılar birleştirildi
(psikolojik bağlam farklı olabilir). Yön sabit-kamera referansı. *Detay: SOURCES.md*
