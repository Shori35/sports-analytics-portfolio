# -*- coding: utf-8 -*-
"""
01_fetch.py — NBA 2024-25 hustle stats (the "intangibles" box score).
Deflections, contested shots, charges, screen assists, loose balls and box-outs — effort plays
that rarely show in the traditional box score. Pull them to build a hustle index and see who
does the dirty work. stats.nba.com tracking.
"""
import os, warnings
warnings.filterwarnings("ignore")
from nba_api.stats.endpoints import leaguehustlestatsplayer

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = "2024-25"

h = leaguehustlestatsplayer.LeagueHustleStatsPlayer(
    season=SEASON, season_type_all_star="Regular Season", per_mode_time="PerGame", timeout=90).get_data_frames()[0]
out = os.path.join(DATA, "hustle_2024_25.csv")
h.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(h)} players -> {out}")
print("G>=40 & MIN>=15:", int(((h['G'] >= 40) & (h['MIN'] >= 15)).sum()))
