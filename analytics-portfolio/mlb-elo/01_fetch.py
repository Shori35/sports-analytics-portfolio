# -*- coding: utf-8 -*-
"""
01_fetch.py — every 2025 MLB regular-season game result (for an Elo rating system).
Elo needs games in chronological order with the two teams and the score. We pull the full
season schedule from the official MLB Stats API (free, no auth).
"""
import os, requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2025

r = requests.get("https://statsapi.mlb.com/api/v1/schedule",
                 params={"sportId": "1", "startDate": f"{SEASON}-03-15", "endDate": f"{SEASON}-10-05",
                         "gameType": "R"}, timeout=60)
r.raise_for_status()
rows = []
for day in r.json().get("dates", []):
    for g in day.get("games", []):
        if g.get("status", {}).get("abstractGameState") != "Final":
            continue
        h, a = g["teams"]["home"], g["teams"]["away"]
        if "score" not in h or "score" not in a:
            continue
        rows.append({"date": g["gameDate"][:10], "game_pk": g["gamePk"],
                     "home": h["team"]["name"], "away": a["team"]["name"],
                     "home_score": h["score"], "away_score": a["score"]})
df = pd.DataFrame(rows).sort_values(["date", "game_pk"]).reset_index(drop=True)
out = os.path.join(DATA, "games_2025.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} games -> {out}")
print("teams:", df["home"].nunique(), "| date range", df["date"].min(), "->", df["date"].max())
