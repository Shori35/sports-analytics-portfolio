# ⭐🔴🟡 SIGNATURE (v2) — Victor Osimhen'in Nedensel Etkisi (İstatistiksel Çıkarım)

**İmza proje.** Galatasaray'ın 2025-26 Süper Lig'de Osimhen'li (22 maç) vs Osimhen'siz (12 maç)
hücum üretimini kıyaslayan betimleyici on/off analizini, bir veri analistinin sorması gereken
**zor soruya** taşır:

> "Bu fark **gerçek mi** (ona atfedilebilir mi), yoksa yalnızca 12 maçlık gürültü mü?"

Bu proje, portfolyonun **istatistiksel titizlik + çıkarım** direğini gösterir (Beyzbol tahmin
modeli projesi ise **tahmin** direğini — ikisi analitiğin iki temel becerisi).

### 🆕 v2 güçlendirmeleri (profesyonel review sonrası)
Maç-seviyesi kıyas, tasarım gereği güçsüzdü. v2 dört eksiği kapatır:
1. **Dakika-bazlı on/off (asıl yükseltme):** 22 vs 12 maç ortalaması yerine, her takım-dakikasını
   Osimhen'in "sahada / sahada değil" (ilk 11 / oyuna giriş dakikaları) diye bölüp, o bölümlerde
   **atılan golleri** sayarız → örneklem 34 maç ortalaması değil, **77 gol olayı** olur (çok daha yüksek güç).
   Yenilen goller (30) de dakikasıyla var → **savunma placebo** kontrolü (striker savunmayı etkilememeli).
2. **Rakip gücü kontrolü:** her rakibin **final lig puanı** modele girer (Osimhen'siz maçlar daha mı zorlu rakibe karşıydı?).
3. **Çoklu-test düzeltmesi:** 6 metriğin permütasyon p-değerlerine **Benjamini-Hochberg FDR**.
4. **Overdispersion:** Pearson dağılım oranı + **quasi-Poisson** (dağılıma dayanıklı) GA.

## 🔬 Yöntem
- **Bootstrap %95 GA** (20,000 örnekleme) + **permütasyon testi** (FDR düzeltmeli) — her on/off farkı için.
- **Dakika-bazlı Poisson oran modeli** (露出/exposure offset) + **koşullu binom** kesin rate-ratio testi.
- **Rakip + ev kontrollü Poisson GLM** (IRR) + **quasi-Poisson** overdispersion kontrolü.
- **Gol ayrıştırması** — Gol = Şut × Dönüşüm: etki *yaratımda* mı *bitiricilikte* mi?

## 📌 Ana Bulgular (dürüst sonuç)
- **Yön her yöntemde tutarlı ve pozitif:** maç ortalaması golde **+%36**; **dakika-bazlı** hücum
  oranı **×1.24** (2.48 vs 2.00 gol/90, p=0.36) — daha yüksek güçle aynı yön.
- **Etki yalnız hücumda (placebo):** dakika-bazlı **yenilen** gol oranı ×0.91 (p=0.86) → düz.
  Striker'da savunmanın kımıldamaması, hücum farkının rastlantı olmadığına kanıt.
- **Rakip kontrolü etkiyi BÜYÜTÜYOR:** Osimhen **daha güçlü rakiplere** karşı oynamış (ort. puan
  46.3 vs 40.5) → naif kıyas onu *aleyhine* yanlıymış. Rakip+ev kontrollü Poisson: **×1.45**
  [0.88, 2.39], p=0.15 (önceki ×1.30'dan yüksek). Rakip gücü de anlamlı (×0.76/+1SD, p=0.036).
- **Yine de anlamlılığın bir adım gerisinde:** tüm %95 GA sınırı (×1 / 0) kesiyor, FDR sonrası
  anlamlı yok; overdispersion yok (0.67), quasi-Poisson'da p=0.077 (sınırda). **12 maçlık örneklem
  "şans değil" demeye hâlâ yetmiyor** — sonuç sağlam.
- **Etki bitiricilikte:** şut sayısı neredeyse aynı (+%8), fark dönüşümde → eksik *yaratım değil, gol atma*.
- **Karar çıkarımı:** sinyal yön olarak güçlendi ama büyük transfer/maaş kararı için hâlâ zayıf;
  ek veriyle güncellenmeli. **"Bilinmeyeni bilinmez göstermek"** analizin değeridir.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe osimhen-impact\00_fetch_opponents.py  # final lig tablosu (rakip gücü) → data/
.venv\Scripts\python.exe osimhen-impact\01_analyze.py          # dakika-bazlı+bootstrap+permütasyon+rakip-Poisson → fig1-5
.venv\Scripts\python.exe osimhen-impact\02_report.py           # → report/osimhen_impact_report.pdf
```
> Ham veriyi `../football/galatasaray/data/` içinden okur (fikstür, şut for/against, **gol logu
> dakikalı**, Osimhen maç logu); rakip gücünü final lig tablosundan (Wikipedia, veriyle tutarlılığı doğrulandı).

## 📊 Grafikler
1. **fig1_effects_ci** — relatif farklar + bootstrap %95 GA + FDR p-değerleri.
2. **fig2_permutation** — permütasyon boş dağılımı + gözlenen değer (görsel hipotez testi).
3. **fig3_decomposition** — Gol = Şut × Dönüşüm; fark dönüşümde.
4. **fig4_poisson_irr** — rakip+ev kontrollü Poisson IRR (Osimhen + ev + rakip gücü).
5. **fig5_minute_level** 🆕 — dakika-bazlı on/off: hücum oranı (etki) vs savunma oranı (placebo).

## ⚠️ Sınırlamalar
On/off yarı-deneyseldir (gerçek randomizasyon değil); rakip gücü ve ev kontrol edildi ama sakatlık
bağlamı/taktik/kadro değişimi tam değil. Dakika-bazlı sahada-olma aralıkları **kesin değil**, maç
başına "ilk 11/giriş + oynanan dakika"dan tahmin edilir. En büyük kısıt hâlâ: **12 maçlık örneklem**.
*Detay: SOURCES.md*
