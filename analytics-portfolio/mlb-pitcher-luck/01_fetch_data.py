# -*- coding: utf-8 -*-
"""
01_fetch_data.py — Pull MLB 2026 (season-to-date) PITCHER expected-stats + contact-quality
and cache to CSV. For a skill-vs-luck / regression analysis: ERA vs xERA (expected ERA).

Sources (free, public):
  - Baseball Savant expected-statistics leaderboard (type=pitcher): era, xera,
    era_minus_xera_diff, woba, est_woba (xwOBA against) ...  (requests + browser UA; urllib 403s)
  - pybaseball statcast_pitcher_exitvelo_barrels (2026): brl_percent (barrel% allowed),
    ev95percent (hard-hit% allowed), avg_hit_speed — the contact-quality skill behind xERA.
"""
import os, io, time, warnings
warnings.filterwarnings("ignore")
import requests
import pandas as pd
from pybaseball import statcast_pitcher_exitvelo_barrels

YEAR = 2026
MULTI_YEARS = [2021, 2022, 2023, 2024, 2025, 2026]   # for multi-season ERA↔xERA regression
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120 Safari/537.36"}


def main():
    url = ("https://baseballsavant.mlb.com/leaderboard/expected_statistics?type=pitcher"
           "&year=%d&position=&team=&filterType=bip&min=q&csv=true" % YEAR)
    r = requests.get(url, headers=UA, timeout=90)
    r.raise_for_status()
    xs = pd.read_csv(io.StringIO(r.text))
    xs.to_csv(os.path.join(DATA, "pitcher_expected_2026.csv"), index=False, encoding="utf-8-sig")
    print(f"expected-stats (pitchers): {xs.shape}")

    bb = statcast_pitcher_exitvelo_barrels(YEAR, minBBE=50)
    bb.to_csv(os.path.join(DATA, "pitcher_exitvelo_2026.csv"), index=False, encoding="utf-8-sig")
    print(f"exitvelo/barrels (pitchers): {bb.shape}")

    # multi-season expected-stats (era / xera) for regression-to-the-mean of ERA-xERA
    frames = []
    for yr in MULTI_YEARS:
        u = ("https://baseballsavant.mlb.com/leaderboard/expected_statistics?type=pitcher"
             "&year=%d&position=&team=&filterType=bip&min=100&csv=true" % yr)
        try:
            rr = requests.get(u, headers=UA, timeout=90); rr.raise_for_status()
            fx = pd.read_csv(io.StringIO(rr.text)); fx["year"] = yr
            frames.append(fx[["player_id", "year", "pa", "era", "xera", "woba", "est_woba"]])
            print(f"  {yr}: {len(fx)} pitchers")
        except Exception as ex:
            print(f"  {yr} failed: {type(ex).__name__}")
        time.sleep(1.0)
    multi = pd.concat(frames, ignore_index=True)
    multi.to_csv(os.path.join(DATA, "pitcher_expected_multi.csv"), index=False, encoding="utf-8-sig")
    print(f"multi-season expected-stats: {multi.shape} ({multi['year'].nunique()} seasons)")
    print("Done — saved 3 CSVs.")


if __name__ == "__main__":
    main()
