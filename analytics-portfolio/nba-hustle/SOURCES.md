# Veri Kaynakları ve Referanslar — NBA Hustle

## Birincil Veri Kaynağı
- **stats.nba.com** (tracking), `nba_api.stats.endpoints.leaguehustlestatsplayer`, 2024-25, PerGame.
  → 567 oyuncu; filtre ≥40 maç & ≥15 dk → 297 oyuncu. `data/hustle_2024_25.csv`.

## Metrik Tanımları (maç başına)
- **DEFLECTIONS:** topa dokunup yön değiştirme (pas kesme çabası).
- **CONTESTED_SHOTS:** rakip şutuna aktif baskı.
- **LOOSE_BALLS_RECOVERED:** serbest topu kazanma.
- **CHARGES_DRAWN:** hücum faulü aldırma.
- **SCREEN_ASSISTS:** kurduğu ekranın doğrudan sayıya yol açması.
- **BOX_OUTS:** ribaund için rakibi bloklama.
- **Hustle index:** yukarıdaki 6 metriğin z-skorlarının toplamı (lig içi standartlaştırma).
- **Perimeter/Interior:** guard-tipi (deflection+loose ball+charge) vs big-tipi (screen+box-out+contest) z toplamı.

## Önemli Sınırlar
- Hustle statları **pozisyon ve taktiğe** bağlıdır: big'ler yapısal olarak daha çok screen/box-out
  üretir → indeks big'leri kayırır (bu yüzden kategori kırılımı + perimeter/interior ayrımı eklendi).
- Bileşik indeks 6 metriğe **eşit ağırlık** verir (keyfi seçim); gerçek "değer" ağırlıkları farklı olabilir.
- Süreye bağlı (PerGame); tek sezon; betimleyici.

## Referanslar
- NBA Hustle Stats (Second Spectrum tracking). nba_api: https://github.com/swar/nba_api
