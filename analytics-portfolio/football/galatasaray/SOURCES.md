# Veri Kaynakları ve Referanslar — Galatasaray 2025-26

## Birincil Veri Kaynağı
- **FBref (Sports Reference) — Galatasaray 2025-26** (Süper Lig + Şampiyonlar Ligi).
  Veri, **kullanıcı tarafından FBref'ten CSV olarak dışa aktarılıp** (her tablonun
  "Share & Export → Get table as CSV" özelliğiyle) paylaşıldı; `data/raw_*.csv` altında.
- Alınan tablolar (her biri iki yarışma ayrı, gerekli yerlerde For/Against):
  | Dosya | FBref tablosu | İçerik |
  |-------|---------------|--------|
  | `raw_fixtures.csv` | Scores & Fixtures | sonuç, GF/GA, topa sahiplik, dizil., ev/dep. |
  | `raw_shooting.csv` | Shooting (maç log) | Sh, SoT, SoT%, G/Sh, G/SoT, PK (kendi+rakip) |
  | `raw_misc.csv` | Miscellaneous | kart, faul, ofsayt, kros, kesme, OG (kendi+rakip) |
  | `raw_standard.csv` | Standard Stats | oyuncu gol/asist/PK/dakika |
  | `raw_goalkeeping.csv` | Goalkeeping | kurtarış, Save%, CS (UCL temiz; SL kısmen eksik) |
  | `raw_goallogs.csv` | Goal Logs | **her gol/yenen golün dakikası, golcü, asist, OG** |
  | `raw_osimhen_matchlog.csv` | V. Osimhen — Match Logs (Summary) | maç maç dakika/gol/asist/şut/SoT (on/off için) |

## Neden FBref export (StatsBomb değil)?
- StatsBomb açık verisi **Türkiye Süper Ligi'ni ve 2025-26 UCL'yi kapsamıyor** (kontrol
  edildi). FBref'te Galatasaray verisi var ama **script erişimi CAPTCHA/bot-korumasına**
  takıldı (J.League denemesinde otomatik CAPTCHA çözümü tetiklendi → durduruldu, aşılmadı).
- Çözüm: kullanıcı FBref'e kendi tarayıcısından erişip tabloları **meşru şekilde CSV
  export** etti; analiz bu CSV'lerden çalışır → **tam tekrar üretilebilir**.

## Önemli Sınır: xG / konum yok
FBref, **Süper Lig için xG, şut mesafesi/konumu, vücut bölümü verisi sağlamıyor** (Opta
ileri verisi bu ligde yok). Dolayısıyla bu analiz **gerçek sayım istatistikleri**
(şut, isabet, gol, kart, kros...) **+ gol zamanlaması** (Goal Logs) temellidir;
chansın "kalitesi" (xG) değerlendirilmemiştir.

## 🆕 v2: SL-vs-UCL İstatistiksel Kontrast
- **Soru:** "iç sahada kral, Avrupa'da gerçeklik" farkı gerçek mi, yoksa 12 UCL maçının şansı mı?
- **Yöntem (Osimhen imza projesiyle aynı):** her metrik için maç-bazlı **bootstrap %95 CI**
  (iki kulvar bağımsız yeniden örneklenir) + **permütasyon testi** (kulvar etiketleri karıştırılıp
  gözlenen fark ne kadar sıra dışı; 10,000 tekrar). Relatif-% bazı tabanlar negatif/sıfıra yakın
  olduğu için **standartlaştırılmış etki** (fark ÷ bootstrap SD) ile görselleştirildi (fig7).
- **Sonuç:** şut farkı (p=0.018) ve top hakimiyeti (p=0.001) UCL'de **anlamlı** düşüyor;
  gol/yenen/dönüşüm farkları yön olarak UCL aleyhine ama 12 maçla **anlamlı değil**.

## Metrik Tanımları
- **Dönüşüm (G/Sh):** gol / şut. **Şut farkı:** kendi şut − rakip şut (maç başı).
- **Gol zamanlaması:** Goal Logs'taki dakika; 45+X → "45+", 90+X → "90+", >90 → "延長"
  (uzatma, UCL playoff). Ortalama: saat dakikası (base).
- **Duran top:** *Bu veri setinde ayrıştırılamaz* (Goal Logs gol tipini vermez; sadece OG işaretli).
- Gol sayıları rakip oyuncuların **kendi kalelerine** attıkları golleri içerir
  (Süper Lig 4, UCL 1); golcü sıralamasında OG hariç.

## Ana Bulgular (özet)
- Süper Lig: 24-5-5, 77 puan, +47; şut farkı +6.2/maç; dönüşüm 0.14; yenen 0.88/maç.
- UCL: 5-1-6, R16; şut farkı −2.4/maç; dönüşüm 0.11; yenen 1.67/maç.
- Osimhen 22 gol (UCL 7); Icardi 14 (yalnız lig). 75'+ gollerin ~%23'ü (ligde geç-gol gücü).

## Üretilen Dosyalar
| Dosya | İçerik |
|-------|--------|
| `data/results_gala.json` | Hesaplanan tüm sonuçlar (rapor girdisi) |
| `fig/fig1-6_*.png` | Atak / savunma / şut farkı / zamanlama / stil / golcüler |
| `fig/fig7_contrast.png` | 🆕 SL-vs-UCL standartlaştırılmış etki + CI/permütasyon (anlamlılık) |
| `report/galatasaray_2025_26_report.pdf` | ✅ Takım analizi — Japonca rapor (9 bölüm) |
| `fig/onoff_fig1-4_*.png` | Osimhen on/off grafikleri (takım / sonuç / katkı / zaman çizelgesi) |
| `data/results_osimhen.json` | Osimhen on/off hesap sonuçları |
| `report/osimhen_onoff_report.pdf` | ✅ Osimhen ON/OFF — Japonca rapor (4 sayfa) |
| `fig/net_fig1-4_*.png` | Gol yaratım ağı grafikleri (ağ / yaratıcı-bitirici / kombo / yayılım) |
| `data/results_network.json` | Assist ağı hesap sonuçları |
| `report/galatasaray_assist_network_report.pdf` | ✅ Gol yaratım ağı — Japonca rapor (4 sayfa) |

> Veri: FBref / Sports Reference (kullanıcı CSV export'u), erişim 2026-07.
> Atıf gereği: **FBref / Sports Reference**.
