# Veri Kaynakları ve Referanslar — NFL 4th-Down Decisions

## Birincil Veri Kaynağı
- **nflverse / nflfastR play-by-play**, `nfl_data_py` (`import_pbp_data([2022,2023,2024,2025])`).
- 4. down oyunlarına filtrelendi (REG) → 16,604 oyun; `data/fourth_downs.csv`.
- Tutulan sütunlar: season, week, posteam, defteam, ydstogo, yardline_100, qtr,
  score_differential, play_type, fourth_down_converted/failed, field_goal_result, ep, epa, wp, wpa.

## Metrik Tanımları
- **Karar (decision):** play_type → `go` (pass/run), `punt`, `fg` (field_goal). no_play/kneel hariç.
- **EPA (Expected Points Added):** oyunun beklenen puanı ne kadar değiştirdiği (nflfastR modeli).
- **Dönüşüm oranı:** go denemelerinde `fourth_down_converted` ortalaması, mesafeye göre.
- **Choice zone (adil kıyas):** ydstogo ≤ 2 **ve** yardline_100 45-68 (FG ~52-75 yd = menzil dışı)
  → burada karar esas olarak go vs punt; FG seçim bias'ı elenir.
- **Takım agresifliği:** 2025, ydstogo 1-4, yardline_100 2-62, |skor farkı| ≤ 16 olan "gerçek
  seçim" 4. downlarında go oranı (min 8 fırsat).

## Önemli Sınırlar
- **Seçim bias'ı:** gözlemsel veride her takım durumu görüp karar verir; EPA kıyası nedensel
  değildir. FG menzili dışına sınırlama bunu azaltır ama rakip savunma/hava/kadro kontrol edilmez.
- **WP optimizasyonu basit:** gerçek 4. down modelleri (ör. Ben Baldwin) kazanma olasılığını
  durum-bağlamıyla optimize eder; burada EPA + dönüşüm oranı odaklı, betimleyici bir yaklaşım.
- Tek lig, 4 sezon. FG başarı olasılığı mesafe modeli ayrıca kurulmadı.

## Referanslar
- nflverse: https://github.com/nflverse ; nfl_data_py.
- 4. down karar modeli geleneği: Ben Baldwin (rbsdm.com/stats/fourth_calculator), nflfastR EP/WP.
