# -*- coding: utf-8 -*-
"""
01_fetch.py — per-100 + advanced player profiles for a similarity engine (NBA 2024-25).
"Find players like X": we build a style fingerprint for each rotation player from per-100
production and advanced rates, then (in 02) use nearest-neighbours + PCA to surface comps.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerstats

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = "2024-25"


def pull(measure, per):
    return leaguedashplayerstats.LeagueDashPlayerStats(
        season=SEASON, season_type_all_star="Regular Season",
        measure_type_detailed_defense=measure, per_mode_detailed=per, timeout=90).get_data_frames()[0]


print("Fetching per-100 base ...")
base = pull("Base", "Per100Possessions"); time.sleep(1.0)
print("Fetching advanced ...")
adv = pull("Advanced", "PerGame")

b = base[["PLAYER_ID", "PLAYER_NAME", "TEAM_ABBREVIATION", "GP", "MIN", "PTS", "REB", "AST",
          "STL", "BLK", "TOV", "FG3A", "FTA", "OREB", "DREB", "FGA"]]
a = adv[["PLAYER_ID", "TS_PCT", "USG_PCT", "AST_PCT", "OREB_PCT", "DREB_PCT", "PACE"]]
m = b.merge(a, on="PLAYER_ID", how="left")
out = os.path.join(DATA, "player_profiles.csv")
m.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(m)} players -> {out}")
print("MIN>=20 & GP>=40 rotation:", int(((m['MIN'] >= 20) & (m['GP'] >= 40)).sum()))
