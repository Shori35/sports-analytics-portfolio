# -*- coding: utf-8 -*-
"""
01_fetch.py — every 2025 hitter's hits & at-bats (for empirical-Bayes true-talent estimation).
Small samples produce silly averages (1-for-1 = 1.000). We pull all hitters so we can shrink each
one's batting average toward the league distribution by an amount that depends on sample size.
Official MLB Stats API.
"""
import os, requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2025

r = requests.get("https://statsapi.mlb.com/api/v1/stats",
                 params={"stats": "season", "season": str(SEASON), "group": "hitting",
                         "gameType": "R", "sportId": "1", "limit": "2000", "playerPool": "All"}, timeout=40)
r.raise_for_status()
rows = []
for s in r.json()["stats"][0]["splits"]:
    stat = s["stat"]
    ab = int(stat.get("atBats", 0) or 0); h = int(stat.get("hits", 0) or 0)
    if ab >= 1:
        rows.append({"player": s["player"]["fullName"], "H": h, "AB": ab})
df = pd.DataFrame(rows)
out = os.path.join(DATA, "hitters_2025.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} hitters -> {out}")
print("AB>=300:", int((df['AB'] >= 300).sum()), "| AB 20-99:", int(((df['AB'] >= 20) & (df['AB'] < 100)).sum()))
