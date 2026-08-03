# -*- coding: utf-8 -*-
"""
02_analyze.py — MLB 2026 pitcher skill-vs-luck / regression analysis.
xERA (expected ERA from contact quality) vs actual ERA: who has been LUCKY (ERA far below
xERA -> due to regress up) or UNLUCKY (ERA above xERA -> due to improve), who has the best
true talent (lowest xERA), and how contact quality (barrel%/hard-hit% allowed) drives xERA.

Outputs fig/*.png + data/results_pitcher.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
os.makedirs(FIG, exist_ok=True)

for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

NAVY = "#1f3b57"; RED = "#c0453b"; BLUE = "#2c6fbb"; TEAL = "#2a9d8f"; GREY = "#9aa5b1"
MIN_BIP = 120   # focus on meaningful samples for leaderboards


def last(n):
    return str(n).split(",")[0].strip()


xs = pd.read_csv(os.path.join(DATA, "pitcher_expected_2026.csv"))
bb = pd.read_csv(os.path.join(DATA, "pitcher_exitvelo_2026.csv"))
df = xs.merge(bb[["player_id", "brl_percent", "ev95percent", "avg_hit_speed"]],
              on="player_id", how="left")
df["short"] = df["last_name, first_name"].map(last)
df["diff"] = df["era_minus_xera_diff"]     # ERA - xERA ; neg = lucky, pos = unlucky
big = df[df["bip"] >= MIN_BIP].copy()
print("pitchers:", len(df), "| with bip>=", MIN_BIP, ":", len(big))


def corr(a, b, d=None):
    d = d if d is not None else df
    m = d[[a, b]].dropna()
    r, p = stats.pearsonr(m[a], m[b])
    return round(float(r), 3), round(float(p), 4), len(m)


res = {"n": int(len(df)), "n_qual": int(len(big)), "min_bip": MIN_BIP}
res["mean_abs_diff"] = round(float(df["diff"].abs().mean()), 2)
res["corr_barrel_xera"] = dict(zip(["r", "p", "n"], corr("brl_percent", "xera")))
res["corr_hardhit_xera"] = dict(zip(["r", "p", "n"], corr("ev95percent", "xera")))
res["corr_xwoba_xera"] = dict(zip(["r", "p", "n"], corr("est_woba", "xera")))

lucky = big.nsmallest(8, "diff")     # ERA far below xERA -> regress UP
unlucky = big.nlargest(8, "diff")    # ERA far above xERA -> improve
talent = big.nsmallest(10, "xera")   # best true talent
cols = ["short", "era", "xera", "diff", "est_woba", "brl_percent"]
res["lucky"] = lucky[cols].round(3).to_dict("records")
res["unlucky"] = unlucky[cols].round(3).to_dict("records")
res["talent"] = talent[cols].round(3).to_dict("records")

# ================================================================ CHARTS
# fig1: ERA vs xERA scatter (luck map)
fig, ax = plt.subplots(figsize=(8.4, 6.6))
m = big
sc = ax.scatter(m["xera"], m["era"], c=m["diff"], cmap="coolwarm", s=42, alpha=0.85,
                edgecolor="w", linewidth=0.4, vmin=-1.5, vmax=1.5)
lo = min(m["xera"].min(), m["era"].min()) - 0.2
hi = max(m["xera"].max(), m["era"].max()) + 0.2
ax.plot([lo, hi], [lo, hi], ls="--", color="#333", lw=1, label="ERA = xERA")
for _, r in pd.concat([lucky.head(5), unlucky.head(5)]).iterrows():
    ax.annotate(r["short"], (r["xera"], r["era"]), fontsize=7.8, xytext=(3, 2), textcoords="offset points")
plt.colorbar(sc, label="ERA − xERA（青=幸運 / 赤=不運）")
ax.set_xlabel("xERA（期待ERA＝打球の質）→ 真の実力"); ax.set_ylabel("実際のERA")
ax.set_title("① ERA vs xERA：対角線の下＝幸運、上＝不運", fontsize=12.5)
ax.legend(fontsize=9, loc="upper left")
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_era_xera.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: lucky (regress up) + unlucky (bounce back) diverging
sub = pd.concat([unlucky.sort_values("diff"), lucky.sort_values("diff")])
sub = sub.drop_duplicates("player_id")
colors = [RED if d > 0 else BLUE for d in sub["diff"]]
fig, ax = plt.subplots(figsize=(8.8, 6.4))
ax.barh(range(len(sub)), sub["diff"], color=colors)
ax.set_yticks(range(len(sub))); ax.set_yticklabels(sub["short"], fontsize=8.6)
ax.axvline(0, color="#333", lw=0.8)
for i, (_, r) in enumerate(sub.iterrows()):
    ax.text(r["diff"] + (0.03 if r["diff"] >= 0 else -0.03), i,
            f"ERA {r['era']:.2f}/xERA {r['xera']:.2f}", va="center",
            ha="left" if r["diff"] >= 0 else "right", fontsize=7)
ax.set_xlabel("ERA − xERA")
ax.set_title("② 幸運 vs 不運：青=幸運(今後ERA上昇の見込み) / 赤=不運(改善の見込み)", fontsize=11.5)
mx = sub["diff"].abs().max() * 1.5
ax.set_xlim(-mx, mx)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_luck.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: true-talent leaders (lowest xERA) with actual ERA overlaid
t = talent.sort_values("xera", ascending=False)
y = np.arange(len(t)); w = 0.4
fig, ax = plt.subplots(figsize=(8.8, 5.6))
ax.barh(y + w/2, t["xera"], w, color=NAVY, label="xERA（実力）")
ax.barh(y - w/2, t["era"], w, color=GREY, label="実際のERA")
ax.set_yticks(y); ax.set_yticklabels(t["short"], fontsize=9)
for i, (_, r) in enumerate(t.iterrows()):
    ax.text(r["xera"] + 0.03, i + w/2, f"{r['xera']:.2f}", va="center", fontsize=7.5)
    ax.text(r["era"] + 0.03, i - w/2, f"{r['era']:.2f}", va="center", fontsize=7.5)
ax.set_xlabel("ERA / xERA（低いほど良い）")
ax.set_title("③ 真の実力トップ（xERA最小）＋実際のERA", fontsize=12)
ax.legend(fontsize=9, loc="lower right")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_talent.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: driver — barrel% allowed vs xERA
fig, ax = plt.subplots(figsize=(7.8, 5.4))
m = df.dropna(subset=["brl_percent", "xera"])
ax.scatter(m["brl_percent"], m["xera"], s=26, color=NAVY, alpha=0.45, edgecolor="none")
b, a = np.polyfit(m["brl_percent"], m["xera"], 1)
xsx = np.linspace(m["brl_percent"].min(), m["brl_percent"].max(), 50)
ax.plot(xsx, a + b * xsx, color=RED, lw=2)
ax.set_xlabel("被バレル% (brl% allowed)"); ax.set_ylabel("xERA")
rr = res["corr_barrel_xera"]
ax.set_title(f"④ 打球の質（被バレル%）が xERA を決める\nr = {rr['r']:.2f}", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_driver.png"), dpi=150, bbox_inches="tight"); plt.close()

with open(os.path.join(DATA, "results_pitcher.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

print("mean|ERA-xERA|:", res["mean_abs_diff"])
print("corr barrel~xera:", res["corr_barrel_xera"], "| xwoba~xera:", res["corr_xwoba_xera"])
print("LUCKY (regress up):", [(r["short"], r["era"], r["xera"], r["diff"]) for r in res["lucky"][:5]])
print("UNLUCKY (bounce back):", [(r["short"], r["era"], r["xera"], r["diff"]) for r in res["unlucky"][:5]])
print("TRUE TALENT (low xERA):", [(r["short"], r["xera"], r["era"]) for r in res["talent"][:5]])
print("Charts + results_pitcher.json written.")
