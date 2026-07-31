# ⚽🇪🇺 UEFA EURO 2024 — Kapsamlı Gol Analizi

Futbol modülünün **gol yapısı (goal anatomy)** analizi. Diğer sacker analizleri golün
*verimliliğini* (xG, dönüşüm) sorarken, bu çalışma golün **yapısını** betimler:
**ne zaman, nereden, nasıl** atılıyor — ve her takımın **duran top (set-piece) bağımlılığı**.

> **Not:** Kullanıcının asıl isteği J.League'di; ancak J.League için ücretsiz/izinli
> olay-düzeyi veri (konum/tip/dakika) yok (StatsBomb kapsamıyor; FBref J1 CAPTCHA/bot-koruması
> veriyor — CAPTCHA aşılmadı). Aynı kapsamlı gol analizi, StatsBomb'un ücretsiz ve **eksiksiz**
> kapsadığı EURO 2024 (51 maç, 24 takım) verisine uygulandı.

---

## 📌 Ana Bulgular (107 gol, şut kaynaklı)

- **Ne zaman:** Ortalama gol dakikası **50.0**; gollerin **%56'sı ikinci yarıda**,
  **%25'i 75. dakikadan sonra**. Turnuva geç-gol ağırlıklıydı.
- **Nereden:** Gollerin **%83'ü ceza sahası içinden**, ortalama **13.5 yarda** mesafeden.
  Uzak mesafe golü istisna → asıl mesele ceza sahasına girebilmek.
- **Nasıl:** **Duran top (korner+serbest vuruş+penaltı) tüm gollerin %36'sı**
  (korner 15, serbest vuruş 14, penaltı 9). **Kafa golü %17**.
- **Takım farkı:** Duran top bağımlılığı çok değişken — Polonya %100, İtalya %67,
  **Türkiye %50 (8 golün 4'ü)** 🇹🇷; buna karşın **şampiyon İspanya en düşüklerden %21**
  (çoğu açık oyun). Duran top bağımlılığı = takım kimliği.

---

## 📂 Klasör Yapısı & Çalıştırma

```
euro2024/
├── 07_fetch_euro2024.py    # StatsBomb'dan tüm şutları çek → data/euro2024_shots.csv
├── 08_analyze_euro2024.py  # zaman/konum/nasıl + takım duran-top → fig/fig1-5, results_euro.json
├── 09_report_euro2024.py   # → report/euro2024_goals_report.pdf
├── data/   # euro2024_matches.csv, euro2024_shots.csv, results_euro.json
├── fig/    # fig1_timing, fig2_locations(saha), fig3_howscored, fig4_setpiece_team, fig5_xg_distance
├── report/euro2024_goals_report.pdf   # ✅ 6 sayfa Japonca PDF
├── README.md
└── SOURCES.md
```

```bash
# portfolyo kökünden, sırayla:
.venv\Scripts\python.exe football\euro2024\07_fetch_euro2024.py
.venv\Scripts\python.exe football\euro2024\08_analyze_euro2024.py
.venv\Scripts\python.exe football\euro2024\09_report_euro2024.py
```

`07` StatsBomb'dan veriyi çeker (internet, ~1-2 dk); `08`/`09` kaydedilmiş CSV'den çalışır.

## 🔬 Metodoloji

- **Veri:** StatsBomb Open Data — EURO 2024 (comp 55 / season 282), event düzeyi tüm şutlar.
  Konum (x,y), oyun-deseni, vücut bölümü, teknik, xG, dakika kullanıldı.
- **Duran top tanımı:** korner-kaynaklı (From Corner) + serbest-vuruş-kaynaklı
  (From Free Kick) + penaltı. Taç ve kontra atağı açık oyuna dahil.
- **Kapsam:** Şut kaynaklı goller. **Kendi kaleye goller (~10) hariç** (şut değil);
  PK seri atışları da hariç.

## ⚠️ Sınırlamalar

- Tek turnuva (51 maç, 107 gol) → takım başına duran-top oranları küçük örneklem
  (3 golün altındaki takımlar grafiklerden çıkarıldı).
- Konum/xG StatsBomb model/ölçüm değerleridir; kendi kaleye goller kapsam dışı.

---
*Spor Analitiği Portfolyosu · Futbol modülü · EURO 2024 gol yapısı · Veri: StatsBomb*
