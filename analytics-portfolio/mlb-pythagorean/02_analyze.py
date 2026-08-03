# -*- coding: utf-8 -*-
"""
02_analyze.py — Pythagorean expectation: how much of a team's record is luck? (MLB 2025)
Expected win% = RS^k / (RS^k + RA^k). The gap between actual and expected wins is the luck
component (one-run-game variance, bullpen timing, clutch/anti-clutch). We use k=1.83 and also
report the fitted exponent, then rank over- and under-performers.
Outputs fig/*.png + data/results_pyth.json.
"""
import os, json
import numpy as np
import pandas as pd
from scipy import stats, optimize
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
K = 1.83   # standard Pythagorean exponent

d = pd.read_csv(os.path.join(DATA, "teams_2025.csv"))
d["G"] = d["W"] + d["L"]
d["win_pct"] = d["W"] / d["G"]
d["run_diff"] = d["RS"] - d["RA"]
d["pyth_pct"] = d["RS"] ** K / (d["RS"] ** K + d["RA"] ** K)
d["exp_W"] = (d["pyth_pct"] * d["G"]).round(1)
d["luck_W"] = (d["W"] - d["exp_W"]).round(1)   # + => won more than expected (lucky)

# fitted exponent that best matches actual win% (least squares)
def sse(k):
    p = d["RS"] ** k / (d["RS"] ** k + d["RA"] ** k)
    return float(((p - d["win_pct"]) ** 2).sum())
k_fit = float(optimize.minimize_scalar(sse, bounds=(1.0, 3.0), method="bounded").x)

# correlation of run differential and wins
r_rd = float(np.corrcoef(d["run_diff"], d["W"])[0, 1])
mae = float((d["W"] - d["exp_W"]).abs().mean())

d = d.sort_values("luck_W", ascending=False).reset_index(drop=True)
res = {
    "season": 2025, "k": K, "k_fitted": round(k_fit, 3),
    "corr_rundiff_wins": round(r_rd, 3), "pyth_mae_wins": round(mae, 2),
    "luckiest": d.head(5)[["team", "W", "exp_W", "luck_W", "run_diff"]].to_dict("records"),
    "unluckiest": d.tail(5)[["team", "W", "exp_W", "luck_W", "run_diff"]].to_dict("records"),
}
with open(os.path.join(DATA, "results_pyth.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def short(t):
    toks = t.split()
    return " ".join(toks[-2:]) if toks[-1] in ("Sox", "Jays") else toks[-1]


# ---- fig1: actual vs Pythagorean win% ----
fig, ax = plt.subplots(figsize=(8.6, 7.6))
lo, hi = 0.30, 0.70
ax.plot([lo, hi], [lo, hi], color=GREY, lw=1.6, ls="--", label="運ゼロ（対角線）")
for _, r in d.iterrows():
    c = GREEN if r["luck_W"] > 3 else RED if r["luck_W"] < -3 else NAVY
    ax.scatter(r["pyth_pct"], r["win_pct"], s=60, color=c, alpha=0.75, edgecolor="white", lw=0.5, zorder=3)
    if abs(r["luck_W"]) >= 4:
        ax.annotate(f"{short(r['team'])} ({r['luck_W']:+.0f})", (r["pyth_pct"], r["win_pct"]),
                    fontsize=8, xytext=(4, 3), textcoords="offset points",
                    color=GREEN if r["luck_W"] > 0 else RED)
ax.text(lo + 0.01, hi - 0.02, "対角線より上＝\n得失点以上に勝った（幸運）", fontsize=8.5, color="#1f7a6f", va="top")
ax.text(hi - 0.01, lo + 0.03, "対角線より下＝\n得失点ほど勝てず（不運）", fontsize=8.5, color=RED, ha="right")
ax.set_xlabel(f"ピタゴラス期待勝率（RS^{K}/(RS^{K}+RA^{K})）"); ax.set_ylabel("実際の勝率")
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
ax.set_title(f"① 実際 vs 期待の勝率（MLB {res['season']}, {len(d)}球団）\n"
             f"得失点差↔勝利 相関 r={r_rd:.2f} ―― 大半は得失点で説明できる", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_actual_vs_pyth.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: luck ranking (actual - expected wins) ----
dd = d.sort_values("luck_W")
fig, ax = plt.subplots(figsize=(8.6, 8.4))
cols = [GREEN if v > 0 else RED for v in dd["luck_W"]]
ax.barh(range(len(dd)), dd["luck_W"], color=cols)
for i, (v, w, e) in enumerate(zip(dd["luck_W"], dd["W"], dd["exp_W"])):
    off = 0.15 if v >= 0 else -0.15
    ax.text(v + off, i, f"{v:+.1f} ({w}勝 vs 期待{e:.0f})", va="center",
            ha="left" if v >= 0 else "right", fontsize=7.4)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(dd))); ax.set_yticklabels([short(t) for t in dd["team"]], fontsize=8)
ax.set_xlabel("運（実勝 − 期待勝）")
mx = max(abs(dd["luck_W"].min()), abs(dd["luck_W"].max()))
ax.set_xlim(-mx * 1.7, mx * 1.7)
ax.set_title(f"② 幸運 vs 不運の球団（{res['season']}）\n"
             "緑=得失点以上に勝った（続きにくい）／赤=不運（反発余地）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_luck_ranking.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: run differential vs wins with fit ----
fig, ax = plt.subplots(figsize=(9.0, 6.0))
lr = stats.linregress(d["run_diff"], d["W"])
xs = np.linspace(d["run_diff"].min() - 20, d["run_diff"].max() + 20, 50)
ax.plot(xs, lr.intercept + lr.slope * xs, color=GREY, lw=2, ls="--",
        label=f"回帰: 勝={lr.slope:.3f}·得失点+{lr.intercept:.0f} (R²={lr.rvalue**2:.2f})")
for _, r in d.iterrows():
    c = GREEN if r["luck_W"] > 3 else RED if r["luck_W"] < -3 else NAVY
    ax.scatter(r["run_diff"], r["W"], s=55, color=c, alpha=0.75, edgecolor="white", lw=0.5, zorder=3)
ax.axvline(0, color=GREY, lw=0.8); ax.axhline(81, color=GREY, lw=0.8)
ax.set_xlabel("得失点差（RS − RA）"); ax.set_ylabel("勝利数")
ax.legend(fontsize=9, loc="upper left")
ax.set_title("③ 得失点差 → 勝利数（約10点差 ≈ 1勝）\n"
             "回帰線から大きく外れる球団が『運』の球団", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_rundiff_wins.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"teams {len(d)} | k={K} k_fit={k_fit:.2f} | corr(runDiff,W)={r_rd:.2f} | Pyth MAE={mae:.2f} wins")
print("Luckiest:", [(short(r["team"]), r["luck_W"]) for r in res["luckiest"][:3]])
print("Unluckiest:", [(short(r["team"]), r["luck_W"]) for r in res["unluckiest"][-3:]])
print("Charts + results_pyth.json written.")
