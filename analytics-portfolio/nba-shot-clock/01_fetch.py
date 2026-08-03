# -*- coding: utf-8 -*-
"""
01_fetch.py — NBA shot-clock usage (2024-25), teams + players.
How early or late in the 24-second clock do teams and stars shoot? We pull field-goal attempts
split by shot-clock range for every team and player, which lets us build a single "shot-clock
index" (avg seconds left when shooting) and see who plays fast vs who holds the ball.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguedashteamptshot, leaguedashplayerptshot

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = "2024-25"
RANGES = ["24-22", "22-18 Very Early", "18-15 Early", "15-7 Average", "7-4 Late", "4-0 Very Late"]


def pull(endpoint, rng, cols):
    df = endpoint(season=SEASON, season_type_all_star="Regular Season",
                  shot_clock_range_nullable=rng, timeout=60).get_data_frames()[0]
    df = df[cols].copy(); df["clock_range"] = rng
    return df


tframes, pframes = [], []
for rng in RANGES:
    tframes.append(pull(leaguedashteamptshot.LeagueDashTeamPtShot, rng,
                        ["TEAM_ID", "TEAM_NAME", "FGM", "FGA", "FG_PCT", "FG3M", "FG3A"]))
    time.sleep(0.6)
    pframes.append(pull(leaguedashplayerptshot.LeagueDashPlayerPtShot, rng,
                        ["PLAYER_ID", "PLAYER_NAME", "PLAYER_LAST_TEAM_ABBREVIATION", "GP", "FGM", "FGA", "FG_PCT", "EFG_PCT"]))
    time.sleep(0.6)
    print(f"  {rng}: teams+players pulled")

pd.concat(tframes, ignore_index=True).to_csv(os.path.join(DATA, "team_shotclock.csv"), index=False, encoding="utf-8")
pd.concat(pframes, ignore_index=True).to_csv(os.path.join(DATA, "player_shotclock.csv"), index=False, encoding="utf-8")
print(f"Saved team ({len(tframes)*30} rows) & player shot-clock splits -> {DATA}")
