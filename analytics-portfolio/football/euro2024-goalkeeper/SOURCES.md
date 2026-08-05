# Veri Kaynakları ve Referanslar — EURO 2024 Goalkeeper Shot-Stopping

## Birincil Veri Kaynağı
- **StatsBomb Open Data** (Competition 55 / Season 282), `statsbombpy`.
- Veri **paylaşımlı fetch** ile üretilir: `../euro2024-xt/01_fetch.py` tüm event'leri çekerken
  her şutu, **savunan takımın kalecisi** (o maçta o takımda en çok Goalkeeper-pozisyon event'i
  olan oyuncu) ile eşleyip `data/keeper_shots.csv` yazar. Tek event çekişi hem xT hem kaleci
  analizini besler (çift çekişi önler).
- `keeper_shots.csv`: match_id, period, shot_type, attack_team, defend_team, keeper, shooter,
  x, y, xg (pre-shot), outcome, on_target, goal.

## Metrik Tanımları
- **İsabetli şut (on-target):** outcome ∈ {Goal, Saved, Saved to Post} → kalecinin kurtarış fırsatı.
- **Önlenen gol (goals prevented):** `beklenen_gol − gerçek_gol`.
- **Kalibrasyon (kritik):** açık veride **post-shot xG (PSxG) yoktur**. Pre-shot xG, bir şut
  isabetli olduğunda gol olasılığını **düşük** tahmin eder (kaçan şutları da ortalar) → herkes
  eksi görünür. Bunu düzeltmek için pre-shot xG'yi turnuvanın **isabetli-şut gol oranı** ile
  ölçekledik: `k = Σgol / Σxg(isabetli)`; `beklenen_gol_i = k · xg_faced_i`. Böylece ortalama
  kaleci ≈ 0 olur ve her kaleci **aynı pre-shot-xG profiline sahip şutları yiyen ortalama bir
  kaleciye** göre değerlenir (sıfır-toplamlı, adil sıralama).
- **Save%:** `1 − gol / isabetli_şut`. **Zorluk:** isabetli şut başına ortalama pre-shot xG.

## 🆕 v2: Monte Carlo Anlamlılık
- **Soru:** kalecinin önlenen golü şansı aşıyor mu (az şut yiyorlar)?
- **Yöntem (finishing analiziyle simetrik, savunma tarafı):** her kalecinin karşılaştığı isabetli
  şutlar, kalibre olasılık `p_i = clip(xg_i·k, 0, 1)` ile **bağımsız Bernoulli** denemesi olarak
  20,000 kez simüle edilir → yenen gol dağılımı → önlenen gol dağılımı. Gözlenenin dağılımdaki
  konumundan **çift-taraflı p**, ve **%90 şans bandı** (5.–95. persentil).
- **Sonuç:** 24 kaleciden yalnız 1'i (Szczęsny, büyük düşük-performans) şansı aşıyor; en iyi
  GSAA'lar (Mamardashvili +2.5 vb.) şans bandının içinde → sıralama yön gösterir, kanıt değil.

## Önemli Sınırlar
- Bu bir **PSxG−gol vekilidir**, gerçek shot-stopping metriği değil: şutun yerleşimini/gücünü
  (PSxG'nin yakaladığı) modellemez, sadece pre-shot zorluğu + kalibrasyon kullanır.
- Küçük örneklem: kaleci başına en fazla 7 maç → yüksek varyans. Betimleyici, nedensel değil.
- Penaltı seansı (period 5) ve in-play penaltılar (shot_type=='Penalty') hariç.
- Kaleci ataması pozisyon-event çoğunluğuna dayanır; kaleci değişikliği olan nadir maçlarda
  şutlar başlayan kaleciye atfedilebilir.

## Referanslar
- StatsBomb Open Data: https://github.com/statsbomb/open-data ; statsbombpy.
- GSAA / PSxG kavramı: shot-stopping değerlendirmesinde standart (ör. StatsBomb/Opta metodolojisi).
