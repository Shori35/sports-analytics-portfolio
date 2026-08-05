# -*- coding: utf-8 -*-
"""
02_analyze.py — Penalty placement & conversion (StatsBomb, 5 tournaments).
Where do players aim penalties, and which placements score? We map every penalty's end location
in the goal (y = side, z = height), split the goal into zones, and compute conversion per zone.
Outputs fig/*.png + data/results_pen.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
GREEN = "#2a9d8f"; RED = "#c8102e"; GREY = "#9aa5b1"; NAVY = "#1b2a4a"; GOLD = "#e0a100"
# StatsBomb goal geometry
POST_L, POST_R, BAR = 36.0, 44.0, 2.67

d = pd.read_csv(os.path.join(DATA, "penalties.csv"))
d = d.dropna(subset=["end_y", "end_z"]).copy()
d["cat"] = np.where(d["outcome"] == "Goal", "goal",
                    np.where(d["outcome"].isin(["Saved", "Saved to Post"]), "saved", "missed"))

# zones: side (L/C/R) x height (low/high)
def side(y):
    return "左" if y < 38.67 else "右" if y > 41.33 else "中央"
def height(z):
    return "低" if z < 1.33 else "高"
d["side"] = d["end_y"].apply(side); d["height"] = d["height_"] = d["end_z"].apply(height)
d["zone"] = d["side"] + d["height"]

conv = d.groupby(["height", "side"]).agg(n=("goal", "size"), scored=("goal", "sum")).reset_index()
conv["rate"] = conv["scored"] / conv["n"]

overall = d["goal"].mean()
on_frame = ((d["end_y"].between(POST_L, POST_R)) & (d["end_z"] <= BAR)).mean()
so = d[d["shootout"] == 1]["goal"].mean(); ig = d[d["shootout"] == 0]["goal"].mean()

# best/worst placement (min sample)
zt = d.groupby("zone").agg(n=("goal", "size"), rate=("goal", "mean")).reset_index()
zt = zt[zt["n"] >= 12].sort_values("rate", ascending=False)


# ---- (v2) is placement REAL? Wilson CIs + logistic model + global chi-square ----
def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n; den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


zone_ci = d.groupby("zone").agg(n=("goal", "size"), scored=("goal", "sum")).reset_index()
zone_ci["rate"] = zone_ci["scored"] / zone_ci["n"]
zone_ci = zone_ci[zone_ci["n"] >= 12].copy()
zone_ci[["lo", "hi"]] = zone_ci.apply(lambda r: pd.Series(wilson(r["scored"], r["n"])), axis=1)
zone_ci = zone_ci.sort_values("rate", ascending=False).reset_index(drop=True)

# logistic: does aiming HIGH help / CENTER hurt, beyond chance?
d["high"] = (d["height"] == "高").astype(int)
d["center"] = (d["side"] == "中央").astype(int)
logit = smf.logit("goal ~ high + center", data=d).fit(disp=0)


def orci(name):
    return {"or": round(float(np.exp(logit.params[name])), 2),
            "ci": [round(float(np.exp(logit.conf_int().loc[name, 0])), 2),
                   round(float(np.exp(logit.conf_int().loc[name, 1])), 2)],
            "p": round(float(logit.pvalues[name]), 4)}


# global test: does the 6-zone split matter at all?
ct = pd.crosstab(d["zone"], d["goal"])
chi2, p_chi, dof, _ = stats.chi2_contingency(ct)
# 2-proportion z-test: shootout vs in-game
so_k, so_n = int(d[d["shootout"] == 1]["goal"].sum()), int((d["shootout"] == 1).sum())
ig_k, ig_n = int(d[d["shootout"] == 0]["goal"].sum()), int((d["shootout"] == 0).sum())
pp = (so_k + ig_k) / (so_n + ig_n)
se_pp = np.sqrt(pp * (1 - pp) * (1 / so_n + 1 / ig_n))
z_so = (so_k / so_n - ig_k / ig_n) / se_pp
p_so = float(2 * (1 - stats.norm.cdf(abs(z_so))))

res = {
    "n": int(len(d)), "n_goals": int(d["goal"].sum()), "conv": round(float(overall), 3),
    "on_frame_pct": round(float(on_frame), 3),
    "shootout_conv": round(float(so), 3), "ingame_conv": round(float(ig), 3),
    "n_shootout": int((d["shootout"] == 1).sum()), "n_ingame": int((d["shootout"] == 0).sum()),
    "zone_best": zt.head(3).to_dict("records"), "zone_worst": zt.tail(3).to_dict("records"),
    "side_share": {s: round(float((d["side"] == s).mean()), 3) for s in ["左", "中央", "右"]},
    "height_share": {h: round(float((d["height"] == h).mean()), 3) for h in ["低", "高"]},
    "or_high": orci("high"), "or_center": orci("center"),
    "chi2": {"chi2": round(float(chi2), 2), "p": round(float(p_chi), 4), "dof": int(dof)},
    "shootout_vs_ingame": {"so": round(so_k / so_n, 3), "ig": round(ig_k / ig_n, 3),
                           "p": round(p_so, 4), "sig": bool(p_so < 0.05)},
    "zone_ci": zone_ci.assign(lo=zone_ci["lo"].round(3), hi=zone_ci["hi"].round(3),
                              rate=zone_ci["rate"].round(3))[["zone", "n", "rate", "lo", "hi"]].to_dict("records"),
}
with open(os.path.join(DATA, "results_pen.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def draw_goal(ax):
    ax.add_patch(Rectangle((POST_L, 0), POST_R - POST_L, BAR, fill=False, ec="#333", lw=3))
    ax.plot([POST_L, POST_R], [0, 0], color="#333", lw=3)
    for x in (38.67, 41.33):
        ax.axvline(x, color=GREY, lw=0.8, ls=":")
    ax.axhline(1.33, color=GREY, lw=0.8, ls=":")


# ---- fig1: placement scatter by outcome ----
fig, ax = plt.subplots(figsize=(10, 5.6))
draw_goal(ax)
cc = {"goal": GREEN, "saved": RED, "missed": GREY}
lab = {"goal": "ゴール", "saved": "セーブ", "missed": "枠外/ポスト"}
for k in ["missed", "saved", "goal"]:
    s = d[d["cat"] == k]
    ax.scatter(s["end_y"], s["end_z"], s=60, color=cc[k], alpha=0.7, edgecolor="white", lw=0.5, label=f"{lab[k]} ({len(s)})")
ax.set_xlim(33, 47); ax.set_ylim(-0.1, 3.4)
ax.set_xlabel("← ゴール左        横位置        ゴール右 →"); ax.set_ylabel("高さ（ヤード, 2.67=クロスバー）")
ax.legend(loc="upper center", ncol=3, fontsize=9)
ax.set_title(f"① ペナルティの着弾点（{res['n']}本, 5大会）\n"
             f"決定率 {overall*100:.0f}%・枠内率 {on_frame*100:.0f}% ―― 隅ほど決まりやすい", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_placement.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: conversion by 6 zones ----
grid = conv.pivot(index="height", columns="side", values="rate").reindex(index=["高", "低"], columns=["左", "中央", "右"])
ncnt = conv.pivot(index="height", columns="side", values="n").reindex(index=["高", "低"], columns=["左", "中央", "右"])
fig, ax = plt.subplots(figsize=(7.6, 5.2))
im = ax.imshow(grid.values, cmap="RdYlGn", vmin=0.45, vmax=1.0, aspect="auto")
for i in range(2):
    for j in range(3):
        v = grid.values[i, j]; n = ncnt.values[i, j]
        if not np.isnan(v):
            ax.text(j, i, f"{v*100:.0f}%\n(n={int(n)})", ha="center", va="center", fontsize=12,
                    fontweight="bold", color="black")
ax.set_xticks(range(3)); ax.set_xticklabels(["ゴール左", "中央", "ゴール右"], fontsize=11)
ax.set_yticks(range(2)); ax.set_yticklabels(["高い", "低い"], fontsize=11)
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="決定率")
ax.set_title("② ゾーン別 決定率 ―― どこを狙うと入るか\n"
             "上の隅（高い×左右）が最も高確率、中央は相対的に低い", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_zone_conversion.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: placement density (where penalties go) ----
fig, ax = plt.subplots(figsize=(10, 5.6))
onf = d[(d["end_y"].between(34, 46)) & (d["end_z"] <= 3.2)]
hb = ax.hexbin(onf["end_y"], onf["end_z"], gridsize=16, cmap="hot", mincnt=1)
draw_goal(ax)
ax.set_xlim(33, 47); ax.set_ylim(-0.1, 3.4)
ax.set_xlabel("← ゴール左        横位置        ゴール右 →"); ax.set_ylabel("高さ（ヤード）")
fig.colorbar(hb, ax=ax, fraction=0.035, pad=0.02, label="本数")
ax.set_title("③ 着弾点の密度 ―― キッカーはどこを狙うか\n"
             "左右の下隅に集中（低く隅を突くのが定石）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_density.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4 (NEW): zone conversion with Wilson 95% CI + logistic effects ----
zc = res["zone_ci"][::-1]   # ascending for horizontal bars (best on top)
fig, ax = plt.subplots(figsize=(9.4, 5.4))
ys = range(len(zc))
for y, r in zip(ys, zc):
    lo, hi, rate = r["lo"], r["hi"], r["rate"]
    col = GREEN if lo > overall else (RED if hi < overall else GREY)
    ax.plot([lo * 100, hi * 100], [y, y], color=col, lw=3, solid_capstyle="round")
    ax.plot(rate * 100, y, "o", color=col, ms=9, zorder=3)
    ax.text(hi * 100 + 1.5, y, f"{rate*100:.0f}% (n={r['n']})", va="center", fontsize=8.6, color=col)
ax.axvline(overall * 100, color="#333", lw=1.2, ls="--", label=f"全体 {overall*100:.0f}%")
ax.set_yticks(list(ys)); ax.set_yticklabels([r["zone"] for r in zc], fontsize=11)
ax.set_xlabel("決定率（%）＋ Wilson 95%信頼区間 ―― 区間が全体線を外れて初めて『有意』")
oh, oc = res["or_high"], res["or_center"]
ax.set_title(f"④ どのコースが本当に入るか（有意性）\n"
             f"高め：OR {oh['or']}×（p={oh['p']:.3f}{'有意' if oh['p']<0.05 else '非有意'}）／"
             f"中央：OR {oc['or']}×（p={oc['p']:.3f}{'有意' if oc['p']<0.05 else '非有意'}）／全体χ² p={res['chi2']['p']:.3f}",
             fontsize=11)
ax.legend(fontsize=9, loc="lower right"); ax.margins(x=0.16)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_significance.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"penalties {len(d)} | conv {overall*100:.0f}% | on-frame {on_frame*100:.0f}%")
print(f"shootout {so*100:.0f}% ({res['n_shootout']}) vs in-game {ig*100:.0f}% ({res['n_ingame']}) | p={res['shootout_vs_ingame']['p']:.3f}")
print(f"logit high: OR {oh['or']} p={oh['p']:.3f} | center: OR {oc['or']} p={oc['p']:.3f} | chi2 p={res['chi2']['p']:.3f}")
print("zone CIs:", [(r["zone"], round(r["rate"],2), round(r["lo"],2), round(r["hi"],2), r["n"]) for r in res["zone_ci"]])
print("Charts (incl fig4) + results_pen.json written.")
