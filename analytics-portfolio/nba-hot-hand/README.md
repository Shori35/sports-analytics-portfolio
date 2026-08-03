# 🏀 NBA "Hot Hand" — İstatistiksel Hipotez Testi

"Hot hand" (bir şut atınca sonraki de girer) sporun en ünlü istatistik tartışmalarından. Her
oyuncunun şutları maç-içi kronolojik sıralanıp **direkt önceki isabet vs önceki ıska** sonrası
başarı oranı kıyaslanır ve fark **maç-içi permütasyon testi** ile sınanır (sıra bozulur ama her
maçın isabet sayısı korunur = "akış yoksa" boş dağılım). (Teknik: hipotez testi + permütasyon.)

## 📌 Ana Bulgular
- **Hot hand desteklenmiyor:** önceki isabet sonrası %47.2, önceki ıska sonrası %49.2 → fark
  **−1.95%** (negatif!). Tek-yönlü p=1.00 → "sonraki de girer" kanıtı yok.
- **Üst üste isabet sonrası da düşüyor:** ıska sonrası %49.2 → 1 isabet %47.4 → 2 %46.6 → 3+ %47.5.
  "Isınmış" sezgisi tutmuyor.
- **Bireyler simetrik:** sadece 4/25 oyuncuda pozitif etki; 0 etrafında dağılıyor.
- **Yorum (önemli):** "isabet ıskayı çağırır" değil; isabet sonrası **daha zor/markajlı** şut
  seçilir + savunma sıkışır → küçük negatif bunun sonucu. Psikoloji değil **şut seçimi**.
- **İstatistik notu:** naif farkta Miller-Sanjurjo (2018) küçük-örneklem bias'ı var; ama
  permütasyon boş dağılımın merkezi −0.15% (ihmal edilebilir), gözlem bunu aşıyor → bias'la
  açıklanamayan gerçek eğilim.

## 📂 Çalıştırma
```
.venv\Scripts\python.exe nba-hot-hand\01_fetch.py     # top-25 shooter shot logs (nba_api)
.venv\Scripts\python.exe nba-hot-hand\02_analyze.py   # permütasyon testi → fig/fig1-4 + results
.venv\Scripts\python.exe nba-hot-hand\03_report.py    # → report/nba_hot_hand_report.pdf
```

## 📊 Grafikler
1. **fig1_player_scatter** — oyuncu: önceki-ıska sonrası vs önceki-isabet sonrası (köşegen=fark yok).
2. **fig2_permutation** — maç-içi permütasyon boş dağılımı + gözlem (sol uçta).
3. **fig3_streak** — üst üste isabetten sonra başarı oranı.
4. **fig4_player_D_dist** — oyuncu-bazlı etki D dağılımı (0 merkezli).

## ⚠️ Sınırlamalar
Yüksek-hacimli 25 shooter, tek sezon. Şut zorluğu (mesafe/markaj) kontrol edilmedi → gözlenen
negatif etki şut-seçimi karışımını içerir. "Akış"ı zaman-penceresiyle tanımlayan başka yöntemler
de var; hot hand'in kesin tanımı tartışmalıdır. *Detay: SOURCES.md*
