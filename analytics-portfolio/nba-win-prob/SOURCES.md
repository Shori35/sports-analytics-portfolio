# Veri Kaynakları ve Referanslar — NBA Win Probability

## Birincil Veri Kaynağı
- **stats.nba.com**, `nba_api`:
  - `leaguegamelog` (2024-25 Team) → her maçın ev/deplasman takımı, skoru, sonucu (1,225 maç).
  - `playbyplayv3` → örneklenen **180 maç** için her aksiyonun `clock` (ISO süre), `period`,
    `scoreHome`, `scoreAway`. → 22,893 oyun-durumu (`data/states.csv`).

## Yöntem
- **Kalan süre:** period ≤ 4 için `(4−period)×720 + period_kalan_sn`; OT son periyot gibi.
- **Özellikler:** `margin` (ev−dep), `margin/√(kalan_sn+1)` (**zaman-kaldıraç**: geç saatte fark
  daha değerli), `√(kalan_sn+1)`.
- **Model:** scikit-learn LogisticRegression → `P(ev galibiyeti)`.
- **Bölme:** **maç bazında** %75 train / %25 test (aynı-maç sızıntısı yok).
- **Değerlendirme:** Brier, AUC, isabet (WP>0.5), kalibrasyon (10 kova: tahmin vs gerçek).
- **Geri dönüş:** her maçta kazananın gördüğü **minimum WP**; en düşükler = en büyük geri dönüşler.

## Önemli Sınırlar
- Yalnız skor farkı + süre; top sahipliği, faul sayısı, iki takımın öz gücü (Elo gibi),
  sakatlık, momentum **dahil değil** (gerçek WP modelleri bunları ekler).
- 180 maçlık örneklem; tüm sezon değil. Uzatma basitleştirildi.
- Çıktı **olasılıktır**: düşük WP olasılık düşüklüğüdür, imkânsızlık değil.

## Referanslar
- WP modelleri: inpredictable.com, ESPN WP, nflfastR (NFL); NBA için benzer lojistik yaklaşım.
- nba_api: https://github.com/swar/nba_api
