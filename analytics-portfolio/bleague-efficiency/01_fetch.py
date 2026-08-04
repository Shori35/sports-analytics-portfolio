# -*- coding: utf-8 -*-
"""
01_fetch.py — B.League 2025-26 team stats (all teams) for a league-wide efficiency analysis.
Source data were captured from RealGM (Japanese B.League, league id 105) via the in-app browser
for the Kyoto Hannaryz module (RealGM blocks scripted requests with 403). Here we load those
league-wide tables (team, opponent, advanced) so this module stays self-contained.
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SRC = os.path.join(HERE, "..", "kyoto-hannaryz", "data")

for name in ["bleague_advanced.csv", "bleague_team.csv", "bleague_opponent.csv"]:
    df = pd.read_csv(os.path.join(SRC, name))
    df.columns = [c.lstrip("﻿") for c in df.columns]
    df.to_csv(os.path.join(DATA, name), index=False, encoding="utf-8")
    print(f"  loaded {name}: {df.shape}")
print(f"Saved league-wide B.League tables -> {DATA}")
