# 📊 Tableau Dashboard Blueprint — Sports Analytics

Bu klasördeki **`sports_analytics.hyper`** dosyası 6 tabloyu içerir. Tableau Desktop'ta
`Connect → To a File → More → Tableau Hyper` ile aç. Aşağıdaki 2 dashboard'u kur; bitince
**Tableau Public**'e yayınla (Tokyo genel data-analyst başvurusu için canlı interaktif link = güçlü artı).

> Not: Extract'i yeniden üretmek için `python tableau/build_extract.py` (kaynak: `warehouse/marts/`).

---

## Dashboard 1 — "MLB Hitter Regression Explorer" (imza projeyle bağlantılı)
**Veri kaynağı:** `mlb_hitter_seasons` (4,330 oyuncu-sezon, 2021-2026)

**Hesaplanan alanlar (Analysis → Create Calculated Field):**
- `Luck (wOBA − xwOBA)` = `[woba] - [xwoba]`
- `Profile` =
  ```
  IF [woba]-[xwoba] > 0.015 THEN "Şanslı (regrese olabilir)"
  ELSEIF [woba]-[xwoba] < -0.015 THEN "Şanssız (yükselebilir)"
  ELSE "Beklenen çizgide" END
  ```

**Sheet 1.1 — "Skill vs Result" (ana scatter):**
- Columns: `xwoba` (AVG, disaggregate: Analysis menüsünde *Aggregate Measures*'ı kapat)
- Rows: `woba`
- Marks: Circle. Color = `Profile`. Size = `pa`. Detail = `player`, `year`.
- Referans çizgisi: 45° için bir hesaplanan alan `Diagonal = [xwoba]` ekleyip dual-axis
  yerine, **Analytics → Reference Line** yerine bir `y=x` çizgisi: en basiti, ikinci bir
  `xwoba` ölçüsünü Rows'a atıp dual axis + synchronize, onu line yap, `woba`'yı circle.
- Filters: `year` (single-value dropdown, göster), `pa` (range slider, min 250 default).
- Tooltip: player, year, wOBA, xwOBA, Luck, barrel_pct.
- **Hikaye:** köşegenin üstü = xwOBA'dan iyi sonuç (şanslı); altı = şanssız → geri döner.

**Sheet 1.2 — "Batted-ball quality":**
- Columns: `barrel_pct`, Rows: `woba`, Color `Profile`, Detail `player`. Trend line ekle.
- Barrel% ↔ wOBA ilişkisini gösterir (kalite üretimi öngörür).

**Sheet 1.3 — "Top xwOBA (season leaders)":**
- Filter `year`; Rows `player` (sort desc by xwoba, Top 20 filter); Columns `xwoba` (bar);
  ikinci bar `woba`. Yan yana → skill vs result.

**Dashboard 1 yerleşimi:** Sheet 1.1 büyük (sol), 1.3 sağ üst, 1.2 sağ alt. `year` filtresini
"Apply to all using this data source" yap. Highlight action: 1.3'te oyuncuya tıkla → 1.1'de vurgula.

---

## Dashboard 2 — "Portfolio Overview" (özgeçmiş vitrini)
**Veri kaynağı:** `dim_analyses` (28 analiz kataloğu)

**Sheet 2.1 — "Analyses by sport":**
- Columns: `COUNT(analysis_id)`, Rows: `sport`. Color `sport`. Etiket = sayı. Yatay bar, sort desc.

**Sheet 2.2 — "Catalog table":**
- Rows: `sport`, `analysis`, `technique`, `data_source`. Text table.
- `is_signature` = 1 olanları vurgula: Color by `is_signature` (⭐ için özel renk).

**Sheet 2.3 — KPI (Big numbers):**
- 3 ayrı metin sheet'i: `COUNTD(sport)` = "4 branş", `COUNT(analysis_id)` = "28 analiz",
  `SUM(is_signature)` = "2 imza proje". Her birini büyük punto tek-sayı olarak.

**Dashboard 2 yerleşimi:** üstte 3 KPI yan yana, ortada 2.1 bar, altta 2.2 katalog tablosu.

---

## (Opsiyonel) Dashboard 3 — "NBA Aging & Defense"
- `nba_player_seasons`: Columns `age`, Rows `AVG(pts36)` → yaş eğrisi çizgisi (path: age).
  İkinci eksen `AVG(ts_pct)` dual-axis → hacim vs verim yaşlanması.
- `mlb_fielding_oaa`: Rows `position`, Columns `oaa` → box plot (Analytics → Box Plot);
  pozisyona göre savunma yayılımı.

---

## Yayınlama (önemli)
1. `Server → Tableau Public → Save to Tableau Public As…` (ücretsiz hesap).
2. Dashboard başlıklarını İngilizce+kısa tut (recruiter dostu).
3. Profil linkini portfolyo README'sine ve CV'ye ekle.

## Neden Tableau (Postgres değil) burada?
SQL katmanı (../sql/) analitik **sorgu** becerisini gösterir; Tableau interaktif **görselleştirme**
becerisini. Aynı `warehouse/marts/` kaynağından beslenir → tutarlı. Tableau canlı bağlanmak isterse
PostgreSQL'e de bağlanabilir (Connect → PostgreSQL, `sports_analytics` DB), ama `.hyper` taşınabilir
ve tek dosyadır.
