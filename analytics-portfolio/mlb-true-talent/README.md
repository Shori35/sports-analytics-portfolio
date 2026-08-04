# ⚾📊 MLB "True Talent" Batting Average — Empirical Bayes (Shrinkage)

10 vuruşta 4 isabet (.400) ile 500'de 150 (.300) — hangisi gerçekten daha iyi? Az örneklemdeki
uç ortalamalar çoğunlukla **gürültü**dür. **Empirical Bayes (shrinkage)** her oyuncunun
ortalamasını lig dağılımına (prior) **örneklem sayısına bağlı bir güçle** çeker: az AB → çok
çekilir, çok AB → az. (Yeni teknik: Bayesçi/shrinkage tahmini.)

## 📌 Ana Bulgular
- **Prior:** lig ortalama dağılımına Beta(α≈74, β≈217) uydu (ort. **.253**); shrinkage gücü
  **~291 AB** — bu kadar AB'ye ulaşana dek prior veriden baskın.
- **Gerçek yetenek zirvesi:** **Judge (.304)**, Bichette (.292), Wilson/Springer (.289) — yüksek AB
  ile desteklenmiş, güven aralıkları da yüksekte.
- **Küçük örneklem yanılsaması:** 15-99 AB'deki .400+ veya .050- ortalamalar tahminde büyük ölçüde
  ortalamaya çekilir; "sezon başı çıkış/çöküş"ün çoğu şanstır.
- **Belirsizlik açık:** her tahmine %90 güven aralığı — az AB'de geniş, "bilinmezliği" dürüstçe gösterir.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe mlb-true-talent\01_fetch.py     # MLB Stats API tüm hitters H/AB
.venv\Scripts\python.exe mlb-true-talent\02_analyze.py   # Beta-binom empirical Bayes → fig/fig1-4
.venv\Scripts\python.exe mlb-true-talent\03_report.py    # → report/mlb_true_talent_report.pdf
```

## 📊 Grafikler
1. **fig1_funnel** — AB (log) vs ortalama; raw fanning-out vs shrunk funnel.
2. **fig2_illusions** — küçük örneklem uçları: raw → shrunk okları.
3. **fig3_true_talent** — gerçek-yetenek liderleri + %90 güven aralığı.
4. **fig4_prior** — lig dağılımı + uydurulmuş Beta prior.

## ⚠️ Sınırlamalar
Ortalama yeteneğin sadece bir kısmı (OBP/SLG ayrı). Prior o sezonun regülasyon oyuncularından
tahmin edildi; tüm oyuncular tek dağılımdan varsayıldı (pooling). Tek sezon. *Detay: SOURCES.md*
