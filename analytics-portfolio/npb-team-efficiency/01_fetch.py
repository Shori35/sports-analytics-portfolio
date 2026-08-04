# -*- coding: utf-8 -*-
"""
01_fetch.py — NPB (Japanese pro baseball) 2024 team batting & pitching (both leagues).
Source: npb.jp official stats (Central: *_c, Pacific: *_p). A team's pitching W/L IS its record,
so we get wins, runs scored (batting) and runs allowed (pitching) — enough for efficiency,
Pythagorean and league-style analysis. Shared by the two NPB modules.
"""
import os, warnings
warnings.filterwarnings("ignore")
import requests, io
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
YEAR = 2024
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36"}
# positional column names (npb.jp table order)
BAT = ["team", "AVG", "G", "PA", "AB", "R", "H", "2B", "3B", "HR", "TB", "RBI", "SB", "CS",
       "SH", "SF", "BB", "IBB", "HBP", "SO", "GDP", "SLG", "OBP"]
PIT = ["team", "ERA", "G", "W", "L", "SV", "HLD", "HP", "CG", "SHO", "noBB", "Wpct", "batters",
       "IP", "IPfrac", "H", "HR", "BB", "IBB", "HBP", "SO", "WP", "BK", "RA", "ER"]
JP2EN = {"巨": "Giants", "阪神": "Tigers", "DeNA": "BayStars", "広": "Carp", "ヤクルト": "Swallows",
         "中": "Dragons", "ソフト": "Hawks", "日本ハム": "Fighters", "ロッテ": "Marines",
         "楽天": "Eagles", "西武": "Lions", "オリックス": "Buffaloes"}


def biggest(url):
    r = requests.get(url, headers=UA, timeout=30); r.encoding = "utf-8"
    return max(pd.read_html(io.StringIO(r.text)), key=lambda t: t.size)


def en(name):
    s = str(name).replace("　", "").strip()
    for k, v in JP2EN.items():
        if k in s:
            return v
    return s


frames = []
for lg, code in [("Central", "c"), ("Pacific", "p")]:
    b = biggest(f"https://npb.jp/bis/{YEAR}/stats/tmb_{code}.html"); b.columns = BAT[:b.shape[1]]
    p = biggest(f"https://npb.jp/bis/{YEAR}/stats/tmp_{code}.html"); p.columns = PIT[:p.shape[1]]
    b["team"] = b["team"].apply(en); p["team"] = p["team"].apply(en)
    m = b.merge(p[["team", "ERA", "W", "L", "RA", "ER", "IP"]], on="team", suffixes=("", "_p"))
    m["league"] = lg
    frames.append(m)
    print(f"  {lg}: {len(m)} teams -> {b['team'].tolist()}")

df = pd.concat(frames, ignore_index=True)
for c in df.columns:
    if c not in ("team", "league"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
out = os.path.join(DATA, "npb_teams_2024.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} NPB teams -> {out}")
print(df[["team", "league", "G", "R", "RA", "W", "L", "HR", "SB", "SH", "SO"]].to_string(index=False))
