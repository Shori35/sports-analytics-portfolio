# Veri Kaynakları ve Referanslar — NFL 2025 Receiver Value

## Birincil Veri Kaynağı
- **nflverse / nflfastR play-by-play**, `nfl_data_py` (`import_pbp_data([2025])`).
- Filtre: REG sezon, `pass_attempt==1`, `receiver_player_id` dolu (hedeflenen pas), 2-point hariç
  → 16,609 target; `data/targets_2025.csv`.
- Sütunlar: receiver, posteam, air_yards, yards_after_catch, complete_pass, receiving_yards, epa.

## Metrik Tanımları
- **aDOT (average depth of target):** hedef başına ortalama air_yards (ne kadar derin hedeflenir).
- **YAC/reception:** yakalama sonrası yard / resepsiyon.
- **EPA/target:** hedef başına ortalama EPA (verim).
- **Air yards total:** receiving_yards − YAC (havada kazanılan yard).
- **Target share:** oyuncunun target'ları / takımın toplam target'ları.
- Qualifier: ≥55 target → 105 alıcı.

## Önemli Sınırlar
- Alıcı üretimi **QB, şema, karşı kapama** ile iç içedir; saf bireysel yetenek değildir
  (ör. yüksek EPA/target kısmen QB kalitesini yansıtır).
- aDOT/YAC/EPA nflfastR model/işleme türevidir. Tek sezon; RB'ler de "receiver" olarak dahil
  (kısa hedef + yüksek YAC ile uç noktalarda görünürler).

## Referanslar
- nflverse: https://github.com/nflverse ; nfl_data_py. air yards/YAC/EPA: nflfastR.
