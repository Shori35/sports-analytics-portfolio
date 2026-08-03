# -*- coding: utf-8 -*-
"""
01_fetch.py — MLB 2026 fielding: Outs Above Average (OAA) leaderboard.
Baseball Savant OAA measures how many outs a fielder makes above/below what an average
fielder would, given the difficulty of each opportunity (Statcast tracking). Defense is the
least-covered facet of the portfolio; this fills it. Savant CSV needs a browser User-Agent.
"""
import os, io, requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
YEAR = 2026
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124 Safari/537.36"}
url = (f"https://baseballsavant.mlb.com/leaderboard/outs_above_average?type=Fielder"
       f"&startYear={YEAR}&endYear={YEAR}&split=no&team=&range=year&min=q&pos=&roles="
       f"&viz=hide&csv=true")

print("Fetching Savant OAA leaderboard ...")
r = requests.get(url, headers=UA, timeout=60); r.raise_for_status()
df = pd.read_csv(io.StringIO(r.text))
out = os.path.join(DATA, "oaa_2026.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"Saved {len(df)} qualified fielders, {df.shape[1]} cols -> {out}")
print("Positions:", df["primary_pos_formatted"].value_counts().to_dict())
print("OAA range:", int(df["outs_above_average"].min()), "..", int(df["outs_above_average"].max()))
