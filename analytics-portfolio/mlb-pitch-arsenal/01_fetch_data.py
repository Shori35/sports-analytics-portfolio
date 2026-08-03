# -*- coding: utf-8 -*-
"""
01_fetch_data.py — MLB 2026 pitch-arsenal stats from Baseball Savant (per pitcher x pitch type):
run_value_per_100, pitch_usage, whiff_percent, ba/slg/woba against. For "which pitches miss bats
and prevent runs" (stuff) analysis. Cached to data/pitch_arsenal_2026.csv.
"""
import os, io, warnings
warnings.filterwarnings("ignore")
import requests, pandas as pd

YEAR = 2026
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data"); os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}


def main():
    url = ("https://baseballsavant.mlb.com/leaderboard/pitch-arsenal-stats?type=pitcher"
           "&pitchType=&year=%d&team=&min=50&csv=true" % YEAR)
    r = requests.get(url, headers=UA, timeout=90); r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    df.to_csv(os.path.join(DATA, "pitch_arsenal_2026.csv"), index=False, encoding="utf-8-sig")
    print("pitch-arsenal:", df.shape)
    print("pitch types:", sorted(df["pitch_name"].dropna().unique().tolist()))


if __name__ == "__main__":
    main()
