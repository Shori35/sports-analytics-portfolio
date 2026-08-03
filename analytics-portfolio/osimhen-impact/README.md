# ⭐🔴🟡 SIGNATURE — Victor Osimhen'in Nedensel Etkisi (İstatistiksel Çıkarım)

**İmza proje.** Galatasaray'ın 2025-26 Süper Lig'de Osimhen'li (22 maç) vs Osimhen'siz (12 maç)
hücum üretimini kıyaslayan betimleyici on/off analizini, bir veri analistinin sorması gereken
**zor soruya** taşır:

> "Bu fark **gerçek mi** (ona atfedilebilir mi), yoksa yalnızca 12 maçlık gürültü mü?"

Bu proje, portfolyonun **istatistiksel titizlik + çıkarım** direğini gösterir (Beyzbol tahmin
modeli projesi ise **tahmin** direğini — ikisi analitiğin iki temel becerisi).

## 🔬 Yöntem
1. **Bootstrap %95 güven aralıkları** — her on/off farkı için (20,000 yeniden örnekleme).
2. **Permütasyon testi** — on/off etiketleri rastgele karıştırılıp gözlenen fark şansa karşı test edilir.
3. **Poisson regresyonu** — takım golü ~ Osimhen + ev sahibi; ev avantajı kontrol edilir (IRR).
4. **Gol ayrıştırması** — Gol = Şut × Dönüşüm: etki *yaratımda* mı *bitiricilikte* mi?

## 📌 Ana Bulgular (dürüst sonuç)
- **Nokta tahminleri net şekilde Osimhen lehine:** golde **+%36**, dönüşümde +%26, puanda +%28.
- **Ama istatistiksel olarak kanıtlanmadı:** tüm metriklerde bootstrap %95 GA sıfırı kesiyor,
  permütasyon p-değerleri 0.17–0.60. **12 maçlık örneklem "şans değil" demeye yetmiyor.**
- **Etki bitiricilikte:** şut sayısı neredeyse aynı (+%8, p=0.60), hatta topa sahiplik onsuz
  daha yüksek → eksik olan *yaratım değil, gol atma*.
- **Ev kontrolünden sonra da:** Poisson IRR ×1.30 [0.79, 2.14], p=0.30 — pozitif ama ×1'i içeriyor.
- **Karar çıkarımı:** 12 maçlık düşüşe dayanarak büyük transfer/maaş kararı vermek riskli;
  sinyal zayıf, ek veriyle güncellenmeli. **"Bilinmeyeni bilinmez göstermek"** analizin değeridir.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe osimhen-impact\01_analyze.py   # bootstrap+permütasyon+Poisson → fig/fig1-4 + results
.venv\Scripts\python.exe osimhen-impact\02_report.py    # → report/osimhen_impact_report.pdf
```
> Ham veriyi `../football/galatasaray/data/` içinden okur (fikstür, şut for/against, Osimhen maç logu).

## 📊 Grafikler
1. **fig1_effects_ci** — relatif farklar + bootstrap %95 GA (hepsi sıfırı kesiyor).
2. **fig2_permutation** — permütasyon boş dağılımı + gözlenen değer (görsel hipotez testi).
3. **fig3_decomposition** — Gol = Şut × Dönüşüm; fark dönüşümde.
4. **fig4_poisson_irr** — ev kontrollü Poisson IRR (Osimhen + ev sahibi).

## ⚠️ Sınırlamalar
Maç-seviyesi on/off gerçek randomizasyon değil (yarı-deneysel); rakip kalitesi/sakatlık bağlamı
tam kontrol edilmedi (yalnız ev). En büyük kısıt: **12 maçlık örneklem**. Dakika-bazlı saha
içi/dışı verisi yok. *Detay: SOURCES.md*
