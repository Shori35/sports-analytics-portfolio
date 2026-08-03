# Veri Kaynakları ve Referanslar — MLB 2026 Fielding (OAA)

## Birincil Veri Kaynağı
- **Baseball Savant (MLB Statcast)** — Outs Above Average leaderboard.
  - URL: `baseballsavant.mlb.com/leaderboard/outs_above_average?type=Fielder&startYear=2026
    &endYear=2026&min=q&...&csv=true`
  - Savant CSV uçları varsayılan urllib ile **403** döner → tarayıcı **User-Agent** başlığı ile
    `requests` kullanıldı. → `data/oaa_2026.csv` (256 regülasyon savunmacı, 16 sütun).

## Metrik Tanımları
- **OAA (Outs Above Average):** Statcast, her savunma fırsatının zorluğunu (topa uzaklık,
  koşucu hızı, reaksiyon süresi vb.) modelleyip beklenen out olasılığını hesaplar. OAA =
  gerçek out'lar − beklenen out'lar (oyuncunun karşılaştığı toplam fırsat üzerinden).
- **Fielding Runs Prevented (FRP):** OAA'nın koşu cinsinden karşılığı (out → koşu dönüşümü).
- **Actual / Estimated success rate:** gerçek out oranı vs top zorluğundan beklenen out oranı;
  ikisinin farkı OAA'nın özüdür.
- **Directional OAA:** infront / lateral (1B ve 3B yönü) / behind — menzilin yön kırılımı (veri
  sette mevcut; bu analizde toplam OAA kullanıldı).

## Analiz Yöntemi
- İsim `"last, first"` → `"first last"` ayrıştırması; yüzde string'leri (`"71%"`) sayıya çevrildi.
- Pozisyona göre OAA standart sapması (σ) = o pozisyonda savunmanın oyuncuları ne kadar ayırdığı.
  Premium (merkez) pozisyonlar SS/CF/2B, köşeler 1B/LF/RF/3B.
- fig3: `actual` vs `adj_estimated` başarı oranı — OAA modelinin görseli.

## Önemli Sınırlar
- **Yakalayıcılar dahil değil:** onların savunması framing (strike çaldırma) ve blocking gibi
  ayrı Statcast metrikleriyle ölçülür.
- OAA, savunma fırsatı sayısına, top dağılımına ve shift/pozisyon yerleşimine duyarlıdır.
  Sezon içi (devam eden 2026), sadece regülasyon eşiğini geçen oyuncular. Betimleyici.

## Referanslar
- Baseball Savant / Statcast OAA: https://baseballsavant.mlb.com/leaderboard/outs_above_average
- OAA metodolojisi: MLB Statcast (Tom Tango ve ekibinin fielding modeli).
