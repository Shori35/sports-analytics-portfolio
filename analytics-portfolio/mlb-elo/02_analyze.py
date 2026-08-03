# -*- coding: utf-8 -*-
"""
02_analyze.py — MLB Elo power ratings (2025), built game-by-game.
Start every team at 1500 and update after each game (logistic expectation + home-field edge +
margin-of-victory multiplier). We track each team's rating trajectory, rank final strength, and
VALIDATE the system: does the pre-game Elo favorite win more than the home team or a coin flip?
Outputs fig/*.png + data/results_elo.json.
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
NAVY = "#0a2342"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"
START, HFA, K = 1500.0, 24.0, 4.0


def short(t):
    toks = t.split()
    return " ".join(toks[-2:]) if toks[-1] in ("Sox", "Jays") else toks[-1]


g = pd.read_csv(os.path.join(DATA, "games_2025.csv"))
teams = sorted(set(g["home"]) | set(g["away"]))
elo = {t: START for t in teams}
wins = {t: 0 for t in teams}; losses = {t: 0 for t in teams}
hist = {t: [] for t in teams}
correct_elo = correct_home = 0; brier = 0.0; n = 0

for _, r in g.iterrows():
    h, a = r["home"], r["away"]; hs, as_ = r["home_score"], r["away_score"]
    Eh = 1.0 / (1.0 + 10 ** (-((elo[h] + HFA) - elo[a]) / 400.0))
    home_win = hs > as_
    # validation (pre-game)
    fav_home = (elo[h] + HFA) >= elo[a]
    correct_elo += int(fav_home == home_win)
    correct_home += int(home_win)
    brier += (Eh - int(home_win)) ** 2; n += 1
    # update
    margin = abs(hs - as_)
    mult = log(margin + 1)
    delta = K * mult * (int(home_win) - Eh)
    elo[h] += delta; elo[a] -= delta
    (wins if home_win else losses)[h] += 1
    (losses if home_win else wins)[a] += 1
    hist[h].append((r["date"], elo[h])); hist[a].append((r["date"], elo[a]))

final = pd.DataFrame({"team": teams, "elo": [elo[t] for t in teams],
                      "W": [wins[t] for t in teams], "L": [losses[t] for t in teams]})
final["win_pct"] = final["W"] / (final["W"] + final["L"])
final = final.sort_values("elo", ascending=False).reset_index(drop=True)

acc_elo = correct_elo / n; acc_home = correct_home / n; brier /= n
r_elo_wins = float(np.corrcoef(final["elo"], final["win_pct"])[0, 1])

res = {
    "season": 2025, "n_games": int(n), "hfa": HFA, "k": K,
    "elo_acc": round(acc_elo, 3), "home_acc": round(acc_home, 3), "brier": round(brier, 3),
    "corr_elo_winpct": round(r_elo_wins, 3),
    "top": final.head(6)[["team", "elo", "W", "L"]].round(0).to_dict("records"),
    "bottom": final.tail(5)[["team", "elo", "W", "L"]].round(0).to_dict("records"),
}
with open(os.path.join(DATA, "results_elo.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: Elo trajectories for notable teams ----
notable = list(final.head(3)["team"]) + list(final.tail(2)["team"])
fig, ax = plt.subplots(figsize=(10.4, 6.2))
colors = [RED, NAVY, GREEN, GOLD, GREY]
for t, c in zip(notable, colors):
    hh = pd.DataFrame(hist[t], columns=["date", "elo"]); hh["date"] = pd.to_datetime(hh["date"])
    ax.plot(hh["date"], hh["elo"], color=c, lw=2, label=f"{short(t)} ({elo[t]:.0f})")
ax.axhline(START, color=GREY, lw=1, ls="--")
ax.set_ylabel("Eloレーティング"); ax.set_xlabel("2025シーズン")
ax.legend(fontsize=9, loc="best")
ax.set_title("① Eloレーティングの推移（注目5球団, 2025）\n"
             "全球団1500スタート ―― 強い球団は上昇、弱い球団は下降", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_trajectories.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: final Elo ranking ----
ff = final.sort_values("elo")
fig, ax = plt.subplots(figsize=(8.4, 8.4))
cols = [GREEN if e >= START else RED for e in ff["elo"]]
ax.barh(range(len(ff)), ff["elo"] - START, left=START, color=cols)
for i, (e, w, l) in enumerate(zip(ff["elo"], ff["W"], ff["L"])):
    ax.text(e + (3 if e >= START else -3), i, f"{e:.0f} ({int(w)}-{int(l)})", va="center",
            ha="left" if e >= START else "right", fontsize=7.6)
ax.axvline(START, color="#333", lw=1)
ax.set_yticks(range(len(ff))); ax.set_yticklabels([short(t) for t in ff["team"]], fontsize=8)
ax.set_xlabel("最終Eloレーティング（1500=平均）")
ax.set_xlim(ff["elo"].min() - 40, ff["elo"].max() + 45)
ax.set_title("② 最終Elo パワーランキング（2025）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_ranking.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: predictive accuracy vs baselines ----
fig, ax = plt.subplots(figsize=(8.0, 5.0))
labs = ["コイン投げ\n(50%)", "ホーム有利\nベースライン", "Elo予想"]
vals = [0.5, acc_home, acc_elo]
ax.bar(labs, vals, color=[GREY, GOLD, GREEN])
for i, v in enumerate(vals):
    ax.text(i, v + 0.006, f"{v*100:.1f}%", ha="center", fontsize=11, fontweight="bold")
ax.set_ylim(0.45, max(vals) * 1.12); ax.set_ylabel("試合結果の的中率")
ax.set_title(f"③ Eloの予測精度（{n:,}試合, 事前予想）\n"
             f"Eloはホーム有利ベースラインを上回る（Brier={brier:.3f}）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_accuracy.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: final Elo vs actual win% ----
fig, ax = plt.subplots(figsize=(8.4, 6.4))
ax.scatter(final["elo"], final["win_pct"], s=55, color=NAVY, alpha=0.75, edgecolor="white", lw=0.5)
for _, r in pd.concat([final.head(3), final.tail(3)]).iterrows():
    ax.annotate(short(r["team"]), (r["elo"], r["win_pct"]), fontsize=8, xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("最終Eloレーティング"); ax.set_ylabel("実際の勝率")
ax.set_title(f"④ 最終Elo vs 実際の勝率（相関 r={r_elo_wins:.2f}）\n"
             "Eloは勝率をよく捉える（構築の妥当性チェック）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_elo_vs_wins.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"games {n} | Elo acc {acc_elo*100:.1f}% vs home {acc_home*100:.1f}% | Brier {brier:.3f} | r(elo,win%)={r_elo_wins:.2f}")
print("Top:", [(short(r["team"]), int(r["elo"])) for r in res["top"][:3]])
print("Bottom:", [(short(r["team"]), int(r["elo"])) for r in res["bottom"][-3:]])
print("Charts + results_elo.json written.")
