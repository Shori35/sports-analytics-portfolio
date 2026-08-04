# -*- coding: utf-8 -*-
"""
01_fetch.py — Champions League finals events (for a ball-in-play / game-continuity analysis).
StatsBomb open data holds the CL finals across many seasons. We keep, per event, the match clock,
period, possession and play_pattern (which reveals restarts after a dead ball: throw-in, corner,
goal kick, free kick, kick off) so we can estimate effective playing time and stoppage structure.
"""
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from statsbombpy import sb

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
COMP = 16
SEASONS = [4, 1, 2, 27, 26, 25, 24, 23, 22, 21, 41, 39, 37, 44, 76]   # 1999/2000 .. 2018/19

ev_rows, matches = [], []
for sid in SEASONS:
    try:
        m = sb.matches(competition_id=COMP, season_id=sid)
    except Exception:
        continue
    for _, mr in m.iterrows():
        mid = int(mr["match_id"])
        try:
            ev = sb.events(match_id=mid)
        except Exception:
            continue
        need = ["minute", "second", "period", "possession", "play_pattern", "type"]
        e = ev[[c for c in need if c in ev.columns]].copy()
        e["match_id"] = mid
        ev_rows.append(e)
        matches.append({"match_id": mid, "season": mr["season"],
                        "home": mr["home_team"], "away": mr["away_team"],
                        "year": int(str(mr["season"]).split("/")[-1])})
        print(f"  {mr['season']}: {mr['home_team']} vs {mr['away_team']} ({len(e)} events)")

pd.concat(ev_rows, ignore_index=True).to_csv(os.path.join(DATA, "cl_events.csv"), index=False, encoding="utf-8")
pd.DataFrame(matches).to_csv(os.path.join(DATA, "cl_finals.csv"), index=False, encoding="utf-8")
print(f"Saved {len(matches)} finals.")
