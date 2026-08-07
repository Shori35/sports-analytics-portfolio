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


TEAM_KEYS = ["stolenBases", "caughtStealing", "runs", "atBats", "hits", "strikeOuts",
             "plateAppearances", "gamesPlayed", "homeRuns"]


def league_hitting(season):
    """Return (league totals dict, per-team rows list). Per-team rows enable a before/after
    significance test with 30 observations per season (not just 1 league aggregate)."""
    r = requests.get("https://statsapi.mlb.com/api/v1/teams/stats",
                     params={"season": str(season), "group": "hitting", "stats": "season", "sportId": "1"}, timeout=30)
    tot = {k: 0 for k in TEAM_KEYS + ["baseOnBalls", "hitByPitch", "sacFlies"]}
    teamrows = []
    for s in r.json()["stats"][0]["splits"]:
        for k in tot:
            tot[k] += int(s["stat"].get(k, 0) or 0)
        tr = {"season": season, "team": s.get("team", {}).get("name", "?")}
        for k in TEAM_KEYS:
            tr[k] = int(s["stat"].get(k, 0) or 0)
        teamrows.append(tr)
    tot["season"] = season
    return tot, teamrows


def sample_game_times(season, n=80):
    """Return (list of per-game minutes, ...) — game-level so we can test the time change properly."""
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
    return mins


rows = []; team_rows = []; time_rows = []
for yr in SEASONS:
    h, teams = league_hitting(yr)
    mins = sample_game_times(yr)
    h["game_time_min"] = round(sum(mins) / len(mins), 1) if mins else None
    h["n_time_sample"] = len(mins)
    rows.append(h); team_rows.extend(teams)
    time_rows.extend({"season": yr, "game_time_min": m} for m in mins)
    print(f"  {yr}: SB={h['stolenBases']} R={h['runs']} teams={len(teams)} "
          f"gameTime~{h['game_time_min']}min (n={len(mins)})")

pd.DataFrame(rows).to_csv(os.path.join(DATA, "league_by_season.csv"), index=False, encoding="utf-8")
pd.DataFrame(team_rows).to_csv(os.path.join(DATA, "team_by_season.csv"), index=False, encoding="utf-8")
pd.DataFrame(time_rows).to_csv(os.path.join(DATA, "game_times.csv"), index=False, encoding="utf-8")
print(f"Saved league_by_season ({len(rows)}), team_by_season ({len(team_rows)}), game_times ({len(time_rows)}).")
