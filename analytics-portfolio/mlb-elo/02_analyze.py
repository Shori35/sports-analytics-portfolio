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
preds = []; outs = []; ce_flags = []; ch_flags = []   # per-game pre-game prob, outcome, correct flags

for _, r in g.iterrows():
    h, a = r["home"], r["away"]; hs, as_ = r["home_score"], r["away_score"]
    Eh = 1.0 / (1.0 + 10 ** (-((elo[h] + HFA) - elo[a]) / 400.0))
    home_win = hs > as_
    # validation (pre-game = online / prequential: each prediction uses only prior games)
    fav_home = (elo[h] + HFA) >= elo[a]
    correct_elo += int(fav_home == home_win)
    correct_home += int(home_win)
    brier += (Eh - int(home_win)) ** 2; n += 1
    preds.append(Eh); outs.append(int(home_win))
    ce_flags.append(int(fav_home == home_win)); ch_flags.append(int(home_win))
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

# ---- (v2) proper scoring + calibration + bootstrap CI ----
preds = np.array(preds); outs = np.array(outs); ce = np.array(ce_flags); ch = np.array(ch_flags)
pbar = outs.mean()                                   # base rate (home-win %)
brier_base = float(np.mean((pbar - outs) ** 2))      # always-predict-base-rate Brier
bss = 1 - brier / brier_base                         # Brier Skill Score (>0 beats base rate)
eps = 1e-12
logloss = float(-np.mean(outs * np.log(np.clip(preds, eps, 1)) + (1 - outs) * np.log(np.clip(1 - preds, eps, 1))))
logloss_base = float(-np.mean(outs * np.log(pbar) + (1 - outs) * np.log(1 - pbar)))
# calibration: decile (quantile) bins of predicted prob
qb = np.quantile(preds, np.linspace(0, 1, 11))
cal = []
for i in range(10):
    m = (preds >= qb[i]) & (preds <= qb[i + 1] if i == 9 else preds < qb[i + 1])
    if m.sum() > 0:
        cal.append({"pred": round(float(preds[m].mean()), 3), "obs": round(float(outs[m].mean()), 3), "n": int(m.sum())})
# bootstrap 95% CI on Elo accuracy and on the edge over the home baseline
rng = np.random.default_rng(42); B = 10000
bs_acc = np.empty(B); bs_edge = np.empty(B)
for b in range(B):
    s = rng.integers(0, n, n); bs_acc[b] = ce[s].mean(); bs_edge[b] = ce[s].mean() - ch[s].mean()
acc_ci = [round(float(np.percentile(bs_acc, 2.5)), 3), round(float(np.percentile(bs_acc, 97.5)), 3)]
edge = float(ce.mean() - ch.mean())
edge_ci = [round(float(np.percentile(bs_edge, 2.5)), 3), round(float(np.percentile(bs_edge, 97.5)), 3)]
p_edge = float(np.mean(bs_edge <= 0))                # one-sided: Elo beats home baseline

res = {
    "season": 2025, "n_games": int(n), "hfa": HFA, "k": K,
    "elo_acc": round(acc_elo, 3), "home_acc": round(acc_home, 3), "brier": round(brier, 3),
    "corr_elo_winpct": round(r_elo_wins, 3),
    "base_rate": round(float(pbar), 3), "brier_base": round(brier_base, 3), "bss": round(bss, 3),
    "logloss": round(logloss, 3), "logloss_base": round(logloss_base, 3),
    "elo_acc_ci": acc_ci, "edge": round(edge, 3), "edge_ci": edge_ci, "edge_p": round(p_edge, 4),
    "calibration": cal,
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

# ---- fig3: predictive accuracy vs baselines (with bootstrap CI on Elo) ----
fig, ax = plt.subplots(figsize=(8.0, 5.0))
labs = ["コイン投げ\n(50%)", "ホーム有利\nベースライン", "Elo予想"]
vals = [0.5, acc_home, acc_elo]
err = [[0, 0, acc_elo - acc_ci[0]], [0, 0, acc_ci[1] - acc_elo]]
ax.bar(labs, vals, color=[GREY, GOLD, GREEN], yerr=err, capsize=5, error_kw=dict(ecolor="#333", lw=1.2))
for i, v in enumerate(vals):
    ax.text(i, v + 0.006, f"{v*100:.1f}%", ha="center", fontsize=11, fontweight="bold")
ax.set_ylim(0.45, max(vals) * 1.14); ax.set_ylabel("試合結果の的中率")
edge_txt = "有意" if p_edge < 0.05 else "有意でない"
ax.set_title(f"③ Eloの予測精度（{n:,}試合, 事前予想＋ブートストラップ95%CI）\n"
             f"ホーム比の上乗せ {edge*100:+.1f}pt [{edge_ci[0]*100:+.1f}, {edge_ci[1]*100:+.1f}] "
             f"（p={p_edge:.3f}, {edge_txt}）／ Brier Skill Score={bss:.3f}", fontsize=10.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_accuracy.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig5 (NEW): calibration reliability diagram ----
cpred = [c["pred"] for c in cal]; cobs = [c["obs"] for c in cal]; cn = [c["n"] for c in cal]
fig, ax = plt.subplots(figsize=(7.2, 7.0))
ax.plot([0, 1], [0, 1], color=GREY, lw=1.6, ls="--", label="完全な較正（対角線）")
ax.scatter(cpred, cobs, s=[max(30, x * 1.3) for x in cn], color=NAVY, alpha=0.8, edgecolor="white", zorder=3)
ax.plot(cpred, cobs, color=NAVY, lw=1.2, alpha=0.6)
lo = min(min(cpred), min(cobs)) - 0.05; hi = max(max(cpred), max(cobs)) + 0.05
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
ax.set_xlabel("予測されたホーム勝率（十分位ビン）"); ax.set_ylabel("実際のホーム勝率")
ax.legend(fontsize=9, loc="upper left")
ax.set_title(f"⑤ 較正（キャリブレーション）：予測確率は当たっているか\n"
             f"点が対角線上＝よく較正されている（Brier {brier:.3f} < ベースライン {brier_base:.3f}, BSS={bss:+.3f}）", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_calibration.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: final Elo vs actual win% ----
fig, ax = plt.subplots(figsize=(8.4, 6.4))
ax.scatter(final["elo"], final["win_pct"], s=55, color=NAVY, alpha=0.75, edgecolor="white", lw=0.5)
for _, r in pd.concat([final.head(3), final.tail(3)]).iterrows():
    ax.annotate(short(r["team"]), (r["elo"], r["win_pct"]), fontsize=8, xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("最終Eloレーティング"); ax.set_ylabel("実際の勝率")
ax.set_title(f"④ 最終Elo vs 実際の勝率（相関 r={r_elo_wins:.2f}）\n"
             "Eloは勝率をよく捉える（構築の妥当性チェック）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_elo_vs_wins.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"games {n} | Elo acc {acc_elo*100:.1f}% [{acc_ci[0]*100:.1f},{acc_ci[1]*100:.1f}] vs home {acc_home*100:.1f}% | edge {edge*100:+.1f}pt p={p_edge:.3f}")
print(f"  Brier {brier:.3f} (base {brier_base:.3f}, BSS {bss:+.3f}) | logloss {logloss:.3f} (base {logloss_base:.3f}) | r(elo,win%)={r_elo_wins:.2f}")
print("Top:", [(short(r["team"]), int(r["elo"])) for r in res["top"][:3]])
print("Bottom:", [(short(r["team"]), int(r["elo"])) for r in res["bottom"][-3:]])
print("Charts + results_elo.json written.")
