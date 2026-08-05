# Veri Kaynakları ve Referanslar — NBA Aging Curves

## Birincil Veri Kaynağı
- **stats.nba.com**, `nba_api` (`leaguedashplayerstats`, Base / Totals), **12 sezon**:
  2013-14 → 2024-25. Her sezon ~480-600 oyuncu, `AGE` sütunu dahil.
  → `data/player_seasons.csv` (6,360 oyuncu-sezon).

## Yöntem: Delta Method (yaş eğrisi)
Yaşa göre ham ortalama **hayatta kalma yanlılığı** taşır: 35 yaşında hâlâ oynayanlar seçkin bir
alt gruptur, dolayısıyla ortalama yükselir. Delta method bunu düzeltir:
1. Her oyuncunun **ardışık iki sezonu** için performans farkı hesaplanır (yaş `a` → `a+1`).
2. Fark, genç yaşa (`a`) atanır; dakika ile ağırlıklandırılır (`w = min(dk_t, dk_{t+1})`).
3. Yaş başına ağırlıklı ortalama fark → **kümülatif toplam** = yaş eğrisi.
4. Zirve = kümülatifin maksimumu; eğri "zirveden fark" olarak sunulur (mutlak değil).

- Filtre: her sezon **≥500 dakika** (rotasyon oyuncusu); her yaş kutusu **≥20 çift**.
- 3,155 ardışık-sezon çifti, 987 oyuncu, yaş aralığı 19-36.

## 🆕 v2: Zirve Yaşına Belirsizlik (Cluster Bootstrap)
- **Oyuncu-bazlı cluster bootstrap** (1500 tekrar): oyuncular yerine konarak (aynı oyuncunun tüm
  çiftleri birlikte) yeniden örneklenir → her örnekte eğri ve zirve yaşı yeniden hesaplanır.
  Bağımsız gözlem birimi = oyuncu (çift değil), bu yüzden CI aşırı-dar çıkmaz.
- Çıktı: zirve yaşı **%95 CI** (composite [25,28], PTS/36 [25,27], TS% [27,33]) + eğriye güven bandı.
- **Zirve-farkı testi:** TS% zirvesinin PTS/36'dan geç olma olasılığı bootstrap dağılımından
  tek-taraflı p=0.069 → "efficiency geç zirve yapar" eğilimi anlamlılık eşiğine ulaşmıyor.

## Metrik Tanımları
- **impact/36:** `(PTS + REB + AST + STL + BLK − TOV) / MIN × 36` — şeffaf, basit box katkısı.
- **PTS/36:** sayı hacmi (fiziksel yetenek vekili).
- **TS%:** `PTS / (2×(FGA + 0.44×FTA)) × 100` — şut verimi (teknik yetenek vekili).

## Önemli Sınırlar
- Delta method yanlılığı **azaltır, yok etmez**: gerileyen oyuncu ertesi yıl eşiği tutmayıp
  çiftten düşer → geç yaş düşüşünü bir miktar **hafife alır**. Bu, tüm delta-method eğrilerinin
  bilinen sınırıdır.
- impact/36 pozisyon ve savunma kalitesini yansıtmaz; rol değişimleri (ör. yıldızın topu bırakması)
  bireysel eğriyi etkiler. Lig geneli eğilimi tanımlar, birey kaderini değil.

## Referanslar
- Delta method aging curve yaklaşımı: sabermetrics/APBRmetrics literatürü (ör. Tom Tango'nun
  beyzbol yaş eğrisi yöntemi; NBA'e uyarlaması yaygın).
- nba_api: https://github.com/swar/nba_api ; TS%: Basketball-Reference.
