# -*- coding: utf-8 -*-
"""
01_fetch_data.py — Alperen Şengün 2025-26 deep-dive data via nba_api.
Pulls league player Base + Advanced (per-game) for percentile context and the playmaking-big
comparison, plus Houston's on/off splits (Şengün on vs off court). Cached to data/*.csv.
"""
import os, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerstats, teamplayeronoffdetails, playergamelog

SEASON = "2025-26"
ROX = 1610612745
SENGUN = 1630578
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
    time.sleep(1)
    try:
        oo = teamplayeronoffdetails.TeamPlayerOnOffDetails(
            team_id=ROX, season=SEASON, measure_type_detailed_defense="Advanced",
            per_mode_detailed="PerGame").get_data_frames()
        # frames: [overall, on-court, off-court]
        oo[1].to_csv(os.path.join(DATA, "rox_oncourt.csv"), index=False, encoding="utf-8-sig")
        oo[2].to_csv(os.path.join(DATA, "rox_offcourt.csv"), index=False, encoding="utf-8-sig")
        print("on/off frames saved:", oo[1].shape, oo[2].shape)
    except Exception as e:
        print("on/off FAILED:", type(e).__name__, e)
    time.sleep(1)
    # Şengün game-by-game log (for bootstrap CI on his season averages / percentiles)
    try:
        gl = playergamelog.PlayerGameLog(player_id=SENGUN, season=SEASON).get_data_frames()[0]
        gl.to_csv(os.path.join(DATA, "sengun_gamelog.csv"), index=False, encoding="utf-8-sig")
        print("gamelog:", gl.shape)
    except Exception as e:
        print("gamelog FAILED:", type(e).__name__, e)
    print("Done.")


if __name__ == "__main__":
    main()
