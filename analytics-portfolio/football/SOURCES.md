# Veri Kaynakları ve Referanslar — Football (Dünya Kupası Finishing Modülü)

Bu modül iki turnuvayı kapsar: **2022 (xG'li, StatsBomb)** ve **2026 (xG'siz, FBref)**.

## Birincil Veri Kaynağı — 2022 (xG'li)
- **StatsBomb Open Data — FIFA World Cup 2022.**
  Etkinlik (event) düzeyinde tüm maçlar; her şuta atanmış StatsBomb xG değeri.
  - Depo: https://github.com/statsbomb/open-data
  - Erişim: `statsbombpy` paketi (`sb.competitions()`, `sb.matches()`, `sb.events()`)
  - Turnuva kimlikleri: **competition_id = 43** (FIFA World Cup), **season_id = 106** (2022).
  - xG alanı: `shot_statsbomb_xg` (shot-öncesi beklenen gol olasılığı).

## Birincil Veri Kaynağı — 2026 (xG'siz)
- **FBref (Sports Reference) — FIFA World Cup 2026**, `soccerdata` kütüphanesi üzerinden.
  - Erişim: `soccerdata.FBref(leagues="INT-World Cup", seasons="2026")` →
    `read_schedule()`, `read_team_season_stats("shooting")`, `read_player_season_stats("shooting")`.
  - 104 maç, 48 takım. Şampiyon: İspanya (Final: İspanya 1–0 Arjantin — veriden).
  - **xG YOK:** FBref'in 2026 tablolarında "Expected/xG" bloğu bulunmuyor (Opta xG bu
    turnuva için 2026-07 itibarıyla yayınlanmamış). Bu yüzden 2022 ile aynı xG analizi
    yapılamadı; xG yerine **isabetli şut dönüşümü (G/SoT)** kullanıldı.
  - Erişim notu: `soccerdata` FBref'i Selenium/Chrome ile kazır — yavaş ve bazen kararsız
    (sekme çökmesi). 🆕 v2: ilerleme↔(çansa yaratma / bitiricilik) Spearman ρ'larına **takım
    bootstrap %95 CI** (5,000 tekrar) ve **"yaratma > bitiricilik" farkı** için tek-taraflı p eklendi
    (sonuç: ikisi de anlamlı; fark p=0.095, anlamlı değil). Veri bir kez çekilip `data/wc2026_*.csv`'ye kaydedildi; analiz o
    CSV'lerden çalışır → **tekrar üretilebilir**. FBref `Sh`/`SoT` penaltıyı içermez;
    `Gls` içerir → npG = Gls − PK.

## Veri İşleme Notları (önemli)
- **PK seri atışları hariç tutuldu** (`period == 5`). StatsBomb bunları da şut/gol olarak
  işaretlediği için dahil edilirse turnuva toplamı resmi rakamların (172 gol) çok üzerine
  çıkıyor. Temizleme sonrası şut kaynaklı **169 gol**; resmi 172 ile fark **kendi kaleye
  goller** (şut değil, doğru şekilde hariç).
- **Maç-içi penaltılar da finishing analizinden çıkarıldı** (`type == 'Penalty'`).
  Penaltı ~0.79 xG'dir ve "bitiricilik"ten farklı bir beceridir; dahil edildiğinde
  penaltı ustalarını (ör. Messi: 5 penaltıda 4 gol) yapay olarak "decidedlik lideri"
  gösteriyor. Bu yüzden tüm takım/oyuncu/kalıcılık analizi **penaltısız (npG vs npxG)**
  temelinde yapıldı. Penaltılı toplamlar yalnızca bağlam için raporlandı.
- Analiz `data/wc2022_shots.csv` içindeki kaydedilmiş şut tablosundan çalışır →
  **tamamen tekrar üretilebilir**.

## Metrik Tanımları
- **xG (expected goals):** Bir şutun konum/açı/tür gibi özelliklerine göre gole dönüşme
  olasılığı (StatsBomb modeli).
- **Finishing収支 = 得点 − xG (G − xG):** Bir oyuncu/takımın gerçek golü ile beklenen
  golü arasındaki fark. Pozitif = şansları xG üstünde değerlendirdi (klinik bitiricilik
  **veya** şans); negatif = beklenenin altında. **Penaltısız (npG − npxG)** hesaplandı.
- **1本あたり収支 (per-shot gap):** (G − xG) / şut sayısı — farklı şut hacimlerini
  karşılaştırmak için normalize edilmiş fark. Kalıcılık testinde kullanıldı.
- **Kalıcılık (persistence):** Grup aşaması 1本あたり収支 ile eleme turu 1本あたり収支
  arasındaki Pearson korelasyonu (yalnızca eleme turuna kalan 16 takım; grup ≥ 8 şut).
- **🆕 Monte Carlo bitiricilik anlamlılığı:** Bir birime (oyuncu/takım/turnuva) ait şutlar,
  her biri kendi xG'sini olasılık alan **bağımsız Bernoulli denemesi** olarak 20,000 kez
  simüle edilir. Gözlenen gol sayısının simülasyon dağılımındaki konumundan **çift-taraflı
  p-değeri**, ve収支'nin **%90 "şans bandı"** (5.–95. persentil) elde edilir. Nokta bandın
  dışındaysa "xG modelinin şansını aştı" (anlamlı). Bu, tek turnuvanın küçük örnekleminde
  "gerçek bitiricilik mi, şans mı?" sorusuna entity-bazında yanıt verir.

## Ana Bulgular (özet, penaltısız)
- Turnuva geneli (PK hariç): 152 gol / 137.9 xG (収支 **+14.1**, ~%10 aşırı-performans).
  Penaltı dahil bağlam: 169 gol / 155.9 xG.
- En yüksek 収支: Mbappé (+3.3); en düşük: Lautaro Martínez (−2.1, açık oyunda 0 gol / 2.1 xG).
- **Monte Carlo:** xG'yi aşan 28 oyuncudan yalnız **1'i** (Mbappé, p=0.06) şansı aştı; turnuva
  geneli +14.1 bile anlamlı değil (p=0.18). "Bitiricilik" büyük ölçüde küçük-örneklem şansı.
- **Kalıcılık r ≈ 0.04 (p = 0.87, n = 16)** → grup aşaması finishing'i eleme turunu
  öngörmüyor; büyük ölçüde **şans/varyans** (ortalamaya dönüş; üst grup +0.096 → +0.009).

## Önemli Uyarılar
- xG StatsBomb model tahminidir; shot-sonrası isabet (xGOT / post-shot xG) dahil değildir.
- Tek turnuva → küçük örneklem; özellikle oyuncu bazlı 収支 oynak.
- Betimleyici analiz — rakip kalitesi, kaleci performansı, maç bağlamı düzeltilmedi.

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/wc2022_matches.csv` | 2022: 64 maçın meta verisi (StatsBomb) |
| `data/wc2022_shots.csv` | 2022: Şut tablosu (xG, sonuç, oyuncu, aşama) — PK serisi hariç |
| `data/results.json` | 2022: Hesaplanan tüm sonuçlar |
| `data/wc2026_matches.csv` | 2026: 104 maç (sonuç + tur), FBref |
| `data/wc2026_team_shooting.csv` | 2026: Takım şut istatistikleri (48 takım) |
| `data/wc2026_player_shooting.csv` | 2026: Oyuncu şut istatistikleri (1039 oyuncu) |
| `data/results_2026.json` | 2026: Hesaplanan tüm sonuçlar |
| `fig/fig1-4_*.png` | 2022: xG vs gol / takım / oyuncu / kalıcılık |
| `fig/fig9_tournament_sim.png` | 🆕 2022: turnuva-toplamı Monte Carlo boş dağılımı |
| `fig/fig10_player_significance.png` | 🆕 2022: oyuncu 収支 vs %90 şans bandı (anlamlılık) |
| `fig/fig5-8_*.png` | 2026: genel / quadrant / takım収支 / başarı korelasyonu |
| `report/football_xg_report.pdf` | ✅ 2022 Japonca rapor (7 sayfa) |
| `report/football_2026_report.pdf` | ✅ 2026 Japonca rapor (6 sayfa) |

> Veriler kamuya açık kaynaklardan; erişim: 2026-07.
> Atıf: 2022 → **StatsBomb Open Data**; 2026 → **FBref / Sports Reference** (soccerdata).
