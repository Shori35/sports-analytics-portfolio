# Veri Kaynakları ve Referanslar — MLB Elo Power Ratings

## Birincil Veri Kaynağı
- **MLB Stats API** (resmi, ücretsiz, auth yok): `statsapi.mlb.com/api/v1/schedule`
  `?sportId=1&gameType=R&startDate=2025-03-15&endDate=2025-10-05`.
  - Her "Final" regular-season maçı: tarih, ev/deplasman takım, skor. → `data/games_2025.csv` (2,434 maç).

## Yöntem: Elo
- Tüm takımlar **1500**'de başlar. Maçlar kronolojik işlenir.
- Beklenti (ev): `E = 1/(1 + 10^(-((Elo_ev + HFA) − Elo_dep)/400))`, **HFA=24** (ev avantajı puanı).
- Güncelleme: `Δ = K · ln(|skor farkı|+1) · (sonuç − E)`, **K=4**; sayı-farkı çarpanı büyük galibiyeti
  daha çok ödüllendirir. Ev'e +Δ, deplasmana −Δ.
- **Doğrulama (maç öncesi = online/prequential):** her tahmin yalnız önceki maçları kullanır.
  Favori = daha yüksek (Elo+HFA); isabet "hep ev sahibi" baseline'ı + coin-flip ile kıyaslanır.
- Final Elo ↔ gerçek galibiyet oranı korelasyonu = geçerlilik kontrolü.

## 🆕 v2: Adil Skorlama & Kalibrasyon & Belirsizlik
- **Brier & Brier Skill Score:** `Brier = mean((E−y)²)`; baseline = hep taban-oran tahmini
  `p̄(1−p̄)`; `BSS = 1 − Brier/Brier_base` (>0 = tabanı geçer). Sonuç BSS=+0.014 (kıl payı).
- **Log-loss:** `−mean(y·lnE + (1−y)·ln(1−E))`, baseline (taban-oran) ile kıyas.
- **Kalibrasyon:** tahmin olasılığı onlu (quantile) bine ayrılır; her binde ortalama tahmin vs
  gerçek oran → köşegene yakınlık = iyi kalibrasyon.
- **Bootstrap %95 CI:** maçlar 10,000 kez yeniden örneklenip isabet ve "ev-baseline üzeri üstünlük"
  dağılımı → CI + tek-taraflı p. Üstünlük +1.2pt, p=0.13 (anlamsız).

## Önemli Sınırlar
- Hiperparametreler (K, HFA, çarpan) **basit seçim**, optimize edilmedi. Başlangıç atıcısı, sakatlık,
  seyahat/yorgunluk, bullpen dahil değil (538'in MLB Elo'su bunların bir kısmını ekler).
- 1500 ortak başlangıç → sezonun ilk haftaları gürültülü (gerçek güç henüz oturmamış).
- Beyzbolda tek-maç tahmininin doğal tavanı düşüktür (~%57-60 en iyi modellerde).
- Tek sezon; playoff hariç.

## Referanslar
- Arpad Elo (satranç reyting sistemi). MLB uyarlaması: FiveThirtyEight MLB Elo (Nate Silver ekibi).
- MLB Stats API: https://statsapi.mlb.com/
