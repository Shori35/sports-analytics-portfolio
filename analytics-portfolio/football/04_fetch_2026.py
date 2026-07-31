# -*- coding: utf-8 -*-
"""
04_fetch_2026.py — Pull 2026 FIFA World Cup data from FBref (via soccerdata) ONCE and
cache to data/ as clean CSVs, so the analysis runs fully offline & reproducibly.

NOTE: FBref has 2026 results/shots/shots-on-target but NO xG (the Expected block is
absent — Opta xG not published for this tournament as of 2026-07). So this module uses
conversion (goals per shot on target) as the finishing measure instead of xG.

soccerdata scrapes FBref with Selenium/Chrome — slow and occasionally flaky. Run once;
downstream scripts read the saved CSVs.
"""
import os, warnings, re
warnings.filterwarnings("ignore")
import pandas as pd
import soccerdata as sd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)


def flatten(df):
    df = df.copy()
    df.columns = [c[1] if (isinstance(c, tuple) and c[1]) else
                  (c[0] if isinstance(c, tuple) else c) for c in df.columns]
    return df.reset_index()


def main():
    fb = sd.FBref(leagues="INT-World Cup", seasons="2026")

    # --- schedule / results ---
    sch = fb.read_schedule().reset_index()
    def parse_score(s, idx):
        m = re.match(r"\s*(\d+)\D+(\d+)", str(s))
        return int(m.group(idx)) if m else None
    sch["home_score"] = sch["score"].map(lambda s: parse_score(s, 1))
    sch["away_score"] = sch["score"].map(lambda s: parse_score(s, 2))
    keep = ["round", "date", "home_team", "away_team", "home_score", "away_score", "game_id"]
    keep = [c for c in keep if c in sch.columns]
    sch[keep].to_csv(os.path.join(DATA, "wc2026_matches.csv"),
                     index=False, encoding="utf-8-sig")
    print("schedule:", len(sch), "matches; rounds:",
          sorted(sch["round"].dropna().unique().tolist()))

    # --- team shooting (tournament totals) ---
    ts = flatten(fb.read_team_season_stats(stat_type="shooting"))
    ts.to_csv(os.path.join(DATA, "wc2026_team_shooting.csv"),
              index=False, encoding="utf-8-sig")
    print("team shooting:", ts.shape, "cols:", list(ts.columns))

    # --- player shooting (tournament totals) ---
    ps = flatten(fb.read_player_season_stats(stat_type="shooting"))
    ps.to_csv(os.path.join(DATA, "wc2026_player_shooting.csv"),
              index=False, encoding="utf-8-sig")
    print("player shooting:", ps.shape)

    print("\nSaved 2026 CSVs to", DATA)


if __name__ == "__main__":
    main()
