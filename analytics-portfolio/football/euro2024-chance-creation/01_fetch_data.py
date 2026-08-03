# -*- coding: utf-8 -*-
"""
01_fetch_data.py — Shared EURO 2024 event pull (StatsBomb) for TWO analyses:
  (A) chance creation / xA  -> data/player_xa.csv (per player: xA, key passes, assists)
  (B) passing network       -> ../euro2024-passing-network/data/spain_passes.csv (Spain's completed passes)

xA = sum of StatsBomb xG of the shots each player's KEY PASS created (shot_key_pass_id -> pass player).
Pulls events for all 51 matches once (StatsBomb open data, comp 55 / season 282).
"""
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from statsbombpy import sb

COMP, SEASON = 55, 282
NET_TEAM = "Spain"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); os.makedirs(DATA, exist_ok=True)
NET_DATA = os.path.abspath(os.path.join(HERE, "..", "euro2024-passing-network", "data"))
os.makedirs(NET_DATA, exist_ok=True)


def main():
    matches = sb.matches(competition_id=COMP, season_id=SEASON)
    print("matches:", len(matches))
    pass_owner = {}          # pass event id -> (player, team)
    shots = []               # (key_pass_id, xg)
    assist_rows = []         # per pass: player, team, shot_assist, goal_assist
    spain_passes = []        # completed passes by NET_TEAM

    for i, mid in enumerate(matches["match_id"], 1):
        try:
            ev = sb.events(match_id=int(mid))
        except Exception as e:
            print(f"  [WARN] {mid}: {e}"); continue
        ev = ev[ev["period"] <= 4]  # exclude shootouts
        P = ev[ev["type"] == "Pass"]
        for _, r in P.iterrows():
            pass_owner[r["id"]] = (r.get("player"), r.get("team"))
            assist_rows.append({"player": r.get("player"), "team": r.get("team"),
                                "shot_assist": bool(r.get("pass_shot_assist") is True),
                                "goal_assist": bool(r.get("pass_goal_assist") is True)})
            if r.get("team") == NET_TEAM and pd.isna(r.get("pass_outcome")) and pd.notna(r.get("pass_recipient")):
                loc = r.get("location") or [None, None]
                if isinstance(loc, (list, tuple)) and len(loc) >= 2:
                    spain_passes.append({"match_id": mid, "player": r.get("player"),
                                         "recipient": r.get("pass_recipient"),
                                         "x": loc[0], "y": loc[1]})
        S = ev[ev["type"] == "Shot"]
        for _, r in S.iterrows():
            shots.append((r.get("shot_key_pass_id"), r.get("shot_statsbomb_xg")))
        if i % 12 == 0:
            print(f"  ...{i}/{len(matches)}")

    # xA: credit each key pass's owner with the shot's xg
    xa = {}
    for kp, xg in shots:
        if kp in pass_owner and pd.notna(xg):
            pl, tm = pass_owner[kp]
            key = (pl, tm)
            xa[key] = xa.get(key, 0.0) + float(xg)
    ar = pd.DataFrame(assist_rows)
    agg = ar.groupby(["player", "team"]).agg(key_passes=("shot_assist", "sum"),
                                             assists=("goal_assist", "sum")).reset_index()
    agg["xA"] = agg.apply(lambda r: round(xa.get((r["player"], r["team"]), 0.0), 3), axis=1)
    agg = agg.sort_values("xA", ascending=False)
    agg.to_csv(os.path.join(DATA, "player_xa.csv"), index=False, encoding="utf-8-sig")
    print("player_xa:", agg.shape, "-> data/player_xa.csv")

    sp = pd.DataFrame(spain_passes)
    sp.to_csv(os.path.join(NET_DATA, "spain_passes.csv"), index=False, encoding="utf-8-sig")
    print("spain_passes:", sp.shape, "->", os.path.relpath(NET_DATA, HERE))
    print("Done.")


if __name__ == "__main__":
    main()
