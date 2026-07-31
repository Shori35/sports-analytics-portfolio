# Veri Kaynakları ve Referanslar — EURO 2024 Gol Analizi

## Birincil Veri Kaynağı
- **StatsBomb Open Data — UEFA EURO 2024.** Event düzeyinde tüm 51 maç.
  - Depo: https://github.com/statsbomb/open-data
  - Erişim: `statsbombpy` (`sb.competitions()`, `sb.matches()`, `sb.events()`)
  - Kimlikler: **competition_id = 55** (UEFA Euro), **season_id = 282** (2024).
  - Kullanılan alanlar: `location` (x,y), `play_pattern`, `shot_type`,
    `shot_body_part`, `shot_technique`, `shot_statsbomb_xg`, `minute`, `period`,
    `shot_outcome`.

## Neden EURO 2024 (J.League değil)?
Kullanıcının asıl isteği J.League kapsamlı gol analiziydi. Ancak J.League için
ücretsiz/izinli **olay-düzeyi** veri (gol dakikası + konum + tip) bulunamadı:
- **StatsBomb** açık verisi J.League'i **kapsamıyor** (kontrol edildi 2026-07-31).
- **FBref J1** erişiminde **CAPTCHA / bot-koruması** tetiklendi; kütüphane otomatik
  çözmeye çalıştı — **CAPTCHA aşılmadı** (kural gereği durduruldu). Ayrıca FBref konum
  koordinatı vermez.
- Understat uluslararası/çoğu ligi kapsamaz.
Bu yüzden aynı kapsamlı analiz, StatsBomb'un ücretsiz ve **eksiksiz** kapsadığı bir
turnuvaya (EURO 2024, 51 maç / 24 takım) uygulandı.

## Metrik / Tanımlar
- **Gol (analiz kapsamı):** Şut kaynaklı goller (shot_outcome == Goal).
  **Kendi kaleye goller (~10) hariç** — şut değildir; resmi 117 golün 107'si şut kaynaklı.
  PK seri atışları (period 5) hariç.
- **Duran top (set-piece):** `play_pattern` ∈ {From Corner, From Free Kick} **veya**
  `shot_type` == Penalty. Taç-kaynaklı (From Throw In) ve kontra açık oyun sayılır.
- **Konum:** StatsBomb saha koordinatı (120×80). PA içi: x≥102 & 18≤y≤62;
  6-yarda: x≥114 & 30≤y≤50. Mesafe = kaleye (120,40) öklit uzaklığı (yarda).
- **Vücut bölümü:** shot_body_part (Right/Left Foot, Head, Other).

## Ana Bulgular (özet)
- Ortalama gol dakikası 50.0; %56 ikinci yarı, %25 75'+.
- %83 ceza sahası içi; ortalama 13.5 yarda.
- Duran top %36 (korner 15 / serbest vuruş 14 / penaltı 9); kafa golü %17.
- Takım duran-top: Polonya %100, Türkiye %50 (4/8), şampiyon İspanya %21.

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/euro2024_matches.csv` | 51 maç meta verisi |
| `data/euro2024_shots.csv` | Tüm şutlar (konum/oyun-deseni/vücut/xG/dakika) |
| `data/results_euro.json` | Hesaplanan tüm sonuçlar (rapor girdisi) |
| `fig/fig1_timing.png` | Gol zaman-dağılımı |
| `fig/fig2_locations.png` | Sahada gol konumları (durum renkli) |
| `fig/fig3_howscored.png` | Durum + vücut bölümü kırılımı |
| `fig/fig4_setpiece_team.png` | Takım bazlı duran top bağımlılığı |
| `fig/fig5_xg_distance.png` | Durum bazlı xG + mesafe dağılımı |
| `report/euro2024_goals_report.pdf` | ✅ Nihai Japonca rapor (6 sayfa) |

> Veri kamuya açık; erişim 2026-07. Atıf: **StatsBomb Open Data**.
