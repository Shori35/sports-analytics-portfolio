# Veri Kaynakları ve Referanslar — B.League Efficiency

## Birincil Veri Kaynağı
- **RealGM** — Japanese B.League (league id 105), 2025-26. team / opponent / advanced tabloları.
  URL: https://basketball.realgm.com/international/league/105/Japanese-BLeague/team-stats
- **Erişim:** RealGM scriptli istekleri **403** ile bloklar (Cloudflare tarzı). Veri, **Kyoto
  Hannaryz** modülü için **in-app tarayıcı** (navigate + javascript_tool ile tablo satırlarını
  çıkarma) yöntemiyle alınmış ve CSV'ye kaydedilmişti; bu modül o lig-geneli tabloları yeniden
  kullanır (`../kyoto-hannaryz/data/` → yerel `data/`). 26 takım.

## Metrik Tanımları
- **ORtg / DRtg:** 100 possession başına üretilen / yenilen sayı (RealGM advanced).
- **eDiff:** ORtg − DRtg (net verim). **Pace:** possession/48dk. **TS%:** true shooting.
- **TOV%:** possession başına top kaybı oranı.

## Önemli Sınırlar
- RealGM'in **türev/tahmini** değerleri (possession tahmini dahil) kullanılır; kesin resmi Bリーグ
  verisi olmayabilir. Veri sezon içi bir anlık görüntü olabilir (kesinleşmemiş).
- Rakip kalitesi ve fikstür zorluğu kontrol edilmedi. Tek sezon.

## Referanslar
- RealGM International (B.League). Dean Oliver, "Basketball on Paper" (efficiency/four factors).
