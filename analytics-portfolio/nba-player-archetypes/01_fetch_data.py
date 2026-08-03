# -*- coding: utf-8 -*-
"""
01_fetch_data.py — NBA 2025-26 player stats for archetype clustering.
Pulls Base + Advanced per-game (all players); the analysis builds rate-based playstyle
features and clusters them. Cached to data/*.csv.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
from nba_api.stats.endpoints import leaguedashplayerstats

SEASON = "2025-26"
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data"); os.makedirs(DATA, exist_ok=True)


def main():
    base = leaguedashplayerstats.LeagueDashPlayerStats(
        season=SEASON, measure_type_detailed_defense="Base", per_mode_detailed="PerGame").get_data_frames()[0]
    base.to_csv(os.path.join(DATA, "league_base.csv"), index=False, encoding="utf-8-sig")
    print("base:", base.shape)
    time.sleep(1)
    adv = leaguedashplayerstats.LeagueDashPlayerStats(
        season=SEASON, measure_type_detailed_defense="Advanced", per_mode_detailed="PerGame").get_data_frames()[0]
    adv.to_csv(os.path.join(DATA, "league_adv.csv"), index=False, encoding="utf-8-sig")
    print("adv:", adv.shape)


if __name__ == "__main__":
    main()
