# Veri Kaynakları ve Referanslar — MLB True-Talent (Empirical Bayes)

## Birincil Veri Kaynağı
- **MLB Stats API** (resmi): `stats?stats=season&season=2025&group=hitting&playerPool=All&sportId=1`
  → her oyuncunun hits (H) ve atBats (AB). AB≥1 olanlar (`data/hitters_2025.csv`, 673 oyuncu).

## Yöntem: Empirical Bayes (Beta-Binomial)
- **Prior kestirimi:** regülasyon oyuncuları (AB≥300) ortalama dağılımına **moment yöntemiyle**
  Beta uydurulur: `α = m·(m(1−m)/v − 1)`, `β = (1−m)·(m(1−m)/v − 1)` (m=ortalama, v=varyans).
- **Posterior (shrinkage):** her oyuncu için `tahmin = (H+α)/(AB+α+β)`. Az AB → prior ortalamaya
  yakın; çok AB → ham ortalamaya yakın. Çekim "gücü" ≈ α+β AB.
- **Güven aralığı:** Beta(H+α, AB−H+β) dağılımının %5–%95 kuantilleri (scipy.stats.beta.ppf).

## Metrik Tanımları
- **Ham ortalama:** H/AB. **Gerçek yetenek (shrunk):** posterior ortalama.
- **Kayma (shift):** shrunk − ham (az AB'de büyük).

## Önemli Sınırlar
- Batting average yeteneğin **bir kısmıdır** (OBP/SLG/wOBA ayrı hikaye).
- Prior o sezonun regülasyon oyuncularından kestirildi (tüm popülasyon değil); tüm oyuncular tek
  ortak dağılımdan varsayıldı (pooling) → çok atipik oyuncu tipleri için gevşek yaklaşım.
- Tek sezon; oyuncu-içi zaman etkileri (yaş/sakatlık) modellenmedi.

## Referanslar
- David Robinson, "Introduction to Empirical Bayes" (batting average örneği).
- Efron & Morris; Beta-Binomial conjugate model. MLB Stats API: https://statsapi.mlb.com/
