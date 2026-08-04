# -*- coding: utf-8 -*-
"""
02_analyze.py — ball-in-play & game continuity in Champions League finals (StatsBomb).
Estimate effective playing time: the ball is dead between possessions when the next possession
restarts from a throw-in / corner / goal kick / free kick / kick off. Dead time = sum of those
gaps; ball-in-play = total played time - dead time. We rank finals, trend it over the years, and
break down which stoppages eat the most time. Outputs fig/*.png + data/results_bip.json.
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
NAVY = "#1b2a4a"; GREEN = "#2a9d8f"; RED = "#c8102e"; GOLD = "#e0a100"; GREY = "#9aa5b1"; BLUE = "#1d4e89"
RESTART = {"From Throw In": "スローイン", "From Corner": "コーナー", "From Goal Kick": "ゴールキック",
           "From Free Kick": "フリーキック", "From Kick Off": "キックオフ"}
CAP = 120   # cap a single dead-ball gap (s) to avoid halftime/VAR/injury artifacts

ev = pd.read_csv(os.path.join(DATA, "cl_events.csv"))
fin = pd.read_csv(os.path.join(DATA, "cl_finals.csv"))
ev = ev[ev["period"] <= 4].copy()
ev["t"] = ev["minute"] * 60 + ev["second"]

rows = []
for mid, e in ev.groupby("match_id"):
    played = 0
    for per, pe in e.groupby("period"):
        played += pe["t"].max() - pe["t"].min()
    poss = e.groupby("possession").agg(period=("period", "first"), pp=("play_pattern", "first"),
                                       start=("t", "min"), end=("t", "max")).reset_index().sort_values(["period", "start"])
    dead = 0; by_type = {k: 0.0 for k in RESTART}; cnt = {k: 0 for k in RESTART}
    prev = None
    for _, p in poss.iterrows():
        if prev is not None and p["period"] == prev["period"] and p["pp"] in RESTART:
            gap = p["start"] - prev["end"]
            if 0 < gap <= CAP:
                dead += gap; by_type[p["pp"]] += gap; cnt[p["pp"]] += 1
        prev = p
    bip = max(played - dead, 0)
    row = {"match_id": mid, "played_min": played / 60, "bip_min": bip / 60,
           "dead_min": dead / 60, "eff_pct": bip / played if played else np.nan}
    for k in RESTART:
        row["dead_" + RESTART[k]] = by_type[k] / 60; row["n_" + RESTART[k]] = cnt[k]
    rows.append(row)

d = pd.DataFrame(rows).merge(fin, on="match_id")
d = d[(d["eff_pct"] > 0.35) & (d["eff_pct"] < 0.8)].copy()   # keep sensible matches
d["label"] = d["home"].str[:10] + " v " + d["away"].str[:10] + " (" + d["year"].astype(str) + ")"
d = d.sort_values("year")

lr = stats.linregress(d["year"], d["eff_pct"] * 100)
dead_cols = ["dead_" + RESTART[k] for k in RESTART]
avg_dead = {RESTART[k]: round(float(d["dead_" + RESTART[k]].mean()), 1) for k in RESTART}

res = {
    "n_finals": int(len(d)), "years": [int(d["year"].min()), int(d["year"].max())],
    "avg_bip_min": round(float(d["bip_min"].mean()), 1), "avg_eff_pct": round(float(d["eff_pct"].mean()) * 100, 1),
    "min_bip": d.loc[d["bip_min"].idxmin(), ["label", "bip_min", "eff_pct"]].to_dict(),
    "max_bip": d.loc[d["bip_min"].idxmax(), ["label", "bip_min", "eff_pct"]].to_dict(),
    "trend_slope_per_yr": round(float(lr.slope), 3), "trend_p": round(float(lr.pvalue), 3),
    "avg_dead_by_type": avg_dead,
}
with open(os.path.join(DATA, "results_bip.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: ball-in-play vs dead time per final ----
dd = d.sort_values("bip_min")
fig, ax = plt.subplots(figsize=(9.8, 7.4))
ax.barh(range(len(dd)), dd["bip_min"], color=GREEN, label="ボールインプレー")
ax.barh(range(len(dd)), dd["dead_min"], left=dd["bip_min"], color=GREY, label="デッドタイム(推定)")
for i, (b, e) in enumerate(zip(dd["bip_min"], dd["eff_pct"])):
    ax.text(b - 1, i, f"{b:.0f}分 ({e*100:.0f}%)", va="center", ha="right", fontsize=7.6, color="white")
ax.set_yticks(range(len(dd))); ax.set_yticklabels(dd["label"], fontsize=7.6)
ax.set_xlabel("時間（分）"); ax.legend(fontsize=9, loc="lower right")
ax.set_title(f"① CL決勝のボールインプレー時間（{res['n_finals']}試合）\n"
             f"平均 {res['avg_bip_min']:.0f}分がインプレー（実効率 {res['avg_eff_pct']:.0f}%）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_bip.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: trend over years ----
fig, ax = plt.subplots(figsize=(9.6, 5.8))
ax.scatter(d["year"], d["eff_pct"] * 100, s=70, color=NAVY, alpha=0.8, edgecolor="white", zorder=3)
xs = np.array([d["year"].min(), d["year"].max()])
ax.plot(xs, lr.intercept + lr.slope * xs, color=RED, lw=2, ls="--",
        label=f"傾向 {lr.slope:+.2f}%/年 (p={lr.pvalue:.2f})")
ax.set_xlabel("シーズン（決勝の年）"); ax.set_ylabel("実効プレー率（%）")
ax.legend(fontsize=9)
ax.set_title("② ゲーム継続性の推移 ―― 実効プレー率は年々変わったか\n"
             "CL決勝に限れば明確な傾向は弱い（試合ごとのばらつきが大きい）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_trend.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: stoppage breakdown (avg dead time by type) ----
fig, ax = plt.subplots(figsize=(9.0, 5.2))
labs = list(RESTART.values()); vals = [avg_dead[l] for l in labs]
order = np.argsort(vals)[::-1]
labs = [labs[i] for i in order]; vals = [vals[i] for i in order]
ax.bar(range(len(labs)), vals, color=[BLUE, GOLD, GREEN, RED, GREY][:len(labs)])
for i, v in enumerate(vals):
    ax.text(i, v + 0.05, f"{v:.1f}分", ha="center", fontsize=9.5, fontweight="bold")
ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, fontsize=10)
ax.set_ylabel("平均デッドタイム / 試合（分）")
ax.set_title("③ 何が試合を止めるか ―― 再開タイプ別の平均デッドタイム\n"
             "スローイン・フリーキックが継続性を最も削る", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_stoppages.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"finals {len(d)} | avg BIP {res['avg_bip_min']:.0f}min ({res['avg_eff_pct']:.0f}%)")
print(f"trend {lr.slope:+.2f}%/yr p={lr.pvalue:.2f}")
print("avg dead by type:", avg_dead)
print("Charts + results_bip.json written.")
