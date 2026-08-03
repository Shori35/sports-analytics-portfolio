# 🏀⏱️ NBA Shot-Clock Usage Index (Team + Superstar)

24 saniyelik şut saatini **ne zaman kullandıkları** takım/oyuncu stilini gösterir. Her şutu 6 şut-saati
bandına ayırıp bandın orta saniyesiyle ağırlıklandırarak tek bir **şut-saati index'i** (şut anında
ortalama kalan saniye) tanımladım. Yüksek = erken atış (hızlı hücum/catch&shoot), düşük = topu geç
saniyeye kadar tutma (izolasyon). *(Kullanıcı özel isteği.)*

## 📌 Ana Bulgular
- **Lig ort. index 12.3s.** En hızlı: **Grizzlies (13.3s)**, Hawks, Bulls (erken atış / tempo).
  En yavaş: Suns/Magic/Nets (~11.6s — half-court'ta işleyip geç atan).
- **Topu en geç saniyeye tutan yıldızlar:** Harden (%28 geç-atış), Adebayo, **Şengün (%24)**, DeRozan,
  Schröder — topa hâkim yaratıcılar / son çare. En erken atanlar: Braun, Poole, Giddey (transition/C&S).
- **Geç atış = düşük verim:** FG% erken banttan (24-22s → %59) süper-geç banda (4-0s → %36) monoton
  düşüyor — "şut saatini tüketmenin" (acele zor şut) maliyeti.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-shot-clock\01_fetch.py     # takım+oyuncu şut-saati split (nba_api)
.venv\Scripts\python.exe nba-shot-clock\02_analyze.py   # index → fig/fig1-4 + results
.venv\Scripts\python.exe nba-shot-clock\03_report.py    # → report/nba_shot_clock_report.pdf
```

## 📊 Grafikler
1. **fig1_team_index** — takım şut-saati index sıralaması.
2. **fig2_fgpct_by_clock** — banda göre lig FG% (geç = düşük).
3. **fig3_star_index** — yıldızlar: erken-atış vs geç-tutma (geç-atış %'si etiketli).
4. **fig4_team_profiles** — en hızlı 4 vs en yavaş 4 takımın band profili.

## ⚠️ Sınırlamalar
Index bandın orta saniyesine dayalı yaklaşımdır (band-içi dağılım yok). Yalnız FGA; faul çektirme/pas
yok. Transition'ın kolay sayıları erken bandın FG%'sini şişirir (erken hep "iyi" demek değil). Tek sezon.
*Detay: SOURCES.md*
