# -*- coding: utf-8 -*-
"""
01_fetch.py — NFL 2025 QB efficiency (EPA/dropback + CPOE).
Pulls nflverse play-by-play (nfl_data_py), filters to regular-season QB dropbacks,
and caches a compact per-play table to data/nfl_2025_dropbacks.csv.
"""
import os, warnings
warnings.filterwarnings("ignore")
import nfl_data_py as nfl

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2025

print(f"Downloading nflverse play-by-play {SEASON} ...")
df = nfl.import_pbp_data([SEASON], downcast=True, cache=False)
print(f"  {len(df):,} plays, {df.shape[1]} columns")

# Regular-season QB dropbacks with a valid passer and EPA
d = df[(df["season_type"] == "REG") & (df["qb_dropback"] == 1) &
       (df["passer_player_id"].notna()) & (df["epa"].notna()) &
       (df["qb_kneel"] == 0) & (df["qb_spike"] == 0) & (df["two_point_attempt"] == 0)].copy()

keep = ["week", "posteam", "defteam", "passer_player_id", "passer_player_name",
        "epa", "cpoe", "air_yards", "sack", "qb_scramble", "pass_touchdown",
        "interception", "complete_pass", "pass_attempt", "down"]
d = d[[c for c in keep if c in d.columns]]
d["success"] = (d["epa"] > 0).astype(int)

out = os.path.join(DATA, "nfl_2025_dropbacks.csv")
d.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(d):,} dropbacks -> {out}")
print("QBs (any):", d["passer_player_id"].nunique(),
      "| passing attempts:", int(d["pass_attempt"].sum()),
      "| sacks:", int(d["sack"].sum()), "| scrambles:", int(d["qb_scramble"].sum()))
