# -*- coding: utf-8 -*-
"""
01_fetch.py — 2025 MLB playoff field & seeding (for a Monte Carlo of the postseason).
Division winners (rank 1) seed 1-3 by record; the three wild cards seed 4-6. Elo strength comes
from the game log built in ../mlb-elo/. Official MLB Stats API.
"""
import os, requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2025
LEAGUES = {103: "AL", 104: "NL"}

rows = []
for lid, lg in LEAGUES.items():
    r = requests.get("https://statsapi.mlb.com/api/v1/standings",
                     params={"leagueId": lid, "season": str(SEASON), "standingsTypes": "regularSeason"}, timeout=30).json()
    div_winners, wilds = [], []
    for rec in r["records"]:
        for t in rec["teamRecords"]:
            item = {"team": t["team"]["name"], "wins": t["wins"], "losses": t["losses"], "league": lg}
            if str(t.get("divisionRank")) == "1":
                div_winners.append(item)
            wc = str(t.get("wildCardRank", "-"))
            if wc in ("1", "2", "3"):
                wilds.append(item)
    div_winners = sorted(div_winners, key=lambda x: -x["wins"])
    wilds = sorted(wilds, key=lambda x: -x["wins"])
    for i, t in enumerate(div_winners[:3], start=1):
        t["seed"] = i; rows.append(t)
    for i, t in enumerate(wilds[:3], start=4):
        t["seed"] = i; rows.append(t)

df = pd.DataFrame(rows).sort_values(["league", "seed"])
out = os.path.join(DATA, "playoff_teams.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} playoff teams -> {out}")
print(df.to_string(index=False))
