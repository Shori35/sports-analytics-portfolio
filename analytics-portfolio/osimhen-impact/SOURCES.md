# Veri Kaynakları ve Referanslar — Osimhen Causal Impact (Signature)

## Birincil Veri Kaynağı
- **FBref (Sports Reference) — Galatasaray 2025-26 Süper Lig**, kullanıcı CSV export'u.
  Veri `../football/galatasaray/data/` altında (Galatasaray modülüyle paylaşımlı):
  | Dosya | İçerik |
  |-------|--------|
  | `raw_fixtures.csv` | maç maç: tarih, ev/dep, sonuç, GF, GA, topa sahiplik, rakip |
  | `raw_shooting.csv` | maç maç şut/isabet (For Galatasaray + Against Galatasaray) |
  | `raw_osimhen_matchlog.csv` | Osimhen'in maç logu (hangi maçlarda oynadı, dk, gol, asist, şut) |
- 34 Süper Lig maçı: Osimhen 22'sinde oynadı (ON), 12'sini kaçırdı (OFF) — maç-seviyesi split.

## Yöntem: İstatistiksel Çıkarım
- **Metrikler:** gol/maç, şut/maç, dönüşüm (GF/Sh), puan/maç, topa sahiplik, yenen şut/maç.
- **Bootstrap %95 GA:** her grubu bağımsız yeniden örnekleyip (20,000 kez) farkın dağılımı;
  %2.5–%97.5 persentil. Mutlak ve relatif (%) olarak.
- **Permütasyon testi:** ON/OFF etiketleri (22/12) rastgele yeniden atanıp fark yeniden
  hesaplanır (20,000 kez) → gözlenen farkın çift-taraflı p-değeri (boş hipotez: Osimhen etkisiz).
- **Poisson GLM (statsmodels):** `GF ~ ON + Home`; `exp(coef)` = insidans oran oranı (IRR).
  Ev sahibi oranı ON'da %55, OFF'ta %42 olduğu için ev avantajı kontrol edildi.
- **Ayrıştırma:** Gol = Şut × Dönüşüm → hangi bileşenin farkı taşıdığı.

## Metrik Tanımları
- **Dönüşüm (conversion):** gol / şut. **Puan/maç:** W=3, D=1, L=0.
- **IRR (insidans oran oranı):** Poisson'da `exp(katsayı)`; ×1 = etki yok.
- **p (permütasyon):** gözlenen ≥ boş dağılımdaki farkın olasılığı (çift taraflı).

## Önemli Sınırlar
- **Nedensellik:** maç-seviyesi on/off **yarı-deneyseldir**, gerçek randomizasyon değil.
  Rakip kalitesi, sakatlık bağlamı, taktik değişimi tam kontrol edilmedi (yalnız ev sahibi).
- **Küçük örneklem:** 12 kaçırılan maç → geniş güven aralıkları, düşük güç. Sonuçlar betimleyici
  yön + belirsizliktir; kesin nedensel iddia değildir.
- **Dakika-bazlı yok:** oyuncunun sahada/dışında olduğu dakikalar değil, maç birimi kullanıldı.
- **xG yok:** Süper Lig için FBref xG sağlamıyor → dönüşüm (GF/Sh) fiili sayımdır, şans kalitesi değil.

## Referanslar
- Bootstrap & permütasyon: Efron & Tibshirani, "An Introduction to the Bootstrap".
- Poisson regresyon (sayım verisi): statsmodels GLM. FBref: https://fbref.com/
