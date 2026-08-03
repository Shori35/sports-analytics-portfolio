# -*- coding: utf-8 -*-
"""
01_fetch.py — Multi-season Statcast hitter data for a wOBA FORECASTING model.
Pulls expected stats (xwOBA/wOBA) + batted-ball quality (barrels, EV, hard-hit) for
2021-2026, merged per player-season. We then predict each hitter's NEXT-season wOBA from
their CURRENT-season skill signals — the core regression-to-the-mean question.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from pybaseball import statcast_batter_expected_stats, statcast_batter_exitvelo_barrels

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASONS = [2021, 2022, 2023, 2024, 2025, 2026]

frames = []
for yr in SEASONS:
    try:
        e = statcast_batter_expected_stats(yr, minPA=100)
        b = statcast_batter_exitvelo_barrels(yr, minBBE=30)
    except Exception as ex:
        print(f"  {yr} failed: {type(ex).__name__}"); continue
    bcols = ["player_id", "avg_hit_speed", "ev95percent", "brl_percent", "brl_pa", "anglesweetspotpercent"]
    m = e.merge(b[[c for c in bcols if c in b.columns]], on="player_id", how="left")
    m["year"] = yr
    frames.append(m)
    print(f"  {yr}: {len(m)} hitters (>=100 PA)")
    time.sleep(1.0)

allh = pd.concat(frames, ignore_index=True)
out = os.path.join(DATA, "hitter_seasons.csv")
allh.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(allh)} player-seasons across {len(SEASONS)} seasons -> {out}")
print("Columns:", [c for c in allh.columns])
