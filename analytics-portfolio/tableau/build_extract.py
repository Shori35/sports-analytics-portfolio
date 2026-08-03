# -*- coding: utf-8 -*-
"""
build_extract.py — pack the data marts into a single Tableau .hyper extract.
Open tableau/sports_analytics.hyper directly in Tableau Desktop (Connect > More > Tableau
Hyper) and build the dashboards described in BLUEPRINT.md. One file, all tables, no DB needed.
"""
import os
import pandas as pd
import pantab

HERE = os.path.dirname(os.path.abspath(__file__))
MARTS = os.path.join(HERE, "..", "warehouse", "marts")
OUT = os.path.join(HERE, "sports_analytics.hyper")

TABLES = ["dim_analyses", "mlb_hitter_seasons", "nba_player_seasons",
          "nfl_qb_2025", "mlb_fielding_oaa", "nba_clutch"]

frames = {}
for t in TABLES:
    df = pd.read_csv(os.path.join(MARTS, t + ".csv"))
    # object columns -> string (Hyper needs a concrete type)
    for c in df.columns:
        if df[c].dtype == "object":
            df[c] = df[c].astype("string")
    frames[t] = df

pantab.frames_to_hyper(frames, OUT)
print(f"Wrote {OUT}")
for t, df in frames.items():
    print(f"  {t:24s} {len(df):5d} rows")
