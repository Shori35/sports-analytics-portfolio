# -*- coding: utf-8 -*-
"""
01_fetch.py — league data to measure the 2023 pitch-clock rule change (MLB 2021-2025).
The pitch clock (+ bigger bases, pickoff limits) arrived in 2023. We pull league hitting totals
(steals, offense, strikeouts) per season and sample game times, to compare BEFORE (2021-22) vs
AFTER (2023-25). Official MLB Stats API (free, no auth).
"""
import os, random, requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASONS = [2021, 2022, 2023, 2024, 2025]
random.seed(42)


def league_hitting(season):
    r = requests.get("https://statsapi.mlb.com/api/v1/teams/stats",
                     params={"season": str(season), "group": "hitting", "stats": "season", "sportId": "1"}, timeout=30)
    tot = {k: 0 for k in ["stolenBases", "caughtStealing", "runs", "atBats", "hits", "baseOnBalls",
                          "hitByPitch", "sacFlies", "strikeOuts", "plateAppearances", "gamesPlayed", "homeRuns"]}
    for s in r.json()["stats"][0]["splits"]:
        for k in tot:
            tot[k] += int(s["stat"].get(k, 0) or 0)
    tot["season"] = season
    return tot


def sample_game_times(season, n=55):
    sc = requests.get("https://statsapi.mlb.com/api/v1/schedule",
                      params={"sportId": "1", "gameType": "R", "startDate": f"{season}-04-15",
                              "endDate": f"{season}-09-15"}, timeout=45).json()
    pks = [g["gamePk"] for d in sc.get("dates", []) for g in d.get("games", [])
           if g.get("status", {}).get("abstractGameState") == "Final"]
    random.shuffle(pks); mins = []
    for pk in pks[:n]:
        try:
            bs = requests.get(f"https://statsapi.mlb.com/api/v1/game/{pk}/boxscore", timeout=30).json()
            t = next((i["value"] for i in bs.get("info", []) if i.get("label") == "T"), None)
            if t:
                hm = t.strip().rstrip(".").split(":")
                if len(hm) == 2 and hm[0].isdigit():
                    mins.append(int(hm[0]) * 60 + int(hm[1][:2]))
        except Exception:
            continue
    return sum(mins) / len(mins) if mins else None, len(mins)


rows = []
for yr in SEASONS:
    h = league_hitting(yr)
    gt, ngt = sample_game_times(yr)
    h["game_time_min"] = round(gt, 1) if gt else None; h["n_time_sample"] = ngt
    rows.append(h)
    print(f"  {yr}: SB={h['stolenBases']} CS={h['caughtStealing']} R={h['runs']} "
          f"gameTime~{h['game_time_min']}min (n={ngt})")

df = pd.DataFrame(rows)
out = os.path.join(DATA, "league_by_season.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} seasons -> {out}")
