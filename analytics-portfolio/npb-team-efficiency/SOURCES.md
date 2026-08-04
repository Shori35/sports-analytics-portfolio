# Veri Kaynakları ve Referanslar — NPB Team Efficiency

## Birincil Veri Kaynağı
- **npb.jp** (Nippon Professional Baseball resmi sitesi), 2024 sezonu:
  - Takım batting: `npb.jp/bis/2024/stats/tmb_c.html` (Central), `tmb_p.html` (Pacific).
  - Takım pitching: `tmp_c.html`, `tmp_p.html`.
  - `requests` + `pandas.read_html`; sayfa **UTF-8** (r.encoding='utf-8' ile düzeltildi, aksi halde mojibake).
  - Sütunlar konumsal eşlendi (npb.jp tablo sırası). JP takım adları İngilizceye maplendi (JP2EN).
  - → `data/npb_teams_2024.csv` (12 takım).

## Metrik Tanımları
- **R (得点):** sayı (batting). **RA (失点):** yenen sayı (pitching). **W/L (勝利/敗北):** takım rekoru
  (pitching tablosundan — bir takımın pitching W/L'i = takım W/L'i).
- **Pythagorean beklenen galibiyet oranı:** `R^k/(R^k+RA^k)`, k=1.83. **Beklenen galibiyet:** oran×(W+L).
- **Şans:** gerçek galibiyet − beklenen galibiyet. **Averaj:** R − RA.
- Beraberlikler (引き分け) nedeniyle win% = W/(W+L) kullanıldı.

## Önemli Sınırlar
- Pythagorean yaklaşımdır (k skor ortamına bağlı). NPB'de beraberlik olduğu için galibiyet oranı
  karar-maçları üzerinden alındı. Tek sezon. "Şans" kısmen tekrarlanabilir öğe (bullpen) içerir.
- npb.jp HTML yapısı değişirse konumsal sütun eşleme güncellenmeli.

## Referanslar
- Bill James, Pythagorean expectation. npb.jp resmi istatistikleri: https://npb.jp/
