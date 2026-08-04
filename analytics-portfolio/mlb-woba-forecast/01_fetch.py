# -*- coding: utf-8 -*-
"""
01_fetch.py — Multi-season Statcast hitter data for a wOBA FORECASTING model.
Pulls expected stats (xwOBA/wOBA) + batted-ball quality (barrels, EV, hard-hit) for
2021-2026, merged per player-season. We then predict each hitter's NEXT-season wOBA from
their CURRENT-season skill signals — the core regression-to-the-mean question.

v2: also fetches each hitter's AGE (via MLB Stats API birthDate) — a known-strong predictor of
next-season change (young players rise, veterans decline) that the first version omitted.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import requests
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


# ---- age via MLB Stats API birthDate (age as of July 1 of the season) ----
def fetch_birthdates(ids):
    out = {}
    ids = [int(i) for i in ids]
    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        try:
            js = requests.get("https://statsapi.mlb.com/api/v1/people",
                              params={"personIds": ",".join(map(str, chunk))}, timeout=30).json()
            for p in js.get("people", []):
                bd = p.get("birthDate")
                if bd:
                    y, mo, d = (int(x) for x in bd.split("-"))
                    out[p["id"]] = (y, mo, d)
        except Exception as ex:
            print(f"  birthDate chunk {i} failed: {type(ex).__name__}")
        time.sleep(0.3)
    return out


bmap = fetch_birthdates(allh["player_id"].dropna().unique())
print(f"  birthDates resolved: {len(bmap)}/{allh['player_id'].nunique()} players")


def age_on_july1(pid, season):
    b = bmap.get(int(pid)) if pd.notna(pid) else None
    if not b:
        return None
    by, bmo, bd = b
    return season - by - (1 if (bmo, bd) > (7, 1) else 0)


allh["age"] = [age_on_july1(pid, yr) for pid, yr in zip(allh["player_id"], allh["year"])]

out = os.path.join(DATA, "hitter_seasons.csv")
allh.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(allh)} player-seasons across {len(SEASONS)} seasons -> {out}")
print(f"  age coverage: {allh['age'].notna().mean()*100:.1f}%  (median age {allh['age'].median():.0f})")
print("Columns:", [c for c in allh.columns])
