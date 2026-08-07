# 📊 Tableau Blueprint 2 — Yeni Grafikler & İleri Teknikler

BLUEPRINT.md'deki 2 dashboard (MLB Hitter Regression, Portfolio Overview) kuruldu. Bu dosya,
**henüz kullanılmayan iki tabloyu** (`nfl_qb_2025`, `nba_clutch`) ve **recruiter'a yeteneği
gösteren Tableau tekniklerini** (LOD ifadeleri, parametreler, box plot, treemap, dumbbell,
dashboard action'ları) devreye sokan **5 yeni sheet** + bir **Dashboard 3** önerir.

> Aynı `sports_analytics.hyper` extract'i. Her sheet'i yeni bir worksheet olarak aç.
> `Analysis → Create Calculated Field` (hesaplanan alan), `Data paneli sağ-tık → Create Parameter` (parametre).

Extract tabloları ve kolonları (hatırlatma):
- **nfl_qb_2025**: player, team, dropbacks, epa_per_db, cpoe, success_rate, pass_td, interception, sacks
- **nba_clutch**: player, team, clutch_gp, clutch_min, clutch_pts, clutch_fga, clutch_ts, overall_ts, ts_delta
- **nba_player_seasons**: player, season, age, gp, min, pts, reb, ast, stl, blk, tov, pts36, ts_pct
- **mlb_fielding_oaa**: player, team, position, oaa, runs_prevented, actual_success_rate, adj_estimated_success_rate
- **mlb_hitter_seasons**: player, year, pa, woba, xwoba, woba_minus_xwoba, barrel_pct, avg_ev, hardhit_pct …
- **dim_analyses**: sport, analysis, technique, data_source, is_signature

---

## ⭐ Sheet A — NFL QB "Value × Accuracy" Quadrant  (tablo: nfl_qb_2025)
**Neden:** Kullanılmayan tabloyu devreye sokar. **LOD ifadesi + referans çizgisi + çeyrek
sınıflandırma** öğretir — bunlar bir data-analyst mülakatında "Tableau'yu gerçekten biliyor"
dedirten şeyler. Sonuç: QB'leri 4 çeyreğe ayıran temiz bir "kim gerçek elit" haritası.

1. Yeni worksheet, veri kaynağı **nfl_qb_2025**.
2. **Hesaplanan alan** `QB Tier`:
   ```
   IF [epa_per_db] >= {FIXED : AVG([epa_per_db])} AND [cpoe] >= {FIXED : AVG([cpoe])}
        THEN "① Elite (accurate + valuable)"
   ELSEIF [epa_per_db] >= {FIXED : AVG([epa_per_db])}
        THEN "② Value beyond accuracy"
   ELSEIF [cpoe] >= {FIXED : AVG([cpoe])}
        THEN "③ Accurate but limited"
   ELSE "④ Struggling" END
   ```
   ( `{FIXED : AVG(...)}` = tüm QB'lerin lig ortalaması = sabit → LOD becerisi.)
3. **Analysis menüsü → "Aggregate Measures" işaretini KALDIR** (her satır = 1 QB olduğu için
   ölçüler ham çizilsin).
4. **Columns:** `epa_per_db`  •  **Rows:** `cpoe`  •  Marks tipi: **Circle**.
5. **Marks kartı:** Detail → `player`, `team`; Color → `QB Tier`; Size → `dropbacks`.
6. **Analytics sekmesi → "Reference Line"** sürükle → yatay (epa) eksenine bırak → Scope=Entire
   Table, Value=**Average**. Aynısını dikey (cpoe) eksenine yap. → 4 çeyrek oluşur.
7. Label → `player` (isterse yalnız Marks kartı → Label → "Highlighted/Selected" ile seçilenleri göster).
8. Tooltip: player, team, EPA/db, CPOE, success_rate, pass_td, interception, sacks.
9. **Hikaye:** sağ-üst = elit (isabetli+değerli), sağ-alt = "isabetin ötesinde değer"
   (Mahomes tipi: derin pas/şema/mobilite). Başlık: *"QB Tiers 2025: Value × Accuracy"*.

---

## ⭐ Sheet B — NBA Clutch "İtibar vs Gerçeklik"  (tablo: nba_clutch)
**Neden:** İkinci kullanılmayan tablo. İki versiyon: (B1) kolay ıraksak bar, (B2) ileri **dumbbell**.

**B1 — Iraksak (diverging) bar (kolay):**
1. Yeni worksheet, **nba_clutch**. **Filter:** `clutch_min` → "At least" 50 (küçük örneklemi ele).
2. **Rows:** `player`  •  **Columns:** `ts_delta` (SUM/AVG farketmez, 1 satır/oyuncu).
3. Hesaplanan alan `Clutch sign` = `IF [ts_delta] > 0 THEN "Clutch'ta yükseliyor" ELSE "Clutch'ta düşüyor" END` → Marks Color.
4. `abs_delta` = `ABS([ts_delta])`; **Filter → `abs_delta` → Top 15** (en uç ±). Rows'u `ts_delta`'ya göre sırala (desc).
5. Label = `ts_delta` (Format → yüzde). Tooltip: overall_ts, clutch_ts, clutch_fga.
6. **Hikaye:** artı = gerçek clutch (SGA/Edwards), eksi = itibarın altında (büyük isimler burada olabilir).

**B2 — Dumbbell / bağlı-nokta grafiği (ileri, etkileyici):** her oyuncuda overall_ts → clutch_ts'i
çizgiyle bağla (verimin clutch'ta nasıl kaydığını gösterir).
1. Rows: `player`. **Measure Names/Values kullan:** Columns → **Measure Values**; Marks → **Line**;
   Marks kartına **Measure Names** → Path (Detail). Measure Values kutusunda yalnız `overall_ts` ve
   `clutch_ts` kalsın.
2. Aynı `Measure Values`'ı ekseni sağ kenara sürükleyip **dual axis** yap → ikinci ekseni **Circle**,
   Color = **Measure Names** (overall gri, clutch kırmızı). Sağ eksene sağ-tık → **Synchronize Axis**;
   sağ ekseni gizle (Show Header kapalı).
3. **Hikaye:** çizgi sağa (yukarı) uzuyorsa clutch'ta gelişiyor; sola kısalıyorsa düşüyor.

---

## ⭐ Sheet C — İnteraktif NBA Yaş Eğrisi (parametre ile)  (tablo: nba_player_seasons)
**Neden:** **Parametre** öğretir — kullanıcının metrik seçtiği canlı bir grafik = interaktiflik vitrini.

1. **Parametre oluştur** `Metric` (Data Type: String, Allowable: List):
   `Points/36`, `True Shooting %`, `Assists`, `Rebounds`.
2. Hesaplanan alan `Selected Metric`:
   ```
   CASE [Metric]
     WHEN "Points/36"       THEN [pts36]
     WHEN "True Shooting %"  THEN [ts_pct]
     WHEN "Assists"          THEN [ast]
     ELSE [reb]
   END
   ```
3. **Filter:** `min` (dakika) ≥ 500 (rotasyon oyuncusu); `age` 19–36.
4. **Columns:** `age` (sağ-tık → **Dimension**, **Continuous**)  •  **Rows:** `AVG(Selected Metric)`
   • Marks: **Line**.
5. Parametreyi göster: `Metric` sağ-tık → **Show Parameter**. (Kullanıcı açılır menüden metrik değiştirir.)
6. **Dinamik başlık:** başlığa `<Parameters.Metric>` ekle → başlık metrikle değişir.
7. (Opsiyon) Bir `player` highlighter ekleyip tek bir oyuncunun eğrisini lig ortalamasıyla kıyasla.
8. **Hikaye:** metriği değiştir → *hacim (Points/36) erken, verim (TS%) geç zirve yapıyor* (imza
   aging analiziyle aynı bulgu, ama interaktif).

---

## Sheet D — MLB Savunma: "Orta saha primi" Box Plot  (tablo: mlb_fielding_oaa)
**Neden:** **Box plot** (dağılım düşüncesi) öğretir; pozisyona göre savunmanın nerede fark yarattığını gösterir.

1. Yeni worksheet, **mlb_fielding_oaa**.  **Columns:** `position`  •  **Rows:** `oaa`  •  Marks: **Circle**,
   Detail → `player`.
2. **Analytics sekmesi → "Box Plot"** görünüme sürükle.
3. Pozisyonları mantıklı sırala (C, 1B, 2B, 3B, SS, LF, CF, RF) veya medyana göre.
4. Color → `oaa` (diverging: kırmızı-yeşil). Tooltip: player, team, oaa, runs_prevented.
5. **Hikaye:** SS ve CF'de yayılım en geniş → savunma **orta sahada** en çok farklılaşır; 1B'de dar.
6. **Bonus scatter:** Columns `adj_estimated_success_rate`, Rows `actual_success_rate`, y=x referans
   çizgisi → köşegenin üstündekiler "beklenen üstü" savunucular.

---

## Sheet E — Portfolyo Treemap (vitrin)  (tablo: dim_analyses)
**Neden:** **Treemap** = tek bakışta portföy genişliği; mevcut bar'dan farklı, renkli bir kapak görseli.

1. Yeni worksheet, **dim_analyses**.  Marks tipi: **Square** (Treemap).
2. **Size:** `COUNT(analysis_id)`  •  **Color:** `sport`  •  **Detail/Label:** `analysis`
   (istersen `technique` de Detail'e).
3. `is_signature` = 1 olanları öne çıkarmak için: Label'da ⭐ göstermek üzere hesaplanan alan
   `Label★` = `IF [is_signature]=1 THEN "⭐ " + [analysis] ELSE [analysis] END` → Label.
4. **Hikaye:** 4 renk bloğu (branş) × ~50 kutu = "17 analizi güçlendirdim, 4 spor" mesajını görselleştirir.

---

## 🧩 Dashboard 3 — "Cross-Sport Player Value" (yeni)
- Sol büyük: **Sheet A** (NFL QB quadrant).  Sağ üst: **Sheet B1** (NBA clutch bar).
  Sağ alt: **Sheet D** (MLB OAA box plot).
- Üç farklı sporu tek ekranda "beklenen vs gerçek / değer" temasıyla birleştirir.
- **Dashboard action:** `Dashboard → Actions → Add Action → Highlight` — bir sporun/oyuncunun
  üstüne gelince diğer sheet'lerde vurgula (etkileşim = artı puan).
- **Sheet C** (interaktif aging) ve **Sheet E** (treemap) → Dashboard 2'yi (Portfolio Overview) zenginleştirir.

## 🏆 Recruiter'ı etkileyen 5 Tableau tekniği (bu sheet'lerde geçiyor)
1. **LOD ifadesi** (`{FIXED …}`) — Sheet A çeyrek sınıflandırması.
2. **Parametre + CASE** — Sheet C metrik seçici.
3. **Box plot / dağılım** — Sheet D.
4. **Dumbbell + Measure Names/dual-axis** — Sheet B2.
5. **Dashboard action'ları (highlight/filter) + dinamik başlık** — Dashboard 3.

## Yayınlama
`Server → Tableau Public → Save to Tableau Public As…` → başlıkları kısa+İngilizce → profil
linkini README ve CV'ye ekle. (Canlı interaktif link, Tokyo genel data-analyst başvurusunda güçlü artı.)
