# Veri Kaynakları ve Referanslar — Osimhen Causal Impact (Signature)

## Birincil Veri Kaynağı
- **FBref (Sports Reference) — Galatasaray 2025-26 Süper Lig**, kullanıcı CSV export'u.
  Veri `../football/galatasaray/data/` altında (Galatasaray modülüyle paylaşımlı):
  | Dosya | İçerik |
  |-------|--------|
  | `raw_fixtures.csv` | maç maç: tarih, ev/dep, sonuç, GF, GA, topa sahiplik, rakip |
  | `raw_shooting.csv` | maç maç şut/isabet (For Galatasaray + Against Galatasaray) |
  | `raw_goallogs.csv` | **dakikalı gol logu**: atılan (77) + yenilen (30) goller, dakika/skorer/asist |
  | `raw_osimhen_matchlog.csv` | Osimhen'in maç logu (ilk 11/giriş, oynanan dk, gol, asist, şut) |
- **Rakip gücü:** `data/superlig_2025_26_table.csv` — final Süper Lig tablosu (Wikipedia, `00_fetch_opponents.py`).
  Doğrulandı: tablodaki Galatasaray (77 puan, 77-30, +47) veri setiyle **birebir** tutuyor → tutarlı.
- 34 Süper Lig maçı: Osimhen 22'sinde oynadı (ON), 12'sini kaçırdı (OFF).

## Yöntem: İstatistiksel Çıkarım (v2)
- **Metrikler (maç-seviyesi):** gol/maç, şut/maç, dönüşüm (GF/Sh), puan/maç, topa sahiplik, yenen şut/maç.
- **Bootstrap %95 GA:** her grubu bağımsız yeniden örnekleyip (20,000 kez) farkın dağılımı (mutlak+relatif).
- **Permütasyon testi + FDR:** ON/OFF etiketleri (22/12) 20,000 kez yeniden atanır → çift-taraflı p;
  6 metriğe **Benjamini-Hochberg FDR** çoklu-test düzeltmesi.
- **🆕 Dakika-bazlı on/off (asıl güçlendirme):** Osimhen'in sahada-olma aralığı her maç için
  `ilk 11 → (0, oynanan dk]`, `giriş → [90−dk, 90]` diye tahmin edilir. Her golün dakikası bu
  aralığa düşüyorsa "sahada", değilse "değil". Kaçırdığı 12 maç tümüyle "değil". Sonra:
  - **露出/exposure offset'li Poisson oran modeli:** gol/90 = (sahada goller / sahada dakika)×90.
  - **rate-ratio %95 GA:** `exp(logRR ± 1.96·√(1/g_on + 1/g_off))` (iki Poisson sayımı).
  - **kesin p:** koşullu **binom testi** (H0: oranlar eşit → bölünme ∝ maruz kalma).
  - Aynı yöntem **yenilen** gole de uygulanır → **savunma placebo** (striker savunmayı etkilememeli).
- **🆕 Rakip+ev kontrollü Poisson GLM:** `GF ~ ON + Home + opp_pts_z`; `exp(coef)` = IRR.
  Rakip final puanı standardize edilir. Balans: Osimhen'li maçlarda ort. rakip puanı 46.3 vs 40.5.
- **🆕 Overdispersion:** Pearson χ²/df dağılım oranı + `scale='X2'` **quasi-Poisson** (dağılıma dayanıklı GA).
- **Ayrıştırma:** Gol = Şut × Dönüşüm → hangi bileşenin farkı taşıdığı.

## Metrik Tanımları
- **Dönüşüm:** gol/şut. **Puan/maç:** W=3, D=1, L=0. **IRR:** `exp(katsayı)`; ×1 = etki yok.
- **RR (rate ratio):** dakika-bazlı oran oranı (sahada/değil), maruz-kalma düzeltmeli.
- **p (permütasyon/binom):** gözlenen ≥ boş dağılım olasılığı (çift taraflı). **FDR:** çoklu-test düzeltmeli p.

## Önemli Sınırlar
- **Nedensellik:** on/off **yarı-deneyseldir**, gerçek randomizasyon değil. Rakip gücü + ev kontrol
  edildi; sakatlık bağlamı, taktik, kadro değişimi tam değil.
- **Dakika-bazlı yaklaşım:** sahada-olma aralıkları maç başına "ilk 11/giriş + oynanan dk"dan **tahmin**;
  kesin oyuncu-değişikliği dakikası değil. Roşta zamanı (45+X, 90+X) yarı sonuna yuvarlandı.
  Gol sayıları (atılan 77 / yenilen 30) fikstür GF/GA ile tutarlı.
- **Küçük örneklem:** 12 kaçırılan maç → düşük güç. Dakika-bazlı güç artırdı ama kesin nedensel iddia yok.
- **xG yok:** Süper Lig için FBref xG sağlamıyor → dönüşüm fiili sayımdır, şans kalitesi değil.
- **Rakip puanı endojenlik:** final puan, rakibin Gala'ya karşı maçlarını da içerir (34'te 2 maç, ihmal edilebilir).

## Referanslar
- Bootstrap & permütasyon: Efron & Tibshirani, "An Introduction to the Bootstrap".
- İki Poisson oranı karşılaştırma (koşullu binom): standart epidemiyoloji/rate-ratio yöntemi.
- Poisson/quasi-Poisson GLM, BH-FDR: statsmodels. FBref: https://fbref.com/ ; Wikipedia (lig tablosu).
