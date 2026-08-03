# -*- coding: utf-8 -*-
"""
01_fetch.py — shot-by-shot data for the "hot hand" test (NBA 2024-25).
Pull the highest-volume shooters and every one of their field-goal attempts in chronological
order (GAME_EVENT_ID), so we can ask: does making a shot raise the chance of making the next?
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerstats, shotchartdetail

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = "2024-25"
N_PLAYERS = 25

print("Fetching FGA leaders ...")
lg = leaguedashplayerstats.LeagueDashPlayerStats(
    season=SEASON, season_type_all_star="Regular Season",
    measure_type_detailed_defense="Base", per_mode_detailed="Totals", timeout=90).get_data_frames()[0]
top = lg.sort_values("FGA", ascending=False).head(N_PLAYERS)[["PLAYER_ID", "PLAYER_NAME", "FGA"]]
time.sleep(1.0)

frames = []
for _, r in top.iterrows():
    pid = int(r["PLAYER_ID"])
    for attempt in range(3):
        try:
            s = shotchartdetail.ShotChartDetail(
                team_id=0, player_id=pid, season_nullable=SEASON,
                season_type_all_star="Regular Season", context_measure_simple="FGA", timeout=60
            ).get_data_frames()[0]
            s = s[["PLAYER_ID", "PLAYER_NAME", "GAME_ID", "GAME_EVENT_ID", "PERIOD", "SHOT_MADE_FLAG"]]
            frames.append(s)
            print(f"  {r['PLAYER_NAME']:24s} {len(s)} shots")
            break
        except Exception as e:
            print(f"  {r['PLAYER_NAME']} attempt {attempt+1}: {type(e).__name__}"); time.sleep(3)
    time.sleep(0.6)

alls = pd.concat(frames, ignore_index=True)
out = os.path.join(DATA, "shots.csv")
alls.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(alls):,} shots from {alls['PLAYER_ID'].nunique()} players -> {out}")
