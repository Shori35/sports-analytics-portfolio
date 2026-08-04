# -*- coding: utf-8 -*-
"""
00_fetch_opponents.py — cache the FINAL 2025-26 Süper Lig table so the causal model can
control for OPPONENT STRENGTH (a real confounder: were the Osimhen-out games against tougher
opponents?). We validated that the league table is consistent with the Galatasaray fixture data
(Galatasaray = 77 pts, GF 77, GA 30 in both), so each opponent's final points/GD is a valid
external strength measure. Cached to data/superlig_2025_26_table.csv (fetch once).

Source: Wikipedia "2025-26 Süper Lig" league table (read_html + UA header).
"""
import os, io, warnings
warnings.filterwarnings("ignore")
import requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
OUT = os.path.join(DATA, "superlig_2025_26_table.csv")

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
URL = "https://en.wikipedia.org/wiki/2025%E2%80%9326_S%C3%BCper_Lig"

r = requests.get(URL, headers=UA, timeout=30); r.raise_for_status()
tabs = pd.read_html(io.StringIO(r.text))

table = None
for t in tabs:
    cols = [str(c) for c in t.columns]
    if {"Pos", "Team", "Pts", "GF", "GA"}.issubset(set(cols)) and t.shape[0] == 18:
        table = t; break
if table is None:
    raise SystemExit("League table not found on page (layout may have changed).")

# clean team names: strip trailing markers like "(C)", "(R)", footnote brackets
table = table[["Pos", "Team", "Pld", "W", "D", "L", "GF", "GA", "GD", "Pts"]].copy()
table["Team"] = (table["Team"].astype(str)
                 .str.replace(r"\s*\((C|R)\)", "", regex=True)
                 .str.replace(r"\[[^\]]*\]", "", regex=True)
                 .str.strip())
for c in ["Pos", "Pld", "W", "D", "L", "GF", "GA", "Pts"]:
    # strip footnote markers like "37[b]" before numeric parse
    table[c] = pd.to_numeric(table[c].astype(str).str.replace(r"\[[^\]]*\]", "", regex=True),
                             errors="coerce")
table["GD"] = table["GF"] - table["GA"]

table.to_csv(OUT, index=False, encoding="utf-8")
print(f"Saved final Süper Lig 2025-26 table ({len(table)} teams) -> {OUT}")
print(table[["Pos", "Team", "Pts", "GD"]].to_string(index=False))
