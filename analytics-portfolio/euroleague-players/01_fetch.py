# -*- coding: utf-8 -*-
"""
01_fetch.py — EuroLeague 2024-25 player stats (for a player-value analysis).
Who are the most valuable players by production per minute and efficiency (PIR)? Pull traditional
+ advanced player stats; Turkish-club players (Fenerbahce, Efes) are flagged in the analysis.
"""
import os, warnings
warnings.filterwarnings("ignore")
from euroleague_api.player_stats import PlayerStats

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = 2024

ps = PlayerStats()
trad = ps.get_player_stats_single_season(endpoint="traditional", season=SEASON, phase_type_code=None, statistic_mode="PerGame")
adv = ps.get_player_stats_single_season(endpoint="advanced", season=SEASON, phase_type_code=None, statistic_mode="PerGame")
trad.to_csv(os.path.join(DATA, "players_traditional.csv"), index=False, encoding="utf-8")
adv.to_csv(os.path.join(DATA, "players_advanced.csv"), index=False, encoding="utf-8")
print("traditional cols:", [c for c in trad.columns])
print("advanced cols:", [c for c in adv.columns])
print(f"Saved traditional {trad.shape}, advanced {adv.shape}")
