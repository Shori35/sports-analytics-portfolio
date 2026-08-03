# Veri Kaynakları ve Referanslar — MLB Pitch-Type Prediction

## Birincil Veri Kaynağı
- **Baseball Savant (MLB Statcast)**, `pybaseball.statcast(start_dt, end_dt)`.
  - Pencere: 2025-06-01 .. 2025-06-21 (3 hafta) → 81,608 atış; `data/pitches.csv`.
  - Tutulan sütunlar: game_date/pk, pitcher, batter, at_bat_number, pitch_number, pitch_type,
    balls, strikes, outs_when_up, inning, stand, p_throws, on_1b/2b/3b, home/away_score.

## Yöntem
- **Hedef (3 sınıf):** Fastball {FF,SI,FC,FA} / Breaking {SL,CU,ST,KC,SV,KN,CS,SC} /
  Offspeed {CH,FS,FO,EP}.
- **Özellikler (atıştan ÖNCE bilinen):** balls, strikes, outs, inning, batter/pitcher handedness,
  base state (1b/2b/3b), skor farkı, at-bat içi atış no, **önceki atış grubu** (aynı at-bat),
  "追込み" (strikes>balls), ve **atıcının speed oranı**.
- **Leakage önlemi:** atıcı speed oranı **yalnız train** verisinden hesaplanıp test'e maplenir;
  bilinmeyen atıcı → lig ortalaması.
- **Bölme:** zaman-bazlı (tarihin %70'i train, kalanı test) → aynı-oyun sızıntısı yok.
- **Model:** scikit-learn RandomForestClassifier (300 ağaç, derinlik 16, min_samples_leaf 20).
- **Değerlendirme:** doğruluk vs çoğunluk-sınıf baseline, confusion matrix, sınıf recall,
  feature importance.

## Önemli Sınırlar
- Fiziksel özellikler (top hızı, release, spin) **kullanılmadı** — bunlar atış SONRASI bilinir;
  amaç "önceden tahmin". Bu yüzden doğruluk doğal olarak sınırlı.
- Bireysel atıcı modelleri kurulmadı (tek genel model). 3 haftalık pencere; sezon geneli farklı olabilir.
- Betimleyici/tahmin odaklı; nedensellik iddiası yok.

## Referanslar
- Baseball Savant / Statcast; pybaseball: https://github.com/jldbc/pybaseball
- Pitch prediction literatürü: sınıflandırma + count/sequence özellikleri yaygın yaklaşımdır.
