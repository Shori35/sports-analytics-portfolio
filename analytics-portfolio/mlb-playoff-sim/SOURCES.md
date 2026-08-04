# Veri Kaynakları ve Referanslar — 2025 MLB Playoff Monte Carlo

## Birincil Veri Kaynağı
- **MLB Stats API** (resmi): `standings?leagueId=103/104&season=2025` → divisionRank / wildCardRank
  ile 12 playoff takımı ve seed'leri (`data/playoff_teams.csv`).
- **Elo:** `../mlb-elo/data/games_2025.csv` (2,434 maç) → sezon-sonu Elo yeniden hesaplanır
  (K=4, HFA=24, MOV=ln(fark+1)) — mlb-elo modülüyle aynı formül.

## Yöntem: Monte Carlo
- **Maç kazanma olasılığı:** `1/(1+10^(-((Elo_ev+HFA)−Elo_dep)/400))`, HFA=24.
- **Seri formatları:** Wild Card Bo3 (üst seed tüm maçlarda ev), DS Bo5 (2-2-1), LCS/WS Bo7 (2-3-2).
  Üst seed ev avantajı ilgili maçlarda uygulanır.
- **Bracket:** 1-2 seed bye (DS'ten girer). WC: 3v6, 4v5. DS: 1 vs (4/5), 2 vs (3/6). LCS Bo7 →
  lig şampiyonu. WS Bo7 (ev avantajı daha çok galibiyet, eşitlikte Elo).
- **20,000 simülasyon** → her takımın DS/LCS/WS ulaşma + şampiyonluk frekansı.

## Önemli Sınırlar
- Maç modeli **yalnız Elo**: başlangıç atıcısı, bullpen dinlenmesi, sakatlık, spesifik eşleşme
  avantajı yok. Elo basit sezon-içi versiyon (1500 başlangıç).
- Ev sahipliği seed kurallarıyla yaklaşıklandı (gerçek tie-break detayları basit).
- Çıktı **playoff öncesi olasılık dağılımıdır** — gerçek sonucun tahmini değil.

## Referanslar
- Monte Carlo yöntemi; FiveThirtyEight/Baseball Prospectus playoff odds benzeri yaklaşım.
- MLB Stats API: https://statsapi.mlb.com/
