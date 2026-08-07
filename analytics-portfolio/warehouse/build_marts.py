# -*- coding: utf-8 -*-
"""
build_marts.py — assemble tidy, analysis-ready "data marts" from the portfolio's outputs.
These clean CSVs are the single source consumed by BOTH the SQL layer (PostgreSQL) and the
Tableau extract, so the warehouse, database, and dashboards never drift apart. (ETL step.)

Outputs warehouse/marts/*.csv
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))          # analytics-portfolio/
MARTS = os.path.join(HERE, "marts"); os.makedirs(MARTS, exist_ok=True)


def p(*a):
    return os.path.join(ROOT, *a)


def firstlast(s):
    s = str(s)
    return f"{s.split(',')[1].strip()} {s.split(',')[0].strip()}" if "," in s else s


def save(df, name):
    df.to_csv(os.path.join(MARTS, name + ".csv"), index=False, encoding="utf-8")
    print(f"  {name:26s} {len(df):5d} rows x {df.shape[1]} cols")


# ---------------- dim_analyses: portfolio catalog ----------------
catalog = [
    ("baseball", "xwOBA luck/regression", "multi-season regression-to-mean + bootstrap CI", "Statcast/pybaseball"),
    ("baseball", "Bat tracking 2026", "swing speed vs power/contact", "Baseball Savant"),
    ("baseball", "Pitcher ERA vs xERA", "multi-season regression-to-mean (~98%) + bootstrap CI", "Baseball Savant"),
    ("baseball", "Pitch arsenal", "whiff/stuff by pitch type", "Baseball Savant"),
    ("baseball", "Plate discipline", "chase & contact", "Statcast"),
    ("baseball", "Fielding OAA", "outs above average (defense)", "Baseball Savant"),
    ("baseball", "wOBA forecast [SIGNATURE]", "walk-forward CV, PA-weighted, aging, pred-interval", "Statcast/pybaseball"),
    ("basketball", "eFG shot quality", "expected vs actual eFG, multi-season persistence + CI", "nba_api"),
    ("basketball", "Lakers on/off", "lineup efficiency splits", "nba_api"),
    ("basketball", "Lakers shot profile", "zone offense/defense", "nba_api"),
    ("basketball", "Alperen Sengun deep-dive", "percentiles+bootstrap CI, kNN comps, on/off", "nba_api"),
    ("basketball", "Player archetypes", "k-means + PCA + silhouette/bootstrap-stability validity", "nba_api/sklearn"),
    ("basketball", "Shot selection & 3P", "league shot mix trend", "nba_api"),
    ("basketball", "NBA vs EuroLeague", "style comparison", "nba_api/euroleague"),
    ("basketball", "Kyoto Hannaryz (B.League)", "team efficiency", "RealGM"),
    ("basketball", "Clutch reputation vs reality", "clutch volume x efficiency", "nba_api"),
    ("basketball", "Aging curves", "delta method + cluster-bootstrap peak-age CI", "nba_api"),
    ("football", "WC2022 xG finishing", "G-xG skill vs luck, Monte Carlo significance", "StatsBomb"),
    ("football", "WC2026 chance creation", "creation x finishing + bootstrap CI on rank corr", "FBref"),
    ("football", "EURO2024 goals", "goal structure", "StatsBomb"),
    ("football", "Galatasaray 2025-26", "SL vs UCL (bootstrap CI + permutation) + Osimhen on/off", "FBref"),
    ("football", "EURO2024 chance creation xA", "expected assists", "StatsBomb"),
    ("football", "Spain passing network", "ball circulation", "StatsBomb"),
    ("football", "Baris Alper Yilmaz deep-dive", "career trajectory, assist net", "FBref"),
    ("football", "EURO2024 xT", "expected threat (Markov) + validation + bootstrap CI", "StatsBomb"),
    ("football", "EURO2024 goalkeeper", "goals prevented (GSAA) + Monte Carlo significance", "StatsBomb"),
    ("football", "Osimhen impact [SIGNATURE]", "minute-level rate, opponent-adj Poisson, FDR, placebo", "FBref + Wikipedia"),
    ("football", "Penalty placement", "spatial + Wilson CI / logistic / chi-square significance", "StatsBomb"),
    ("nfl", "QB EPA/CPOE", "value x accuracy + bootstrap CI + split-half reliability", "nflverse"),
    ("nfl", "4th-down decisions", "EPA decision analysis + bootstrap CI / Welch + Wilson", "nflverse"),
    ("baseball", "Pitch-type prediction", "Random Forest classification", "Statcast"),
    ("baseball", "Pythagorean wins", "luck vs skill (run differential)", "MLB Stats API"),
    ("basketball", "Hot hand test", "permutation hypothesis test", "nba_api"),
    ("basketball", "Player similarity engine", "kNN + PCA comps", "nba_api"),
    ("basketball", "Shot-clock usage index", "shot-clock split index (team+star)", "nba_api"),
    ("basketball", "Lineup optimization", "5-man net rating + usage", "nba_api"),
    ("basketball", "Win probability model", "logistic WP + calibration + Brier skill + bootstrap CI", "nba_api"),
    ("basketball", "EuroLeague efficiency", "Four Factors, off/def rating + standardized regression", "EuroLeague API"),
    ("baseball", "Elo power ratings", "Elo + calibration + Brier skill score + bootstrap CI", "MLB Stats API"),
    ("baseball", "Pitch-clock effect", "2023 natural experiment + Welch t / bootstrap CI", "MLB Stats API"),
    ("baseball", "Playoff Monte Carlo", "postseason simulation from Elo", "MLB Stats API"),
    ("baseball", "True-talent (empirical Bayes)", "Beta-binomial shrinkage", "MLB Stats API"),
    ("baseball", "League trends forecast", "ARIMA time-series forecast", "MLB Stats API"),
    ("nfl", "Receiver value (air vs YAC)", "aDOT / YAC / EPA-per-target", "nflverse"),
    ("basketball", "EuroLeague player value", "PIR / per-40 / efficiency", "EuroLeague API"),
    ("basketball", "NBA hustle index", "z-scored intangibles composite", "nba_api"),
    ("basketball", "B.League efficiency", "league-wide off/def rating", "RealGM"),
    ("football", "CL ball-in-play", "effective playing time / continuity", "StatsBomb"),
    ("baseball", "NPB team efficiency", "Pythagorean (Japan)", "npb.jp"),
    ("baseball", "NPB league style", "small-ball, NPB vs MLB", "npb.jp + MLB API"),
]
dim = pd.DataFrame(catalog, columns=["sport", "analysis", "technique", "data_source"])
dim.insert(0, "analysis_id", range(1, len(dim) + 1))
dim["is_signature"] = dim["analysis"].str.contains("SIGNATURE").astype(int)
save(dim, "dim_analyses")

# ---------------- mlb_hitter_seasons ----------------
h = pd.read_csv(p("mlb-woba-forecast", "data", "hitter_seasons.csv"))
h["player"] = h["last_name, first_name"].apply(firstlast)
h = h.rename(columns={"est_woba": "xwoba", "est_woba_minus_woba_diff": "woba_minus_xwoba",
                      "est_slg": "xslg", "est_ba": "xba", "brl_percent": "barrel_pct",
                      "ev95percent": "hardhit_pct", "avg_hit_speed": "avg_ev",
                      "anglesweetspotpercent": "sweetspot_pct"})
hcols = ["player_id", "player", "year", "pa", "ba", "woba", "xwoba", "woba_minus_xwoba",
         "xslg", "barrel_pct", "avg_ev", "hardhit_pct", "sweetspot_pct"]
save(h[[c for c in hcols if c in h.columns]].round(4), "mlb_hitter_seasons")

# ---------------- nba_player_seasons ----------------
n = pd.read_csv(p("nba-aging-curves", "data", "player_seasons.csv"))
n = n.rename(columns={"PLAYER_ID": "player_id", "PLAYER_NAME": "player", "AGE": "age",
                      "GP": "gp", "MIN": "min", "PTS": "pts", "REB": "reb", "AST": "ast",
                      "STL": "stl", "BLK": "blk", "TOV": "tov", "FGA": "fga", "FTA": "fta",
                      "FG3M": "fg3m", "SEASON": "season"})
n = n[n["min"] >= 200].copy()
n["pts36"] = (n["pts"] / n["min"] * 36).round(2)
n["ts_pct"] = (n["pts"] / (2 * (n["fga"] + 0.44 * n["fta"])) * 100).round(1)
ncols = ["player_id", "player", "season", "age", "gp", "min", "pts", "reb", "ast", "stl",
         "blk", "tov", "pts36", "ts_pct"]
save(n[ncols], "nba_player_seasons")

# ---------------- nfl_qb_2025 ----------------
d = pd.read_csv(p("nfl-qb-epa", "data", "nfl_2025_dropbacks.csv"))
team = d.groupby("passer_player_id")["posteam"].agg(lambda s: s.value_counts().index[0])
q = d.groupby("passer_player_id").agg(
    player=("passer_player_name", "first"), dropbacks=("epa", "size"),
    epa_per_db=("epa", "mean"), cpoe=("cpoe", "mean"), success_rate=("success", "mean"),
    pass_td=("pass_touchdown", "sum"), interception=("interception", "sum"),
    sacks=("sack", "sum")).join(team.rename("team")).reset_index()
q = q[q["dropbacks"] >= 200].rename(columns={"passer_player_id": "player_id"})
q[["epa_per_db", "cpoe", "success_rate"]] = q[["epa_per_db", "cpoe", "success_rate"]].round(4)
save(q, "nfl_qb_2025")

# ---------------- mlb_fielding_oaa ----------------
f = pd.read_csv(p("mlb-fielding-oaa", "data", "oaa_2026.csv"))
f["player"] = f["last_name, first_name"].apply(firstlast)
f = f.rename(columns={"primary_pos_formatted": "position", "display_team_name": "team",
                      "outs_above_average": "oaa", "fielding_runs_prevented": "runs_prevented"})
for c in ["actual_success_rate_formatted", "adj_estimated_success_rate_formatted"]:
    f[c.replace("_formatted", "")] = pd.to_numeric(f[c].astype(str).str.replace("%", ""), errors="coerce")
fcols = ["player_id", "player", "team", "position", "oaa", "runs_prevented",
         "actual_success_rate", "adj_estimated_success_rate"]
save(f[fcols], "mlb_fielding_oaa")

# ---------------- nba_clutch ----------------
c = pd.read_csv(p("nba-clutch", "data", "clutch_totals.csv"))
o = pd.read_csv(p("nba-clutch", "data", "overall_totals.csv"))
def ts(pts, fga, fta):
    den = 2 * (fga + 0.44 * fta); return np.where(den > 0, pts / den, np.nan)
c["clutch_ts"] = ts(c["PTS"], c["FGA"], c["FTA"])
o["overall_ts"] = ts(o["PTS"], o["FGA"], o["FTA"])
cc = c.merge(o[["PLAYER_ID", "overall_ts"]], on="PLAYER_ID", how="left")
cc = cc.rename(columns={"PLAYER_ID": "player_id", "PLAYER_NAME": "player",
                        "TEAM_ABBREVIATION": "team", "GP": "clutch_gp", "MIN": "clutch_min",
                        "PTS": "clutch_pts", "FGA": "clutch_fga"})
cc = cc[cc["clutch_fga"] >= 20].copy()
cc["ts_delta"] = (cc["clutch_ts"] - cc["overall_ts"]).round(4)
cc[["clutch_ts", "overall_ts"]] = cc[["clutch_ts", "overall_ts"]].round(4)
cc["clutch_min"] = cc["clutch_min"].round(1)
save(cc[["player_id", "player", "team", "clutch_gp", "clutch_min", "clutch_pts",
         "clutch_fga", "clutch_ts", "overall_ts", "ts_delta"]], "nba_clutch")

print("\nData marts built ->", MARTS)
