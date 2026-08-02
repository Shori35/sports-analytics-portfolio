# -*- coding: utf-8 -*-
"""
01_fetch_data.py — Pull MLB 2026 (season-to-date) BAT-TRACKING data + production, cache to CSV.

Sources (all free, public):
  - Baseball Savant bat-tracking leaderboard (per batter): avg_bat_speed, swing_length,
    hard_swing_rate, squared_up_per_swing, blast_per_swing, whiff_per_swing, contact ...
  - pybaseball statcast_batter_expected_stats (2026): wOBA / est_wOBA (xwOBA), est_SLG ...
  - pybaseball statcast_batter_exitvelo_barrels (2026): barrel% (brl_percent), avg EV, hard-hit% ...

Bat tracking is Statcast's newest data (2024+). Merged on MLBAM player id.
"""
import os, io, warnings
warnings.filterwarnings("ignore")
import requests
import pandas as pd
from pybaseball import statcast_batter_expected_stats, statcast_batter_exitvelo_barrels

YEAR = 2026
MIN_SWINGS = 100
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120 Safari/537.36"}


def fetch_bat_tracking():
    url = ("https://baseballsavant.mlb.com/leaderboard/bat-tracking?attackZone=&batSide="
           "&contactType=&count=&dateStart=%d-03-01&dateEnd=%d-12-31&gameType=Regular"
           "&isHardHit=&minSwings=%d&minGroupSwings=1&pitchHand=&pitchType=&seasonStart="
           "&seasonEnd=&team=&type=batter&csv=true" % (YEAR, YEAR, MIN_SWINGS))
    r = requests.get(url, headers=UA, timeout=90)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    df.to_csv(os.path.join(DATA, "bat_tracking_2026.csv"), index=False, encoding="utf-8-sig")
    print(f"bat-tracking: {df.shape} (minSwings={MIN_SWINGS})")
    return df


def main():
    fetch_bat_tracking()
    ex = statcast_batter_expected_stats(YEAR, minPA=100)
    ex.to_csv(os.path.join(DATA, "expected_stats_2026.csv"), index=False, encoding="utf-8-sig")
    print(f"expected_stats: {ex.shape}")
    bb = statcast_batter_exitvelo_barrels(YEAR, minBBE=50)
    bb.to_csv(os.path.join(DATA, "exitvelo_barrels_2026.csv"), index=False, encoding="utf-8-sig")
    print(f"exitvelo_barrels: {bb.shape}")
    print("Done — saved 3 CSVs.")


if __name__ == "__main__":
    main()
