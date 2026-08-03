# 🗄️ SQL Katmanı — PostgreSQL Analitik Ambar

Portfolyo verilerini (warehouse/marts/) PostgreSQL'e yükleyip **analitik SQL** becerisini
gösterir: CTE'ler, pencere fonksiyonları (RANK / LAG / PERCENT_RANK / hareketli ortalama),
koşullu toplama ve tablolar arası join'ler.

## Kurulum
1. PostgreSQL çalışıyor olmalı (bu makinede **PostgreSQL 14** kurulu).
2. `sql/.env.example` → `sql/.env` kopyala ve şifreni yaz:
   ```
   DATABASE_URL=postgresql+psycopg2://postgres:SIFRE@localhost:5432/sports_analytics
   ```
   > `sql/.env` **gitignore'ludur** — şifre repoya asla girmez.
3. Marts'ı üret (gerekirse): `python warehouse/build_marts.py`

## Çalıştırma
```
python sql/01_load.py          # DB'yi oluşturur, schema.sql'i kurar, 6 mart'ı yükler
python sql/02_run_queries.py   # queries.sql'deki 8 analitik sorguyu çalıştırıp yazdırır
```

## Dosyalar
| Dosya | Ne yapar |
|-------|----------|
| `schema.sql` | `sports` şeması + 6 tablo (açık DDL, tipler, PK'ler) |
| `01_load.py` | ETL: DB oluştur → şema → marts'ı yükle (SQLAlchemy + pandas) |
| `queries.sql` | 8 analitik sorgu (pencere fonksiyonları, CTE, join, CASE) |
| `02_run_queries.py` | queries.sql'i çalıştırıp sonuçları yazdırır (tekrar üretilebilirlik) |
| `db.py` | bağlantı yardımcısı (.env okur) |

## Sorgu vitrini (queries.sql)
1. Sezon içi "en şanslı" vurucular — `RANK() OVER (PARTITION BY year ...)`
2. Aşırı-performans geri döner mi? — `LEAD()` ile ertesi yıl wOBA değişimi (regression to mean)
3. Pozisyona göre en iyi savunmacılar — `PERCENT_RANK() OVER (PARTITION BY position ...)`
4. NBA yaş eğrisi — yaşa göre `AVG(pts36)`, `HAVING COUNT(*) >= 20`
5. NFL QB çeyrekleri — lig ortalamasıyla CTE + `CASE`
6. Clutch yükselen/küçülen — `UNION ALL` ile uçlar
7. Vurucunun 3-yıllık hareketli xwOBA'sı — `AVG(...) OVER (... ROWS BETWEEN 2 PRECEDING ...)`
8. Portfolyo kataloğu — `STRING_AGG(...) FILTER (WHERE is_signature = 1)`

## Neden bu katman?
`warehouse/marts/` tek doğruluk kaynağı; hem bu SQL katmanını hem Tableau extract'ini besler →
veri, veritabanı ve dashboard asla birbirinden sapmaz (analytics-engineering pratiği).
