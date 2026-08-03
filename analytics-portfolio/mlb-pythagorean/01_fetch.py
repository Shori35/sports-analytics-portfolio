# -*- coding: utf-8 -*-
"""
01_fetch.py — team wins & runs for Pythagorean expectation (MLB 2025).
Pythagorean win% (Bill James) predicts a team's record from runs scored/allowed; the gap to the
actual record is "luck". Uses the official MLB Stats API (free, no auth) since Baseball-Reference
and FanGraphs team scrapers are currently blocked.
"""
import os, requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2025

r = requests.get("https://statsapi.mlb.com/api/v1/standings",
                 params={"leagueId": "103,104", "season": str(SEASON), "standingsTypes": "regularSeason"},
                 timeout=30)
r.raise_for_status()
rows = []
for div in r.json()["records"]:
    for t in div["teamRecords"]:
        rows.append({"team": t["team"]["name"], "W": t["wins"], "L": t["losses"],
                     "RS": t["runsScored"], "RA": t["runsAllowed"]})
df = pd.DataFrame(rows)
out = os.path.join(DATA, "teams_2025.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} teams -> {out}")
print(df.sort_values("W", ascending=False).head(5).to_string(index=False))
