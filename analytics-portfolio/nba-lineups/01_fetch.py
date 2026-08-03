# -*- coding: utf-8 -*-
"""
01_fetch.py — NBA 5-man lineups (2024-25), advanced ratings.
Which five-man units actually outscore opponents, and do coaches give the good ones minutes?
Pulls every lineup's minutes and offensive/defensive/net rating.
"""
import os, warnings
warnings.filterwarnings("ignore")
from nba_api.stats.endpoints import leaguedashlineups

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = "2024-25"

print("Fetching 5-man lineups (Advanced) ...")
df = leaguedashlineups.LeagueDashLineups(
    season=SEASON, season_type_all_star="Regular Season", group_quantity=5,
    measure_type_detailed_defense="Advanced", per_mode_detailed="Totals", timeout=120).get_data_frames()[0]
keep = ["GROUP_ID", "GROUP_NAME", "TEAM_ABBREVIATION", "GP", "MIN",
        "OFF_RATING", "DEF_RATING", "NET_RATING", "PACE", "TS_PCT"]
df = df[[c for c in keep if c in df.columns]]
out = os.path.join(DATA, "lineups.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df):,} lineups -> {out}")
print("MIN>=100 lineups:", int((df['MIN'] >= 100).sum()))
