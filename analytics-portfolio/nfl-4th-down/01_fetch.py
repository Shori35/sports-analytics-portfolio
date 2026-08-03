# -*- coding: utf-8 -*-
"""
01_fetch.py — 4th-down decisions from nflverse play-by-play (2022-2025).
Should teams "go for it"? We pull every 4th-down play with its expected-points (EP/EPA) and
win-probability (WP/WPA) context so we can compare go / punt / field-goal outcomes and rank
each team's aggressiveness. Multi-season for stable conversion & EPA rates.
"""
import os, warnings
warnings.filterwarnings("ignore")
import nfl_data_py as nfl

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASONS = [2022, 2023, 2024, 2025]

print(f"Downloading nflverse pbp {SEASONS} ...")
df = nfl.import_pbp_data(SEASONS, downcast=True, cache=False)
f = df[(df["down"] == 4) & (df["season_type"] == "REG")].copy()

keep = ["season", "week", "posteam", "defteam", "down", "ydstogo", "yardline_100", "qtr",
        "score_differential", "play_type", "fourth_down_converted", "fourth_down_failed",
        "field_goal_result", "ep", "epa", "wp", "wpa"]
f = f[[c for c in keep if c in f.columns]]
out = os.path.join(DATA, "fourth_downs.csv")
f.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(f):,} 4th-down plays ({SEASONS[0]}-{SEASONS[-1]}) -> {out}")
print("play_type:", f["play_type"].value_counts().to_dict())
