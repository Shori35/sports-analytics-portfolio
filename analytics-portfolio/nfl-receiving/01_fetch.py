# -*- coding: utf-8 -*-
"""
01_fetch.py — NFL 2025 receiver targets (for a WR value analysis).
Who creates through the air (deep, high aDOT) vs after the catch (YAC), and who is efficient
(EPA/target) vs merely high-volume (target share)? Pull every targeted pass with its air yards,
YAC and EPA. nflverse play-by-play.
"""
import os, warnings
warnings.filterwarnings("ignore")
import nfl_data_py as nfl

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2025

df = nfl.import_pbp_data([SEASON], downcast=True, cache=False)
p = df[(df["season_type"] == "REG") & (df["pass_attempt"] == 1) &
       (df["receiver_player_id"].notna()) & (df["two_point_attempt"] == 0)].copy()
keep = ["week", "posteam", "receiver_player_id", "receiver_player_name", "air_yards",
        "yards_after_catch", "complete_pass", "receiving_yards", "yards_gained", "epa", "pass_attempt"]
p = p[[c for c in keep if c in p.columns]]
out = os.path.join(DATA, "targets_2025.csv")
p.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(p):,} targets -> {out}")
print("receivers:", p["receiver_player_id"].nunique(), "| completions:", int(p["complete_pass"].sum()))
