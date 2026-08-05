# 🏀🇹🇷 Alperen Şengün 2025-26 Derinlemesine (v2)

Houston'un Türk pivotu — "pas dağıtan büyük adam" profili, lig içindeki yeri, on/off etkisi
ve **veri-güdümlü** benzer-oyuncu analizi.

### 🆕 v2 güçlendirmeleri (profesyonel review sonrası)
1. **Veri-güdümlü comps (kNN):** el-seçimi Jokić/Sabonis yerine, 8 indikatörü standartlaştırıp
   Şengün'e **sayısal en yakın oyuncuları** çıkardık → Scottie Barnes, Cooper Flagg, **LeBron**,
   Jalen Johnson, Banchero. Yani Şengün istatistiksel olarak geleneksel pivot değil, **top tutan
   büyük forvet (point-forward)** — recruiter'a objektif, savunulabilir bir kimlik.
2. **Bootstrap %95 CI:** Şengün'ün 72 maçlık logunu yeniden örnekleyerek percentil sıralamalarına
   güven aralığı. Elit metrikleri (asist [83-92], rib [88-94], blok [82-94]) **dar/sağlam**;
   TS% [7-69] ve STL [48-91] **geniş/belirsiz** → dürüst okuma.

## 📌 Ana Bulgular
- **Elit çok-yönlü pivot:** 20.4 sayı / 6.2 asist / 8.9 rib. Percentil (主力内): sayı 80,
  asist 87, rib 92, blok 90, AST% 84 — **pivot için olağanüstü playmaking** (CI'lar dar = sağlam).
- **Veri-güdümlü kimlik:** en yakın komşular point-forward'lar (Barnes/Flagg/LeBron/Banchero) —
  geleneksel pivot kıyasından daha isabetli.
- **Gelişim = verimlilik:** TS% %57 (30. percentil) — ama CI geniş (belirsiz, genelde ortalama-altı).
- **On/off (nüanslı):** hücum onunla daha iyi (117.1 vs 113.4) ama takım Net'i onsuz daha yüksek
  (+8.2 vs +3.4) — savunma açığı. Hücum motoru; savunma gelişime açık.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe sengun-deep-dive\01_fetch_data.py   # nba_api base/adv + on/off + maç logu
.venv\Scripts\python.exe sengun-deep-dive\02_analyze.py      # kNN + bootstrap → fig1-4, results_sengun.json
.venv\Scripts\python.exe sengun-deep-dive\03_report.py       # → report/sengun_deep_dive_report.pdf
```

## ⚠️ Sınırlamalar
On/off betimleyici (birlikte oynayan oyuncular/rakip/örnekleme bağımlı, nedensel değil);
percentil 主力 (GP≥40, 24+ dk) içinde; CI yalnız box-score'dan hesaplanabilen metrikler için;
tek sezon. *Veri: stats.nba.com. Detay: SOURCES.md*
