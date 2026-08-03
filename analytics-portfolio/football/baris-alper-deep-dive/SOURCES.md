# Veri Kaynakları ve Referanslar — Barış Alper Yılmaz (Galatasaray)

## Birincil Veri Kaynağı
- **FBref (Sports Reference) — Barış Alper Yılmaz oyuncu sayfası.**
  Veri, **kullanıcı tarafından FBref'ten dışa aktarılıp** (tabloların "Share & Export
  → Get table as CSV" özelliğiyle) paylaşıldı; `data/raw_*.csv` altında.

  | Dosya | FBref tablosu | İçerik |
  |-------|---------------|--------|
  | `raw_career.csv` | All Competitions Stats (Shooting / Playing Time / Miscellaneous) | sezon-sezon 90s, gol, şut, kros, faul, top kazanma, +/-90, On-Off |
  | `raw_goallog.csv` | Goal Log + Assist Log | her golün/asistin tarihi, yarışma, rakip, **dakika, asist eden / golcü** |
  | `raw_matchlog.csv` | 2025-2026 Match Logs (Summary, All Competitions) | maç maç poz., dakika, gol, asist, şut, kros, faul, top kazanma |

## 🔴🟡 Kritik Filtre: yalnızca Galatasaray
Sağlanan dosyalar **milli takım (Türkiye) maçlarını da içeriyor** (Dünya Kupası 2026,
Dünya Kupası elemeleri, UEFA Uluslar Ligi, hazırlık maçları). Bu analiz **kulüp (Galatasaray)
odaklı** olduğundan, tüm milli takım satırları **çıkarıldı**:
- `raw_goallog.csv` / assist log: `Squad == "Galatasaray"` filtresi (37 golün 32'si, 31 asistin 28'i GS).
- `raw_matchlog.csv`: `Squad` alanı "Galatasaray" içeren satırlar (SL = "Galatasaray", UCL = "tr Galatasaray"); "tr Türkiye" satırları hariç.
- `raw_career.csv`: zaten kulüp (Galatasaray) sezon satırları; yarışma bazında Süper Lig / UCL / Avrupa Ligi ayrımı yapıldı; Süper Lig kariyer eğrisi için kullanıldı.

## Neden FBref export (StatsBomb / script değil)?
- StatsBomb açık verisi **Türkiye Süper Ligi'ni kapsamıyor**. FBref'te veri var ama
  **script erişimi CAPTCHA/bot-korumasına** takılıyor (aşılmadı). Çözüm: kullanıcı kendi
  tarayıcısından **meşru CSV export** etti → analiz bu CSV'lerden **tam tekrar üretilebilir**.

## Önemli Sınır: xG / xA / konum yok
FBref, **Süper Lig için xG/xA, şut konumu, vücut bölümü verisi sağlamıyor**. Bu analiz
**gerçek sayım istatistikleri** (gol, şut, isabet, kros, faul, top kazanma) **+ gol
zamanlaması** (Goal Log) **+ assist bağlantıları** (kim → kim) temellidir; şansın
"kalitesi" (xG/xA) değerlendirilmemiştir.

## Metrik Tanımları
- **90'da (per-90):** ilgili toplam / (dakika / 90). 2025-26 rol kartı ve lig-UCL kıyası bu bazda.
- **Kariyer eğrisi:** `raw_career.csv`'den yalnızca **1. Süper Lig** sezon satırları
  (kupalar/Avrupa ayrı; milli takım zaten yok).
- **Gol zamanlaması:** Goal Log dakikası; "45+X" ve "90+X" taban dakikaya indirgenir;
  120' (UCL playoff uzatması) "90+" kovasında. Ortalama: taban dakika.
- **Assist bağlantıları:** Goal Log'da "Assist" = onu asist eden; Assist Log'da "Scorer"
  = onun asist ettiği golcü. Yalnızca Galatasaray satırları.
- **Pozisyon:** Match Log "Pos" (FW / AM / LM …) — çoklu rol göstergesi.

## Ana Bulgular (özet)
- Süper Lig gol: 0, 4, 6, 12, 8 (2021-22 → 2025-26); kros: 11, 34, 79, 105, 131.
- 2025-26 Süper Lig: 30 maç, 2306 dk, 8 gol + 11 asist (90'da G+A 0.74); UCL: 12 maç, 1+1 (0.18).
- GS kariyer: 32 gol (ort. 49'), 28 asist. En çok asist ettiği: İcardi (5), Osimhen (3).

## Referanslar
- FBref / Sports Reference: https://fbref.com/ (Barış Alper Yılmaz oyuncu sayfası).
- Not: veriler kullanıcı tarafından dışa aktarıldığı tarih itibarıyladır (2025-26 sezonu dahil).
