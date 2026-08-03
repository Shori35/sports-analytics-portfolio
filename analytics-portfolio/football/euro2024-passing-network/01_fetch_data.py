# -*- coding: utf-8 -*-
"""
01_fetch_data.py — Spain's completed passes at EURO 2024 (StatsBomb), direction-normalized
so Spain always attacks left->right (needed for a coherent passing network, since teams
switch ends at half-time). Saves data/spain_passes.csv (player, recipient, x, y, period).
"""
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from statsbombpy import sb

COMP, SEASON, TEAM = 55, 282, "Spain"
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data"); os.makedirs(DATA, exist_ok=True)


def main():
    m = sb.matches(competition_id=COMP, season_id=SEASON)
    mine = m[(m["home_team"] == TEAM) | (m["away_team"] == TEAM)]
    print(f"{TEAM} matches: {len(mine)}")
    rows = []
    for mid in mine["match_id"]:
        ev = sb.events(match_id=int(mid))
        P = ev[(ev["type"] == "Pass") & (ev["team"] == TEAM)].copy()
        P = P[P["pass_outcome"].isna() & P["pass_recipient"].notna()]  # completed
        # StatsBomb open data is already normalized: each team attacks left->right in BOTH
        # halves (GK stays at low x), so use raw locations directly (no period flip).
        for _, r in P.iterrows():
            loc = r.get("location") or [None, None]
            if not (isinstance(loc, (list, tuple)) and len(loc) >= 2):
                continue
            rows.append({"match_id": mid, "period": r.get("period"), "player": r["player"],
                         "recipient": r["pass_recipient"], "x": loc[0], "y": loc[1]})
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(DATA, "spain_passes.csv"), index=False, encoding="utf-8-sig")
    print("spain_passes (normalized):", out.shape)


if __name__ == "__main__":
    main()
