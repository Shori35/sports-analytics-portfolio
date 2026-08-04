# -*- coding: utf-8 -*-
"""
01_fetch.py — MLB 2024 league reference totals (to contrast NPB's small-ball style vs MLB).
NPB team data comes from the shared ../npb-team-efficiency/ fetch; here we grab MLB 2024 league
hitting totals (sacrifice bunts, steals, HR, K) from the MLB Stats API for the comparison.
"""
import os, requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2024
FIELDS = ["sacBunts", "stolenBases", "caughtStealing", "homeRuns", "strikeOuts",
          "baseOnBalls", "plateAppearances", "atBats", "hits", "runs", "gamesPlayed"]

r = requests.get("https://statsapi.mlb.com/api/v1/teams/stats",
                 params={"season": str(SEASON), "group": "hitting", "stats": "season", "sportId": "1"}, timeout=30)
tot = {k: 0 for k in FIELDS}
for s in r.json()["stats"][0]["splits"]:
    for k in FIELDS:
        tot[k] += int(s["stat"].get(k, 0) or 0)
tot["teams"] = 30
pd.DataFrame([tot]).to_csv(os.path.join(DATA, "mlb_2024_ref.csv"), index=False, encoding="utf-8")
print("MLB 2024 league totals:", {k: tot[k] for k in ["sacBunts", "stolenBases", "homeRuns", "strikeOuts", "gamesPlayed"]})
print("Saved mlb_2024_ref.csv")
