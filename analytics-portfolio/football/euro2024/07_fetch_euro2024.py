# -*- coding: utf-8 -*-
"""
07_fetch_euro2024.py — Pull every shot from StatsBomb open data for UEFA Euro 2024,
keeping the rich fields needed for a comprehensive GOAL analysis: pitch location (x,y),
play pattern (open play vs corner/free-kick/etc.), body part, technique, shot type,
minute/period and xG.  Saved to data/euro2024_shots.csv for an offline, reproducible pipeline.

Source: StatsBomb Open Data — UEFA Euro 2024 (competition_id 55, season_id 282), 51 matches.
"""
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from statsbombpy import sb

COMP_ID, SEASON_ID = 55, 282
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

KNOCKOUT = {"Round of 16", "Quarter-finals", "Semi-finals", "Final"}


def main():
    matches = sb.matches(competition_id=COMP_ID, season_id=SEASON_ID)
    matches.to_csv(os.path.join(DATA, "euro2024_matches.csv"), index=False)
    stage_by = dict(zip(matches["match_id"], matches["competition_stage"]))
    print(f"Matches: {len(matches)}")

    rows = []
    for i, mid in enumerate(matches["match_id"], 1):
        try:
            ev = sb.events(match_id=int(mid))
        except Exception as e:
            print(f"  [WARN] match {mid}: {type(e).__name__} {e}")
            continue
        shots = ev[ev["type"] == "Shot"].copy()
        if shots.empty:
            continue
        stage = stage_by.get(mid, "")
        phase = "Knockout" if stage in KNOCKOUT else "Group"
        for _, s in shots.iterrows():
            loc = s.get("location") or [None, None]
            x = loc[0] if isinstance(loc, (list, tuple)) and len(loc) >= 2 else None
            y = loc[1] if isinstance(loc, (list, tuple)) and len(loc) >= 2 else None
            rows.append({
                "match_id": mid, "stage": stage, "phase": phase,
                "period": s.get("period"), "minute": s.get("minute"),
                "team": s.get("team"), "player": s.get("player"),
                "x": x, "y": y,
                "play_pattern": s.get("play_pattern"),
                "shot_type": s.get("shot_type"),
                "body_part": s.get("shot_body_part"),
                "technique": s.get("shot_technique"),
                "outcome": s.get("shot_outcome"),
                "xg": s.get("shot_statsbomb_xg"),
                "goal": 1 if s.get("shot_outcome") == "Goal" else 0,
            })
        if i % 12 == 0:
            print(f"  ...{i}/{len(matches)}")

    df = pd.DataFrame(rows)
    df["xg"] = pd.to_numeric(df["xg"], errors="coerce")
    # drop penalty-shootout kicks (period 5) — not in-game goals
    before = len(df)
    df = df[df["period"] != 5].copy()
    out = os.path.join(DATA, "euro2024_shots.csv")
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"Dropped {before - len(df)} shootout kicks. Saved {len(df)} shots -> {out}")
    g = df[df["goal"] == 1]
    print(f"Goals (from shots): {len(g)}  | xG total: {df['xg'].sum():.1f}")
    print("play_pattern of goals:\n", g["play_pattern"].value_counts().to_string())
    print("shot_type of goals:\n", g["shot_type"].value_counts().to_string())
    print("body_part of goals:\n", g["body_part"].value_counts().to_string())


if __name__ == "__main__":
    main()
