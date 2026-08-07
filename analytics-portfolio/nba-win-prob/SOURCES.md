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

## 🆕 v2: Model Değerlendirme (skill score + belirsizlik + baseline)
- **Brier Skill Score:** `1 − Brier/Brier_base`, base = taban-oran (p̄(1−p̄)) → +0.35 (base-rate'i geçer).
- **Bootstrap %95 CI (cluster = maç):** test maçları yerine konarak yeniden örneklenir (maç-içi
  durumların korelasyonunu bozmadan), AUC/Brier dağılımı → CI. AUC [0.78, 0.92], Brier [0.13, 0.20].
- **Baseline kıyası:** (a) çoğunluk sınıfı, (b) "mevcut lider kazanır" (margin>0). Model 0/1
  isabette lider-sezgisiyle kıyasıya (%74 vs %75) ―― değeri kalibre olasılıkta, kazanan-tahmininde değil.

## Önemli Sınırlar
- Yalnız skor farkı + süre; top sahipliği, faul, öz güç (Elo), sakatlık **dahil değil**.
- 180 maçlık örneklem; %25 maç holdout. Uzatma basitleştirildi.
- Çıktı **olasılıktır**: düşük WP imkânsızlık değil.

## Referanslar
- WP modelleri: inpredictable.com, ESPN WP, nflfastR (NFL); NBA için benzer lojistik yaklaşım.
- nba_api: https://github.com/swar/nba_api
