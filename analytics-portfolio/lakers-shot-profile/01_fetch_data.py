# -*- coding: utf-8 -*-
"""
01_fetch_data.py — Pull Lakers 2025-26 shot-location profile (offense + defense) from
stats.nba.com via nba_api and cache to data/*.csv so the analysis is reproducible offline.

Two endpoints (leaguedashteamshotlocations, By Zone, PerGame), all 30 teams:
  - Base     -> shots TAKEN by each team, by zone (offense)
  - Opponent -> shots ALLOWED by each team, by zone (defense)
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguedashteamshotlocations

SEASON = "2025-26"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)


def flatten(df):
    """Flatten the 2-level shot-category column index into 'Zone|STAT'."""
    cols = []
    for c in df.columns:
        if isinstance(c, tuple):
            top, bot = c
            cols.append(bot if top in ("", None) else f"{top}|{bot}")
        else:
            cols.append(c)
    df = df.copy(); df.columns = cols
    return df


def pull(measure, fname):
    r = leaguedashteamshotlocations.LeagueDashTeamShotLocations(
        season=SEASON, measure_type_simple=measure,
        per_mode_detailed="PerGame", distance_range="By Zone")
    df = flatten(r.get_data_frames()[0])
    df.to_csv(os.path.join(DATA, fname), index=False, encoding="utf-8-sig")
    print(f"{measure}: {df.shape} -> {fname}")
    return df


def main():
    pull("Base", "lal_offense_shotloc.csv")
    time.sleep(1.0)
    pull("Opponent", "lal_defense_shotloc.csv")
    print("Done. Saved offense + defense shot-location tables (30 teams).")


if __name__ == "__main__":
    main()
