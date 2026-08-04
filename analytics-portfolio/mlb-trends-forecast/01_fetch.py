# -*- coding: utf-8 -*-
"""
01_fetch.py — league hitting totals per season (2000-2025) for time-series forecasting.
We track the "three true outcomes" era: strikeout, walk and home-run rates per plate appearance,
plus batting average, to model and forecast where the game is heading. Official MLB Stats API.
"""
import os, time, requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASONS = list(range(2000, 2026))
FIELDS = ["strikeOuts", "baseOnBalls", "homeRuns", "atBats", "hits", "plateAppearances", "gamesPlayed"]

rows = []
for yr in SEASONS:
    try:
        r = requests.get("https://statsapi.mlb.com/api/v1/teams/stats",
                         params={"season": str(yr), "group": "hitting", "stats": "season", "sportId": "1"}, timeout=30)
        splits = r.json()["stats"][0]["splits"]
    except Exception as e:
        print(f"  {yr} failed: {type(e).__name__}"); continue
    tot = {k: 0 for k in FIELDS}
    for s in splits:
        for k in FIELDS:
            tot[k] += int(s["stat"].get(k, 0) or 0)
    tot["season"] = yr
    rows.append(tot)
    print(f"  {yr}: PA={tot['plateAppearances']} SO={tot['strikeOuts']} HR={tot['homeRuns']}")
    time.sleep(0.3)

df = pd.DataFrame(rows)
out = os.path.join(DATA, "league_trends.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} seasons -> {out}")
