# Veri Kaynakları ve Referanslar — NBA Hot Hand

## Birincil Veri Kaynağı
- **stats.nba.com**, `nba_api`:
  - `leaguedashplayerstats` (2024-25 Totals) → FGA'ya göre en yüksek 25 shooter.
  - `shotchartdetail` (her oyuncu, `context_measure_simple='FGA'`) → her saha şutu, `GAME_ID`,
    `GAME_EVENT_ID` (kronolojik sıra), `PERIOD`, `SHOT_MADE_FLAG`.
  - `data/shots.csv`: 32,817 şut, 25 oyuncu.

## Yöntem
- **Sıralama:** PLAYER_ID, GAME_ID, GAME_EVENT_ID → maç içi kronolojik.
- **İstatistik:** her maç içinde, ilk şut hariç, `D = P(isabet|önceki isabet) − P(isabet|önceki ıska)`,
  tüm oyuncular havuzlanarak.
- **Permütasyon testi (maç-içi):** her (oyuncu, maç) bloğunda şut sonuçları rastgele karıştırılıp
  (her maçın isabet sayısı korunur) D yeniden hesaplanır, 4,000 kez → boş dağılım. Gözlenen D'nin
  yeri → p-değeri (tek ve çift yönlü). Bu, ardışık bağımlılık dışındaki her şeyi sabit tutar.
- **Streak:** her şut için önceki ardışık isabet sayısı (maç içi) → 0/1/2/3+ sonrası başarı oranı.
- **Bireysel D:** her oyuncu için ayrı (min 30+30 gözlem).

## İstatistiksel Not: Miller-Sanjurjo bias
Naif `P(isabet|önceki isabet)` tahmini sonlu dizilerde **aşağı yönlü yanlıdır** (Miller & Sanjurjo,
2018). Permütasyon boş dağılımı da bu yanlılığı içerir (aynı sonlu-örneklem koşullaması), dolayısıyla
gözlemi permütasyon boş dağılımıyla kıyaslamak **doğru** testtir. Burada boş dağılım merkezi ≈ −0.15%
(çok küçük), gözlem −1.95% bunu aştığı için etki bias artefaktı değildir.

## Önemli Sınırlar
- Şut zorluğu (mesafe, savunma yakınlığı) kontrol edilmedi → gözlenen küçük negatif etki, isabet
  sonrası **şut-seçimi** değişiminin bir karışımıdır; saf "psikolojik akış" ölçülmemiştir.
- Yüksek-hacimli 25 oyuncu, tek sezon. Farklı "akış" tanımları (zaman-penceresi) farklı sonuç verebilir.

## Referanslar
- Gilovich, Vallone & Tversky (1985), "The Hot Hand in Basketball".
- Miller & Sanjurjo (2018), "Surprised by the Hot Hand Fallacy?" (Econometrica) — bias düzeltmesi.
- nba_api: https://github.com/swar/nba_api
