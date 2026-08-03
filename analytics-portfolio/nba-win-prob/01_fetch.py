# -*- coding: utf-8 -*-
"""
01_fetch.py — game states for an in-game Win Probability model (NBA 2024-25).
For a sample of games we pull play-by-play (score + time at every moment) plus the final result,
so we can learn P(home win | score margin, time remaining) and draw WP charts for comebacks.
"""
import os, re, time, random, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from nba_api.stats.endpoints import leaguegamelog, playbyplayv3

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
SEASON = "2024-25"; N_GAMES = 180
random.seed(42)


def parse_clock(c):
    m = re.match(r"PT(\d+)M([\d.]+)S", str(c))
    return int(m.group(1)) * 60 + float(m.group(2)) if m else None


def sec_remaining(period, sec_in):
    return (4 - period) * 720 + sec_in if period <= 4 else sec_in   # OT: treat as final


# outcomes from the team game log
gl = leaguegamelog.LeagueGameLog(season=SEASON, season_type_all_star="Regular Season",
                                 player_or_team_abbreviation="T", timeout=90).get_data_frames()[0]
games = []
for gid, g in gl.groupby("GAME_ID"):
    home = g[g["MATCHUP"].str.contains("vs.")]; away = g[g["MATCHUP"].str.contains("@")]
    if len(home) != 1 or len(away) != 1:
        continue
    h = home.iloc[0]; a = away.iloc[0]
    games.append({"game_id": gid, "home": h["TEAM_ABBREVIATION"], "away": a["TEAM_ABBREVIATION"],
                  "home_pts": int(h["PTS"]), "away_pts": int(a["PTS"]),
                  "home_win": int(h["WL"] == "W")})
gdf = pd.DataFrame(games)
gdf.to_csv(os.path.join(DATA, "games.csv"), index=False, encoding="utf-8")
print(f"{len(gdf)} games in log; sampling {N_GAMES} for play-by-play ...")

sample = gdf.sample(min(N_GAMES, len(gdf)), random_state=42)
rows = []
for i, (_, gm) in enumerate(sample.iterrows()):
    gid = gm["game_id"]
    try:
        pbp = playbyplayv3.PlayByPlayV3(game_id=gid, timeout=60).get_data_frames()[0]
    except Exception:
        time.sleep(1.0); continue
    pbp["sh"] = pd.to_numeric(pbp["scoreHome"], errors="coerce")
    pbp["sa"] = pd.to_numeric(pbp["scoreAway"], errors="coerce")
    pbp = pbp.dropna(subset=["sh", "sa"])
    for _, r in pbp.iterrows():
        sc = parse_clock(r["clock"])
        if sc is None:
            continue
        rem = sec_remaining(int(r["period"]), sc)
        rows.append((gid, rem, int(r["sh"]) - int(r["sa"]), gm["home_win"]))
    if (i + 1) % 30 == 0:
        print(f"  {i+1}/{len(sample)} games")
    time.sleep(0.5)

st = pd.DataFrame(rows, columns=["game_id", "sec_remaining", "margin", "home_win"])
st.to_csv(os.path.join(DATA, "states.csv"), index=False, encoding="utf-8")
print(f"Saved {len(st):,} game-states from {st['game_id'].nunique()} games -> {DATA}")
