# Veri Kaynakları ve Referanslar — CL Ball-in-Play

## Birincil Veri Kaynağı
- **StatsBomb Open Data**, `statsbombpy`. Competition 16 (Champions League), 15 final
  (1999/2000 – 2018/19). Her olay: minute, second, period, possession, play_pattern, type.
  → `data/cl_events.csv`, `data/cl_finals.csv`.

## Yöntem: efektif oyun süresi (tahmin)
- **Oynanan süre (period başına):** o periyottaki max(dakika·60+saniye) − min(...); periyot 1-4
  toplanır (penaltı seansı = period 5 hariç).
- **Ölü zaman:** her possession'ın başlangıç/bitiş zamanı hesaplanır. Ardışık iki possession aynı
  periyotta ve **sonraki possession bir yeniden-başlatma** ile başlıyorsa (From Throw In / Corner /
  Goal Kick / Free Kick / Kick Off), aradaki boşluk ölü zaman sayılır. Tek boşluk **120 sn ile
  sınırlanır** (devre arası / VAR / sakatlık gibi uç boşlukları dışlamak için).
- **Ball-in-play = oynanan süre − ölü zaman.** Efektif oran = BIP / oynanan.
- Tip bazında ölü zaman ve sayım da toplanır (durak nedeni analizi).

## Önemli Sınırlar
- Topun **çıktığı kesin an StatsBomb'da yok**; ölü zaman possession'lar arası boşluktan **tahmindir**.
  Kısa duraklar, avantaj sırasındaki kesintiler tam yakalanamaz → BIP'i **hafif fazla** tahmin
  edebilir (buradaki ~%63, saha çalışmalarındaki ~%55-58'den yüksekçe).
- Yalnız CL **finalleri** (yüksek gerginlik, genel maçtan farklı olabilir); 15 maç, seyrek yıllar.
- Uzatmaya giden maçlar toplam oyun süresini artırır; efektif *oran* ile karıştırılmamalı.

## Referanslar
- Ball-in-play / "effective playing time" kavramı (CIES, Opta çalışmaları). StatsBomb Open Data.
