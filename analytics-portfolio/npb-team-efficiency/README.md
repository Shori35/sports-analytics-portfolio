# ⚾🇯🇵 NPB 2024 Team Efficiency & Pythagorean (Japanese Pro Baseball)

Japon profesyonel beyzbolu (NPB) 12 takımı için, MLB'de kullandığım aynı çerçeve: **Pythagorean
beklenen galibiyet** (averajdan) vs gerçek rekor = **şans**. Averaj, gerçek gücü ölçer.

## 📌 Ana Bulgular
- **Averaj galibiyeti belirler:** averaj↔galibiyet r=0.96; Pythagorean ortalama hata ~3 galibiyet.
- **Ezici güç:** **Hawks (SoftBank)** averaj **+217**, 91 galibiyet — 2024'ün en baskın takımı.
- **En şanslı:** Eagles (+7.8), Dragons (+7.6) — yakın maçları kazanıp averajlarının üstüne çıktılar.
- **Seri (Central) vs Pasifik (Pacific):** grafiklerde renkle ayrıştırıldı; Pacific üstü (Hawks/Fighters) güçlü.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe npb-team-efficiency\01_fetch.py     # npb.jp takım batting+pitching (paylaşımlı)
.venv\Scripts\python.exe npb-team-efficiency\02_analyze.py   # Pythagorean → fig/fig1-3 + results_npb.json
.venv\Scripts\python.exe npb-team-efficiency\03_report.py    # → report/npb_team_efficiency_report.pdf
```
> `01_fetch.py` paylaşımlı: `npb-league-style` modülü de `data/npb_teams_2024.csv`'yi kullanır.

## 📊 Grafikler
1. **fig1_pyth** — gerçek vs Pythagorean galibiyet oranı (seri kırmızı/pasifik mavi).
2. **fig2_luck** — şans (gerçek−beklenen galibiyet) sıralaması.
3. **fig3_off_def** — hücum vs savunma (sayı/maç), boyut=galibiyet.

## 🔧 Veri notu
Takım W/L, **pitching tablosundan** alınır (bir takımın pitching kaydı = takım rekoru). npb.jp
sayfaları UTF-8 (encoding düzeltildi); JP takım adları İngilizceye maplendi.

## ⚠️ Sınırlamalar
Pythagorean bir yaklaşımdır (k ortam-bağımlı). NPB'de beraberlik var (win% = W/(W+L)). Tek sezon.
*Detay: SOURCES.md*
