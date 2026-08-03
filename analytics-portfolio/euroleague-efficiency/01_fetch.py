# -*- coding: utf-8 -*-
"""
01_fetch.py — EuroLeague 2024-25 team efficiency data (standings + traditional + advanced).
We combine season standings (points for/against, wins) with team box stats (to estimate
possessions) and advanced Four Factors, to rank offensive/defensive efficiency and see where
the Turkish clubs (Fenerbahce Beko, Anadolu Efes) stand.
"""
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from euroleague_api.team_stats import TeamStats
from euroleague_api.standings import Standings

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2024

ts = TeamStats()
trad = ts.get_team_stats_single_season(endpoint="traditional", season=SEASON, phase_type_code=None, statistic_mode="PerGame")
adv = ts.get_team_stats_single_season(endpoint="advanced", season=SEASON, phase_type_code=None, statistic_mode="PerGame")
stand = Standings().get_standings(season=SEASON, round_number=34)

trad.to_csv(os.path.join(DATA, "traditional.csv"), index=False, encoding="utf-8")
adv.to_csv(os.path.join(DATA, "advanced.csv"), index=False, encoding="utf-8")
stand.to_csv(os.path.join(DATA, "standings.csv"), index=False, encoding="utf-8")
print("traditional cols:", [c for c in trad.columns])
print("advanced cols:", [c for c in adv.columns])
print("standings teams:", stand["club.name"].tolist())
print(f"Saved: traditional {trad.shape}, advanced {adv.shape}, standings {stand.shape}")
