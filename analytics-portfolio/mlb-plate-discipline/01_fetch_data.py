# -*- coding: utf-8 -*-
"""
01_fetch_data.py — Build MLB 2026 per-batter PLATE DISCIPLINE metrics from Statcast
pitch-level data (FanGraphs plate-discipline is blocked, so we compute from pitches).

Pulls the season pitch-by-pitch data (cached by pybaseball), then aggregates per batter:
chase% (O-Swing), Z-Swing%, Swing%, Contact%, Z-Contact%, O-Contact%, Whiff/SwStr%.
Saves a small per-batter CSV (data/plate_discipline_2026.csv). Slow pull -> run once.
"""
import os, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from pybaseball import statcast

START, END = "2026-03-26", "2026-08-02"
MIN_PITCHES = 750
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

SWING = {"swinging_strike", "swinging_strike_blocked", "foul", "foul_tip",
         "hit_into_play", "foul_bunt", "missed_bunt", "bunt_foul_tip"}
WHIFF = {"swinging_strike", "swinging_strike_blocked", "missed_bunt", "foul_tip", "bunt_foul_tip"}


def main():
    print(f"Pulling statcast {START}..{END} (this is large; cached after first run)...")
    df = statcast(start_dt=START, end_dt=END)
    df = df.dropna(subset=["batter", "zone", "description"])
    df["in_zone"] = df["zone"].between(1, 9)
    df["swing"] = df["description"].isin(SWING)
    df["whiff"] = df["description"].isin(WHIFF)
    print("pitches:", len(df))

    g = df.groupby("batter")
    out = pd.DataFrame({
        "pitches": g.size(),
        "oz": g.apply(lambda d: (~d["in_zone"]).sum()),
        "iz": g.apply(lambda d: d["in_zone"].sum()),
        "oz_swing": g.apply(lambda d: (d["swing"] & ~d["in_zone"]).sum()),
        "iz_swing": g.apply(lambda d: (d["swing"] & d["in_zone"]).sum()),
        "swings": g.apply(lambda d: d["swing"].sum()),
        "whiffs": g.apply(lambda d: d["whiff"].sum()),
        "iz_whiff": g.apply(lambda d: (d["whiff"] & d["in_zone"]).sum()),
        "oz_whiff": g.apply(lambda d: (d["whiff"] & ~d["in_zone"]).sum()),
    }).reset_index().rename(columns={"batter": "player_id"})

    out = out[out["pitches"] >= MIN_PITCHES].copy()
    out["chase_pct"] = 100 * out["oz_swing"] / out["oz"]              # O-Swing%
    out["zswing_pct"] = 100 * out["iz_swing"] / out["iz"]            # Z-Swing%
    out["swing_pct"] = 100 * out["swings"] / out["pitches"]
    out["contact_pct"] = 100 * (out["swings"] - out["whiffs"]) / out["swings"]
    out["zcontact_pct"] = 100 * (out["iz_swing"] - out["iz_whiff"]) / out["iz_swing"]
    out["ocontact_pct"] = 100 * (out["oz_swing"] - out["oz_whiff"]) / out["oz_swing"]
    out["swstr_pct"] = 100 * out["whiffs"] / out["pitches"]
    out = out.round(2)
    out.to_csv(os.path.join(DATA, "plate_discipline_2026.csv"), index=False, encoding="utf-8-sig")
    print(f"Saved {len(out)} batters (>= {MIN_PITCHES} pitches) -> plate_discipline_2026.csv")


if __name__ == "__main__":
    main()
