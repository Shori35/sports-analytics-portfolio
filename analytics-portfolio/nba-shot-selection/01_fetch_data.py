# -*- coding: utf-8 -*-
"""
01_fetch_data.py — NBA shot-selection / "3-point revolution" data via nba_api.
Pulls team shot-location mix (By Zone) for 2025-26 AND a mid-2010s comparison season
(2013-14) to show the shift, plus 2025-26 team Offensive Rating to link selection<->efficiency.
Cached to data/*.csv.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguedashteamshotlocations, leaguedashteamstats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)


def flatten(df):
    cols = []
    for c in df.columns:
        if isinstance(c, tuple):
            top, bot = c
            cols.append(bot if top in ("", None) else f"{top}|{bot}")
        else:
            cols.append(c)
    df = df.copy(); df.columns = cols
    return df


def shotloc(season, fname):
    r = leaguedashteamshotlocations.LeagueDashTeamShotLocations(
        season=season, measure_type_simple="Base",
        per_mode_detailed="PerGame", distance_range="By Zone")
    df = flatten(r.get_data_frames()[0])
    df.to_csv(os.path.join(DATA, fname), index=False, encoding="utf-8-sig")
    print(f"{season} shotloc: {df.shape} -> {fname}")


def main():
    shotloc("2025-26", "shotloc_2025_26.csv")
    time.sleep(1.0)
    shotloc("2013-14", "shotloc_2013_14.csv")
    time.sleep(1.0)
    adv = leaguedashteamstats.LeagueDashTeamStats(
        season="2025-26", measure_type_detailed_defense="Advanced",
        per_mode_detailed="PerGame").get_data_frames()[0]
    adv[["TEAM_ID", "TEAM_NAME", "OFF_RATING", "PACE"]].to_csv(
        os.path.join(DATA, "team_adv_2025_26.csv"), index=False, encoding="utf-8-sig")
    print("advanced:", adv.shape)
    print("Done.")


if __name__ == "__main__":
    main()
