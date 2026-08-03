# -*- coding: utf-8 -*-
"""
01_fetch.py — Shared StatsBomb EURO 2024 events pull for TWO analyses:
  (a) Expected Threat (xT): successful passes + carries with start/end zones  -> data/moves.parquet
  (b) Goalkeeper shot-stopping: every shot with the DEFENDING keeper + xG + outcome
      -> ../euro2024-goalkeeper/data/keeper_shots.csv
Fetching full events for all 51 matches once and serving both avoids a double pull.
StatsBomb open data is direction-normalized (each team attacks toward x=120).
"""
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from statsbombpy import sb

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
GK_DATA = os.path.abspath(os.path.join(HERE, "..", "euro2024-goalkeeper", "data"))
os.makedirs(GK_DATA, exist_ok=True)
COMP, SEASON = 55, 282
ON_TARGET = {"Goal", "Saved", "Saved to Post"}

matches = sb.matches(competition_id=COMP, season_id=SEASON)
print(f"EURO 2024: {len(matches)} matches")

move_rows, shot_rows, loss_rows = [], [], []
for i, mrow in matches.iterrows():
    mid = int(mrow["match_id"])
    home, away = mrow["home_team"], mrow["away_team"]
    try:
        ev = sb.events(match_id=mid)
    except Exception as e:
        print(f"  match {mid} failed: {type(e).__name__}"); continue

    # keeper per team = player with most Goalkeeper-position events
    gk = ev[ev["position"] == "Goalkeeper"]
    kmap = {}
    for tm, g in gk.groupby("team"):
        if len(g):
            kmap[tm] = g["player"].value_counts().index[0]

    # (a) moves: successful passes + carries
    p = ev[(ev["type"] == "Pass") & (ev["pass_outcome"].isna()) &
           (ev["location"].notna()) & (ev["pass_end_location"].notna())]
    for _, r in p.iterrows():
        x0, y0 = r["location"]; x1, y1 = r["pass_end_location"]
        move_rows.append((mid, r["team"], r["player"], "pass", x0, y0, x1, y1))
    c = ev[(ev["type"] == "Carry") & (ev["location"].notna()) & (ev["carry_end_location"].notna())]
    for _, r in c.iterrows():
        x0, y0 = r["location"]; x1, y1 = r["carry_end_location"]
        move_rows.append((mid, r["team"], r["player"], "carry", x0, y0, x1, y1))

    # possession-ending events (turnovers) -> the "possession lost" term of the xT model
    badpass = ev[(ev["type"] == "Pass") & (ev["pass_outcome"].notna()) &
                 (ev["pass_outcome"] != "Injury Clearance") & (ev["location"].notna())]
    for _, r in badpass.iterrows():
        loss_rows.append((mid, r["location"][0], r["location"][1]))
    misc = ev[(ev["type"].isin(["Miscontrol", "Dispossessed"])) & (ev["location"].notna())]
    for _, r in misc.iterrows():
        loss_rows.append((mid, r["location"][0], r["location"][1]))
    if "dribble_outcome" in ev.columns:
        faildrb = ev[(ev["type"] == "Dribble") & (ev["dribble_outcome"] == "Incomplete") & (ev["location"].notna())]
        for _, r in faildrb.iterrows():
            loss_rows.append((mid, r["location"][0], r["location"][1]))

    # shots for both xT (shot prob/value) and keeper analysis
    sh = ev[(ev["type"] == "Shot") & (ev["location"].notna())]
    for _, r in sh.iterrows():
        x0, y0 = r["location"]
        atk = r["team"]; dfd = away if atk == home else home
        out = r["shot_outcome"]
        shot_rows.append({
            "match_id": mid, "period": int(r["period"]), "shot_type": r.get("shot_type"),
            "attack_team": atk, "defend_team": dfd,
            "keeper": kmap.get(dfd), "shooter": r["player"],
            "x": x0, "y": y0, "xg": float(r["shot_statsbomb_xg"]) if pd.notna(r["shot_statsbomb_xg"]) else 0.0,
            "outcome": out, "on_target": out in ON_TARGET, "goal": out == "Goal"})
    if (i + 1) % 12 == 0:
        print(f"  {i+1}/{len(matches)} matches processed")

moves = pd.DataFrame(move_rows, columns=["match_id", "team", "player", "type", "x0", "y0", "x1", "y1"])
shots = pd.DataFrame(shot_rows)
losses = pd.DataFrame(loss_rows, columns=["match_id", "x", "y"])
moves.to_parquet(os.path.join(DATA, "moves.parquet"), index=False)
shots.to_csv(os.path.join(DATA, "shots.csv"), index=False, encoding="utf-8")
losses.to_csv(os.path.join(DATA, "losses.csv"), index=False, encoding="utf-8")
shots.to_csv(os.path.join(GK_DATA, "keeper_shots.csv"), index=False, encoding="utf-8")
print(f"Saved moves={len(moves):,} (pass+carry), shots={len(shots)}, losses={len(losses):,}")
print(f"  on-target shots={int(shots['on_target'].sum())}, goals={int(shots['goal'].sum())}, keepers={shots['keeper'].nunique()}")
print(f"  -> {os.path.join(DATA,'moves.parquet')}")
print(f"  -> {os.path.join(GK_DATA,'keeper_shots.csv')}")
