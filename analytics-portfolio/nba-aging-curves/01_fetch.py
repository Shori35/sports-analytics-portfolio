# -*- coding: utf-8 -*-
"""
01_fetch.py — Multi-season player totals for NBA aging curves (delta method).
Pulls Base totals + AGE for a span of seasons so we can measure, player-by-player,
how production changes from one age to the next.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerstats

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

# 12 seasons: 2013-14 .. 2024-25 (use completed seasons for stable aging deltas)
start = 2013
SEASONS = [f"{y}-{str(y+1)[2:]}" for y in range(start, 2025)]
cols = ["PLAYER_ID", "PLAYER_NAME", "AGE", "GP", "MIN", "PTS", "REB", "AST",
        "FGA", "FTA", "FG3M", "TOV", "STL", "BLK"]

frames = []
for s in SEASONS:
    for attempt in range(3):
        try:
            d = leaguedashplayerstats.LeagueDashPlayerStats(
                season=s, season_type_all_star="Regular Season",
                measure_type_detailed_defense="Base", per_mode_detailed="Totals", timeout=90
            ).get_data_frames()[0]
            d = d[cols].copy(); d["SEASON"] = s
            frames.append(d)
            print(f"  {s}: {len(d)} players")
            break
        except Exception as e:
            print(f"  {s} attempt {attempt+1} failed: {type(e).__name__}; retrying")
            time.sleep(3)
    time.sleep(0.8)

allp = pd.concat(frames, ignore_index=True)
out = os.path.join(DATA, "player_seasons.csv")
allp.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(allp)} player-seasons across {len(SEASONS)} seasons -> {out}")
