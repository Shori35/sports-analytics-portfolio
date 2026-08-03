# -*- coding: utf-8 -*-
"""
01_fetch.py — NBA 2025-26 clutch vs overall (reputation vs reality).
Clutch = last 5 minutes, score within 5. Pulls clutch and full-game Base totals
so we can compare who actually raises their game when it matters.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerclutch, leaguedashplayerstats

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = "2025-26"

print("Fetching clutch (last 5 min, ±5) totals ...")
clutch = leaguedashplayerclutch.LeagueDashPlayerClutch(
    season=SEASON, season_type_all_star="Regular Season",
    clutch_time="Last 5 Minutes", point_diff=5,
    measure_type_detailed_defense="Base", per_mode_detailed="Totals", timeout=90
).get_data_frames()[0]
time.sleep(1.2)

print("Fetching full-game Base totals ...")
overall = leaguedashplayerstats.LeagueDashPlayerStats(
    season=SEASON, season_type_all_star="Regular Season",
    measure_type_detailed_defense="Base", per_mode_detailed="Totals", timeout=90
).get_data_frames()[0]

cc = ["PLAYER_ID", "PLAYER_NAME", "TEAM_ABBREVIATION", "GP", "MIN", "PTS", "FGM", "FGA",
      "FG3M", "FG3A", "FTM", "FTA", "TOV", "PLUS_MINUS"]
clutch[cc].to_csv(os.path.join(DATA, "clutch_totals.csv"), index=False, encoding="utf-8")
oc = ["PLAYER_ID", "PLAYER_NAME", "TEAM_ABBREVIATION", "GP", "MIN", "PTS", "FGA", "FTA", "FG3A", "TOV"]
overall[oc].to_csv(os.path.join(DATA, "overall_totals.csv"), index=False, encoding="utf-8")
print(f"Saved clutch {len(clutch)} rows, overall {len(overall)} rows.")
