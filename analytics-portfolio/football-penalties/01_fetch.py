# -*- coding: utf-8 -*-
"""
01_fetch.py — gather PENALTY kicks from several StatsBomb open tournaments.
Where do players put penalties, and how does placement affect conversion? We scan recent big
tournaments (WC 2018/2022, EURO 2020/2024, Copa America 2024), keeping every penalty shot with
its end location in the goal (y = side, z = height), body part, and outcome.
"""
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from statsbombpy import sb

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
TOURNAMENTS = [(43, 106, "WC2022"), (43, 3, "WC2018"), (55, 282, "EURO2024"),
               (55, 43, "EURO2020"), (223, 282, "Copa2024")]

rows = []
for comp, season, tag in TOURNAMENTS:
    try:
        matches = sb.matches(competition_id=comp, season_id=season)
    except Exception as e:
        print(f"  {tag}: matches failed {type(e).__name__}"); continue
    npen = 0
    for _, mr in matches.iterrows():
        mid = int(mr["match_id"])
        try:
            ev = sb.events(match_id=mid)
        except Exception:
            continue
        sh = ev[(ev["type"] == "Shot") & (ev.get("shot_type") == "Penalty")]
        for _, r in sh.iterrows():
            end = r.get("shot_end_location")
            y = z = None
            if isinstance(end, (list, tuple)):
                if len(end) >= 3:
                    y, z = float(end[1]), float(end[2])
                elif len(end) == 2:
                    y = float(end[1])
            out = r.get("shot_outcome")
            rows.append({"tournament": tag, "match_id": mid, "period": int(r["period"]),
                         "shootout": int(r["period"] == 5), "player": r.get("player"),
                         "team": r.get("team"), "body_part": r.get("shot_body_part"),
                         "end_y": y, "end_z": z, "outcome": out, "goal": int(out == "Goal")})
            npen += 1
    print(f"  {tag}: {len(matches)} matches, {npen} penalties")

df = pd.DataFrame(rows)
out = os.path.join(DATA, "penalties.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} penalties -> {out}")
print(f"  with placement (y,z): {int(df['end_z'].notna().sum())} | goals {int(df['goal'].sum())} "
      f"({df['goal'].mean()*100:.0f}%) | shootout {int(df['shootout'].sum())}")
