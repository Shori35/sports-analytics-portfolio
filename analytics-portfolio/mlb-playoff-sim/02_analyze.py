# -*- coding: utf-8 -*-
"""
02_analyze.py — Monte Carlo of the 2025 MLB postseason.
Rebuild end-of-season Elo (from ../mlb-elo game log), seed the 12-team bracket, and simulate the
full postseason many times to estimate each team's odds of reaching each round and winning the
World Series. Outputs fig/*.png + data/results_sim.json.
"""
import os, json
from math import log
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
AL_C = "#c8102e"; NL_C = "#1d4e89"; GREY = "#9aa5b1"
START, HFA, K = 1500.0, 24.0, 4.0
N_SIM = 20000
rng = np.random.default_rng(7)


def nick(name):
    t = str(name).split(); return " ".join(t[-2:]) if t[-1] in ("Sox", "Jays") else t[-1]


# ---- rebuild final Elo from the game log ----
g = pd.read_csv(os.path.join(HERE, "..", "mlb-elo", "data", "games_2025.csv"))
elo = {t: START for t in set(g["home"]) | set(g["away"])}
for _, r in g.iterrows():
    h, a = r["home"], r["away"]
    Eh = 1 / (1 + 10 ** (-((elo[h] + HFA) - elo[a]) / 400))
    hw = r["home_score"] > r["away_score"]
    d = K * log(abs(r["home_score"] - r["away_score"]) + 1) * (int(hw) - Eh)
    elo[h] += d; elo[a] -= d
nick2elo = {nick(t): e for t, e in elo.items()}

pt = pd.read_csv(os.path.join(DATA, "playoff_teams.csv"))
pt["elo"] = pt["team"].apply(lambda n: nick2elo.get(nick(n)))
teams = {r["team"]: {"elo": r["elo"], "wins": r["wins"], "league": r["league"], "seed": r["seed"]}
         for _, r in pt.iterrows()}
by_lg = {lg: {r["seed"]: r["team"] for _, r in pt[pt["league"] == lg].iterrows()} for lg in ["AL", "NL"]}


def p_home(a, b):     # prob team a (home) beats b
    return 1 / (1 + 10 ** (-((teams[a]["elo"] + HFA) - teams[b]["elo"]) / 400))


def sim_series(a, b, need, a_home_pattern):
    """a and b play until one has `need` wins; a_home_pattern[g] True => a hosts game g."""
    wa = wb = 0; gi = 0
    while wa < need and wb < need:
        a_home = a_home_pattern[min(gi, len(a_home_pattern) - 1)]
        p = p_home(a, b) if a_home else 1 - p_home(b, a)
        if rng.random() < p:
            wa += 1
        else:
            wb += 1
        gi += 1
    return a if wa == need else b


BO3 = [True, True, True]                 # higher seed hosts all
BO5 = [True, True, False, False, True]
BO7 = [True, True, False, False, False, True, True]

rounds = ["DS", "LCS", "WS", "champ"]
count = {t: {r: 0 for r in rounds} for t in teams}

for _ in range(N_SIM):
    champs = {}
    for lg in ["AL", "NL"]:
        s = by_lg[lg]
        # Wild Card (Bo3): 3v6, 4v5 (higher seed hosts all)
        w36 = sim_series(s[3], s[6], 2, BO3)
        w45 = sim_series(s[4], s[5], 2, BO3)
        for t in (s[1], s[2], w45, w36):        # these four PLAY the Division Series
            count[t]["DS"] += 1
        # Division Series (Bo5): 1 vs w45, 2 vs w36 (higher seed home 1,2,5)
        ds1 = sim_series(s[1], w45, 3, BO5)
        ds2 = sim_series(s[2], w36, 3, BO5)
        for t in (ds1, ds2):                    # DS winners REACH the LCS
            count[t]["LCS"] += 1
        # LCS (Bo7): higher seed (lower seed number) hosts
        hi, lo = (ds1, ds2) if teams[ds1]["seed"] < teams[ds2]["seed"] else (ds2, ds1)
        champs[lg] = sim_series(hi, lo, 4, BO7)  # pennant winner reaches the WS
    # World Series (Bo7): home field to more regular-season wins (tiebreak Elo)
    a, b = champs["AL"], champs["NL"]
    for t in (a, b):
        count[t]["WS"] += 1
    hi, lo = (a, b) if (teams[a]["wins"], teams[a]["elo"]) >= (teams[b]["wins"], teams[b]["elo"]) else (b, a)
    count[sim_series(hi, lo, 4, BO7)]["champ"] += 1

res_rows = []
for t, c in count.items():
    res_rows.append({"team": t, "league": teams[t]["league"], "seed": teams[t]["seed"],
                     "elo": round(teams[t]["elo"], 0), "wins": teams[t]["wins"],
                     "reach_DS": c["DS"] / N_SIM, "reach_LCS": c["LCS"] / N_SIM,
                     "reach_WS": c["WS"] / N_SIM, "champ": c["champ"] / N_SIM})
R = pd.DataFrame(res_rows).sort_values("champ", ascending=False).reset_index(drop=True)

res = {"season": 2025, "n_sim": N_SIM,
       "odds": R[["team", "league", "seed", "elo", "wins", "reach_LCS", "reach_WS", "champ"]].round(3).to_dict("records")}
with open(os.path.join(DATA, "results_sim.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: championship odds ----
fig, ax = plt.subplots(figsize=(9.0, 7.0))
rr = R.sort_values("champ")
cols = [AL_C if l == "AL" else NL_C for l in rr["league"]]
ax.barh(range(len(rr)), rr["champ"] * 100, color=cols)
for i, (v, s, w) in enumerate(zip(rr["champ"], rr["seed"], rr["wins"])):
    ax.text(v * 100 + 0.3, i, f"{v*100:.1f}%", va="center", fontsize=8.5)
ax.set_yticks(range(len(rr))); ax.set_yticklabels([f"{t} ({l}{int(s)}, {int(w)}勝)" for t, l, s, w in zip(rr["team"], rr["league"], rr["seed"], rr["wins"])], fontsize=8.5)
ax.set_xlabel("ワールドシリーズ優勝確率（%）")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=AL_C, label="AL"), Patch(color=NL_C, label="NL")], loc="lower right", fontsize=9)
ax.set_title(f"① 2025 MLBプレーオフ Monte Carlo：優勝確率（{N_SIM:,}回シミュレーション）\n"
             "Eloレーティングと実際の組み合わせから", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_champ_odds.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: round advancement heatmap ----
H = R.set_index("team")[["reach_DS", "reach_LCS", "reach_WS", "champ"]].sort_values("champ", ascending=False)
fig, ax = plt.subplots(figsize=(8.4, 8.0))
im = ax.imshow(H.values, cmap="YlOrRd", vmin=0, vmax=1, aspect="auto")
ax.set_xticks(range(4)); ax.set_xticklabels(["DS到達", "LCS到達", "WS到達", "優勝"], fontsize=10)
ax.set_yticks(range(len(H))); ax.set_yticklabels(H.index, fontsize=8.5)
for i in range(len(H)):
    for j in range(4):
        v = H.values[i, j]
        ax.text(j, i, f"{v*100:.0f}%", ha="center", va="center", fontsize=8,
                color="white" if v > 0.5 else "black")
ax.set_title("② 各ラウンド到達確率（Monte Carlo）\n上位シードほど深く進みやすいが、確実ではない", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_advancement.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: seed vs champ odds (does the best seed win?) ----
fig, ax = plt.subplots(figsize=(8.8, 6.0))
for lg, c in [("AL", AL_C), ("NL", NL_C)]:
    sub = R[R["league"] == lg]
    ax.scatter(sub["elo"], sub["champ"] * 100, s=90, color=c, alpha=0.8, edgecolor="white", label=lg)
    for _, r in sub.iterrows():
        ax.annotate(f"{r['team']}", (r["elo"], r["champ"] * 100), fontsize=8, xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("最終Eloレーティング（地力）"); ax.set_ylabel("優勝確率（%）")
ax.legend(fontsize=9)
ax.set_title("③ 地力(Elo) と 優勝確率 ―― 強いほど有利だが、\n短期決戦ゆえ最強でも優勝確率は限定的（不確実性）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_elo_vs_champ.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"sims {N_SIM} | teams {len(R)}")
print("Top champ odds:", [(r["team"], round(r["champ"] * 100, 1)) for r in res["odds"][:5]])
print("Charts + results_sim.json written.")
