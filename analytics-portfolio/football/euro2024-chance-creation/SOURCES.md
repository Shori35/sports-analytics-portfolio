# Kaynaklar — EURO 2024 Chance Creation (xA)

## Veri Kaynağı
- **StatsBomb Open Data** — UEFA Euro 2024 (comp 55 / season 282), event düzeyi, `statsbombpy`.
  `01_fetch_data.py` 51 maçın event'lerini bir kez çeker.

## Metrik
- **xA (期待アシスト):** her şutun `shot_key_pass_id`'si → o pası atan oyuncu; şutun
  `shot_statsbomb_xg`'si o oyuncuya yazılır; oyuncu bazında toplam = xA.
- **Kilit pas (key pass):** `pass_shot_assist` True. **Asist:** `pass_goal_assist` True.
- PK serisi (period 5) hariç.

## Ana Sayılar
En yüksek xA: Lamine Yamal 2.15, Gakpo 1.76, Conceição 1.37, Ronaldo 1.29, Dani Olmo 1.24.
Kilit pas: Eriksen 17, Kroos 15, Lamine Yamal 14.

## Üretilen Dosyalar
`data/player_xa.csv`, `results_xa.json`; `fig/fig1-3_*.png`;
`report/euro2024_chance_creation_report.pdf`. (Ayrıca `../euro2024-passing-network/data/spain_passes.csv` üretir.)

## Sınırlamalar
xA pas→şut zincirine dayalı (ilk-asist/build-up dahil değil); süre düzeltmesi yok; tek turnuva.

> Erişim 2026-08. Atıf: **StatsBomb Open Data**.
