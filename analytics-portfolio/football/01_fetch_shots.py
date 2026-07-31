# -*- coding: utf-8 -*-
"""
01_fetch_shots.py — Pull all shots from StatsBomb open data for the 2022 FIFA World Cup.

Saves a tidy shots table (one row per shot) with xG, outcome, player/team, and the
match phase (Group Stage vs Knockout) to data/wc2022_shots.csv so the rest of the
pipeline is reproducible offline.

Data source: StatsBomb Open Data (https://github.com/statsbomb/open-data) via statsbombpy.
Competition 43 (FIFA World Cup), season 106 (2022).
"""
import os
import warnings
warnings.filterwarnings("ignore")
import pandas as pd
from statsbombpy import sb

COMP_ID, SEASON_ID = 43, 106
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

KNOCKOUT_STAGES = {
    "Round of 16", "Quarter-finals", "Semi-finals",
    "3rd Place Final", "Final",
}


def main():
    matches = sb.matches(competition_id=COMP_ID, season_id=SEASON_ID)
    print(f"Matches: {len(matches)}")
    matches.to_csv(os.path.join(DATA, "wc2022_matches.csv"), index=False)

    stage_by_match = dict(zip(matches["match_id"], matches["competition_stage"]))

    rows = []
    for i, mid in enumerate(matches["match_id"], 1):
        try:
            ev = sb.events(match_id=int(mid))
        except Exception as e:
            print(f"  [WARN] match {mid} failed: {type(e).__name__} {e}")
            continue
        shots = ev[ev["type"] == "Shot"].copy()
        if shots.empty:
            continue
        stage = stage_by_match.get(mid, "")
        phase = "Knockout" if stage in KNOCKOUT_STAGES else "Group"
        for _, s in shots.iterrows():
            rows.append({
                "match_id": mid,
                "stage": stage,
                "phase": phase,
                "period": s.get("period"),         # 5 = penalty shootout (excluded later)
                "team": s.get("team"),
                "player": s.get("player"),
                "minute": s.get("minute"),
                "xg": s.get("shot_statsbomb_xg"),
                "outcome": s.get("shot_outcome"),
                "type": s.get("shot_type"),        # Open Play / Penalty / Free Kick ...
                "body_part": s.get("shot_body_part"),
                "goal": 1 if s.get("shot_outcome") == "Goal" else 0,
            })
        if i % 16 == 0:
            print(f"  ...{i}/{len(matches)} matches processed")

    df = pd.DataFrame(rows)
    df["xg"] = pd.to_numeric(df["xg"], errors="coerce")
    # Drop penalty-shootout kicks (period 5): they are not part of open-play/in-game
    # finishing and StatsBomb otherwise counts them as goals, inflating totals well
    # past the official 172 goals of WC2022.
    before = len(df)
    df = df[df["period"] != 5].copy()
    print(f"Dropped {before - len(df)} shootout kicks (period 5).")
    out = os.path.join(DATA, "wc2022_shots.csv")
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\nSaved {len(df)} shots -> {out}")
    print(f"Total goals: {df['goal'].sum()}  Total xG: {df['xg'].sum():.1f}")
    print("Shots by phase:\n", df.groupby("phase").agg(shots=("goal", "size"),
                                                        goals=("goal", "sum"),
                                                        xg=("xg", "sum")).round(1))


if __name__ == "__main__":
    main()
