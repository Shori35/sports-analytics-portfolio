# -*- coding: utf-8 -*-
"""
01_fetch.py — Statcast pitch-level data for a pitch-type PREDICTION (classification) model.
How predictable is the next pitch from the game situation (count, base/out state, sequence)?
We pull ~3 weeks of 2025 pitches and keep the pre-pitch context needed to predict pitch type.
"""
import os, warnings
warnings.filterwarnings("ignore")
from pybaseball import statcast

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
START, END = "2025-06-01", "2025-06-21"

print(f"Fetching Statcast pitches {START} .. {END} ...")
d = statcast(start_dt=START, end_dt=END)
keep = ["game_date", "game_pk", "pitcher", "batter", "at_bat_number", "pitch_number",
        "pitch_type", "balls", "strikes", "outs_when_up", "inning", "stand", "p_throws",
        "on_1b", "on_2b", "on_3b", "home_score", "away_score"]
d = d[[c for c in keep if c in d.columns]].dropna(subset=["pitch_type"])
out = os.path.join(DATA, "pitches.csv")
d.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(d):,} pitches -> {out}")
print("pitch_type:", d["pitch_type"].value_counts().head(12).to_dict())
