# Kaynaklar — İspanya EURO 2024 Pas Ağı

## Veri Kaynağı
- **StatsBomb Open Data** — UEFA Euro 2024 (comp 55 / season 282), İspanya'nın 7 maçı,
  `statsbombpy` event verisi. Completed paslar (pass_outcome boş, recipient dolu).

## Yöntem
- **Yön:** StatsBomb açık verisi takımı her iki devrede sol→sağ normalize eder (kaleci daima
  düşük x). Bu yüzden ham konum doğrudan kullanılır (period-flip GEREKMEZ — denendi, veriyi bozuyor).
- Düğüm = oyuncunun ortalama pas-başlangıç konumu; boyut = pas katılımı (atılan+alınan).
- Kenar = (passer→recipient) sayısı; ana 14 oyuncu; kombinasyon = çift-yön toplam.

## Ana Sayılar
En çok pas: Laporte 456, Rodri 411, Fabián Ruiz 388, Le Normand 325, Cucurella 336.
En güçlü kombo: Cucurella↔Laporte 166, Fabián Ruiz↔Rodri 145, Carvajal↔Le Normand 133.

## Üretilen Dosyalar
`data/spain_passes.csv`, `results_network.json`; `fig/net_fig1-3_*.png`;
`report/euro2024_passing_network_report.pdf`.

## Sınırlamalar
Ortalama konum 7 maç geneli (rakip/dizi/kadro ortalanır); sadece completed paslar; ana 14 oyuncu.

> Erişim 2026-08. Atıf: **StatsBomb Open Data**.
