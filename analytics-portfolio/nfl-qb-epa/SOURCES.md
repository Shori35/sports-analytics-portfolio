# Veri Kaynakları ve Referanslar — NFL 2025 QB Efficiency

## Birincil Veri Kaynağı
- **nflverse / nflfastR play-by-play**, `nfl_data_py` Python paketi ile.
  - `nfl.import_pbp_data([2025])` → 2025 sezonu tüm oyunlar (48,771 oyun × 397 sütun).
  - nflverse, NFL'in resmi NGS (Next Gen Stats) beslemesini işleyip açık kaynak yapan,
    endüstri standardı **ücretsiz** bir projedir.
- Filtre: `season_type=='REG'` & `qb_dropback==1` & geçerli passer & geçerli EPA;
  kneel/spike/2-point çıkarıldı → 18,646 dropback, `data/nfl_2025_dropbacks.csv`.

## Metrik Tanımları
- **EPA (Expected Points Added):** Her oyunun, saha pozisyonu/down/mesafeye dayalı beklenen
  puanı ne kadar değiştirdiği. **EPA/dropback** = QB'nin oyun başına ürettiği değer.
- **CPOE (Completion % Over Expected):** Pasın tamamlanma olasılığı (hava mesafesi, baskı,
  saha konumu vb. modellenir); gerçek tamamlama − beklenen tamamlama. Pozitif = beklenenden
  isabetli. nflfastR'ın `cpoe` sütunu.
- **Dropback:** pas girişimi + sack. (Scramble'lar `passer_player_id` boş olduğu için hariç —
  bu, koşan QB'lerin dropback EPA'sını bir miktar eksik sayar; metodolojide belirtildi.)
- **Success rate:** EPA>0 olan oyunların oranı. **TD/INT:** pas TD / interception.
- **Qualifier:** ≥250 dropback (tam sezon başlayan QB'ler) → 33 oyuncu.

## Analiz Yöntemi
- QB başına (passer_player_id) toplama; takım = en çok oynadığı takım (sezon-içi trade'leri yönetir).
- Çeyrekler: EPA ve CPOE'nin lig ortalamasıyla 2×2. Elit (yüksek-yüksek), doğruluğu aşan değer
  (yüksek EPA / düşük CPOE), doğru ama sınırlı (düşük EPA / yüksek CPOE), kötü (düşük-düşük).
- Regresyon: `EPA ~ CPOE` (scipy.stats.linregress). R² = isabetin değeri açıklama gücü;
  rezidü = QB'nin isabetinin ötesindeki stil katkısı (derin pas/YAC/mobilite/sack-kaçınma).

## 🆕 v2: Belirsizlik & Güvenilirlik
- **Bootstrap %95 CI (EPA/DB):** her QB'nin oyunları (play-level) 4,000 kez yeniden örneklenip
  ortalama EPA dağılımı → %2.5–97.5 CI. Sıralama aralıkları geniş ve örtüşüyor.
- **Split-half güvenilirlik:** her QB'nin oyunları çift/tek indeksle ikiye bölünür, iki yarının
  ortalamaları QB'ler arası korele edilir; **Spearman-Brown** ile tam-uzunluk güvenilirliğine düzeltilir.
  Sonuç: başarı oranı 0.77 > EPA/DB 0.52 > CPOE 0.31. Yani CPOE tek sezonda beklenenden gürültülü.

## Önemli Sınır: nedensellik değil
EPA ve CPOE, hücum hattı, alıcılar, rakip savunma ve şemanın etkisini içerir; **saf bireysel
QB yeteneği değildir**. Tek sezonluk, betimleyici analiz. CPOE isabeti model-temelli tahmindir.

## Referanslar
- nflverse: https://github.com/nflverse ; nfl_data_py: https://github.com/nflverse/nfl_data_py
- EPA/CPOE metodolojisi: nflfastR (Baldwin & Carl), Next Gen Stats tabanlı.
