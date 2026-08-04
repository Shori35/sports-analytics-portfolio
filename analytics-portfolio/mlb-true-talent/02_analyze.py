# -*- coding: utf-8 -*-
"""
02_analyze.py — empirical-Bayes "true talent" batting average (MLB 2025).
Fit a Beta prior to the league's batting-average distribution, then shrink each hitter toward it:
posterior mean = (H + alpha) / (AB + alpha + beta). Low-AB hitters get pulled hard toward league
average (their .400 or .100 is mostly noise); regulars barely move. Includes credible intervals.
Outputs fig/*.png + data/results_tt.json.
"""
import os, json
import numpy as np
import pandas as pd
from scipy import stats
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

d = pd.read_csv(os.path.join(DATA, "hitters_2025.csv"))
d["avg"] = d["H"] / d["AB"]

# --- fit Beta prior via method of moments on regulars (AB>=300) ---
reg = d[d["AB"] >= 300]
m = reg["avg"].mean(); v = reg["avg"].var()
common = m * (1 - m) / v - 1
alpha = m * common; beta = (1 - m) * common
prior_mean = alpha / (alpha + beta)
K = alpha + beta   # "strength" of prior in AB units

# --- shrink everyone ---
d["shrunk"] = (d["H"] + alpha) / (d["AB"] + alpha + beta)
d["ci_lo"] = stats.beta.ppf(0.05, d["H"] + alpha, d["AB"] - d["H"] + beta)
d["ci_hi"] = stats.beta.ppf(0.95, d["H"] + alpha, d["AB"] - d["H"] + beta)
d["shift"] = d["shrunk"] - d["avg"]

qual = d[d["AB"] >= 100].copy()
tt = qual.sort_values("shrunk", ascending=False)
raw_lead = d[d["AB"] >= 20].sort_values("avg", ascending=False)
# small-sample illusions: both hottest and coldest low-AB hitters (arrows point both ways to mean)
low = d[(d["AB"] >= 15) & (d["AB"] < 100)]
illusions = pd.concat([low.nlargest(4, "avg"), low.nsmallest(4, "avg")]).drop_duplicates("player").sort_values("avg")

res = {
    "season": 2025, "n": int(len(d)), "prior_mean": round(float(prior_mean), 3),
    "alpha": round(float(alpha), 1), "beta": round(float(beta), 1), "K_ab": round(float(K), 0),
    "true_talent_top": tt.head(10)[["player", "H", "AB", "avg", "shrunk", "ci_lo", "ci_hi"]].round(3).to_dict("records"),
    "raw_leaders": raw_lead.head(6)[["player", "H", "AB", "avg", "shrunk"]].round(3).to_dict("records"),
    "biggest_illusions": illusions.head(6)[["player", "H", "AB", "avg", "shrunk", "shift"]].round(3).to_dict("records"),
}
with open(os.path.join(DATA, "results_tt.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def last(n):
    return str(n).split(" ")[-1]


# ---- fig1: shrinkage funnel (raw vs shrunk by AB) ----
fig, ax = plt.subplots(figsize=(9.8, 6.4))
ax.scatter(d["AB"], d["avg"], s=16, color=GREY, alpha=0.5, label="生の打率 (raw)")
ax.scatter(d["AB"], d["shrunk"], s=16, color=NAVY, alpha=0.7, label="縮小後 (empirical Bayes)")
ax.axhline(prior_mean, color=RED, lw=1.6, ls="--", label=f"リーグ事前平均 {prior_mean:.3f}")
ax.set_xscale("log")
ax.set_xlabel("打数 AB（対数軸）"); ax.set_ylabel("打率")
ax.set_ylim(0, 0.75)
ax.legend(fontsize=9, loc="upper right")
ax.set_title("① 縮小(shrinkage)の効果：少打数ほど平均へ引き寄せる\n"
             "生の打率は少打数で極端に散るが、縮小後は妥当な範囲に収まる", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_funnel.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: biggest small-sample illusions (raw -> shrunk arrows) ----
il = illusions.head(8).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.4, 6.2))
for i, (_, r) in enumerate(il.iterrows()):
    ax.annotate("", xy=(r["shrunk"], i), xytext=(r["avg"], i),
                arrowprops=dict(arrowstyle="->", color=RED if r["shift"] < 0 else GREEN, lw=1.8))
    ax.plot(r["avg"], i, "o", color=GREY, ms=7)
    ax.plot(r["shrunk"], i, "o", color=NAVY, ms=7)
ax.axvline(prior_mean, color=RED, lw=1.2, ls="--")
ax.set_yticks(range(len(il))); ax.set_yticklabels([f"{last(r['player'])} ({int(r['H'])}/{int(r['AB'])})" for _, r in il.iterrows()], fontsize=8.5)
ax.set_xlabel("打率：生（灰）→ 縮小後（紺）")
ax.set_title("② 小標本の錯覚：少打数の極端な打率は大きく補正される\n"
             "灰=生の打率、紺=真の実力推定（矢印＝縮小の向き）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_illusions.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: true-talent leaderboard with credible intervals ----
top = tt.head(12).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.4, 6.8))
for i, (_, r) in enumerate(top.iterrows()):
    ax.plot([r["ci_lo"], r["ci_hi"]], [i, i], color=NAVY, lw=2.4, solid_capstyle="round")
    ax.plot(r["shrunk"], i, "o", color=NAVY, ms=8, zorder=3)
    ax.plot(r["avg"], i, "x", color=RED, ms=7, zorder=3)
ax.axvline(prior_mean, color=GREY, lw=1, ls=":")
ax.set_yticks(range(len(top))); ax.set_yticklabels([f"{last(r['player'])} ({int(r['AB'])}打数)" for _, r in top.iterrows()], fontsize=8.5)
ax.set_xlabel("打率（● 真の実力推定 + 90%信用区間, ✕ 生の打率）")
ax.set_title("③ 『真の実力』打率 上位12（AB≥100）\n"
             "紺●=縮小推定+信用区間、赤✕=生の打率。区間が実力の不確実性を示す", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_true_talent.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: prior fit ----
fig, ax = plt.subplots(figsize=(9.0, 5.2))
ax.hist(reg["avg"], bins=24, density=True, color=GREY, alpha=0.6, label="規定打者の打率分布")
xs = np.linspace(0.15, 0.36, 200)
ax.plot(xs, stats.beta.pdf(xs, alpha, beta), color=RED, lw=2.5, label=f"当てはめBeta(α={alpha:.0f}, β={beta:.0f})")
ax.axvline(prior_mean, color=NAVY, lw=1.4, ls="--", label=f"事前平均 {prior_mean:.3f}")
ax.set_xlabel("打率"); ax.set_ylabel("密度"); ax.legend(fontsize=9)
ax.set_title(f"④ 事前分布の当てはめ ―― リーグの打率分布をBetaで表現\n"
             f"縮小の『強さ』K=α+β≈{K:.0f}打数分（この打数まではデータより事前が優勢）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_prior.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"n {len(d)} | prior mean {prior_mean:.3f} | Beta(a={alpha:.1f}, b={beta:.1f}) K={K:.0f}AB")
print("True-talent top:", [(last(r["player"]), r["shrunk"]) for r in res["true_talent_top"][:4]])
print("Biggest illusions:", [(last(r["player"]), round(r["avg"], 3), round(r["shrunk"], 3)) for r in res["biggest_illusions"][:3]])
print("Charts + results_tt.json written.")
