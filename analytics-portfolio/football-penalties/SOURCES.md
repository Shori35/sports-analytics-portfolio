# Veri Kaynakları ve Referanslar — Penalty Placement & Conversion

## Birincil Veri Kaynağı
- **StatsBomb Open Data**, `statsbombpy`. Taranan 5 turnuva:
  | Turnuva | competition_id, season_id |
  |---------|---------------------------|
  | FIFA World Cup 2022 | 43, 106 |
  | FIFA World Cup 2018 | 43, 3 |
  | UEFA Euro 2024 | 55, 282 |
  | UEFA Euro 2020 | 55, 43 |
  | Copa America 2024 | 223, 282 |
- Her maçın event'leri çekilip `type=='Shot'` & `shot_type=='Penalty'` filtresi uygulandı.
  → `data/penalties.csv` (272 penaltı; hepsi varış noktalı; 181 seri + 91 maç-içi).

## Metrik / Geometri Tanımları
- **shot_end_location = [x, y, z]:** x≈120 (kale çizgisi), **y = yatay** konum, **z = yükseklik** (yarda).
- **Kale geometrisi (StatsBomb):** direkler y=36 ve y=44 (genişlik 8), üst direk z=2.67.
- **Yatay bölge:** sol (y<38.67) / merkez (38.67-41.33) / sağ (y>41.33).
- **Yükseklik:** alçak (z<1.33) / yüksek (z≥1.33). 6 bölge = yatay × yükseklik.
- **Gol oranı:** ilgili bölgede gol / toplam. **İsabet:** y∈[36,44] & z≤2.67.

## Önemli Sınırlar
- Varış noktası, topun **ulaştığı** yerdir — kıcının **niyeti** değil (auta giden şut = sapmış niyet).
  Dolayısıyla "nereye nişan alındı" değil "nereye gitti" ölçülür.
- Kaleci yön/boy, kıcı ayak tercihi kırılımı bu raporda sınırlı tutuldu.
- Seri (shootout) ve maç-içi penaltılar birleştirildi; psikolojik/bağlamsal fark olabilir.
- Yön (sol/sağ) sabit-kamera/normalize referansına göredir; kaleci perspektifiyle ters olabilir.

## Referanslar
- StatsBomb Open Data: https://github.com/statsbomb/open-data ; statsbombpy.
- Penaltı yerleşimi/oyun teorisi: Palacios-Huerta (2003), "Professionals Play Minimax".
