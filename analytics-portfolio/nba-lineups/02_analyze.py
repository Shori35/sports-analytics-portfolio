# -*- coding: utf-8 -*-
"""
02_analyze.py — NBA 5-man lineup optimization (2024-25).
Best & worst units by net rating, the offense/defense trade-off, and — the useful part — which
strong lineups are UNDER-used (few minutes) and which weak ones are OVER-used (many minutes).
Outputs fig/*.png + data/results_lineups.json.
"""
import os, json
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
NAVY = "#1d4e89"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"
MIN_MIN = 100


def short_lineup(g):
    parts = []
    for p in str(g).split(" - "):
        toks = [t for t in p.strip().split(" ") if t not in ("Jr.", "Sr.", "II", "III", "IV")]
        parts.append(toks[-1] if toks else p.strip())
    return " / ".join(parts)


d = pd.read_csv(os.path.join(DATA, "lineups.csv"))
d = d[d["MIN"] >= MIN_MIN].copy()
d["lineup"] = d["GROUP_NAME"].apply(short_lineup)
d = d.sort_values("NET_RATING", ascending=False).reset_index(drop=True)

med_min = d["MIN"].median()
# under-used gems: strong net, below-median minutes; over-used: negative net, above-median minutes
gems = d[(d["NET_RATING"] >= 8) & (d["MIN"] < med_min)].sort_values("NET_RATING", ascending=False)
overused = d[(d["NET_RATING"] <= -5) & (d["MIN"] >= med_min)].sort_values("NET_RATING")

res = {
    "season": "2024-25", "min_minutes": MIN_MIN, "n_lineups": int(len(d)),
    "median_min": round(float(med_min), 0),
    "best": d.head(8)[["lineup", "TEAM_ABBREVIATION", "MIN", "OFF_RATING", "DEF_RATING", "NET_RATING"]].round(1).to_dict("records"),
    "worst": d.tail(6)[["lineup", "TEAM_ABBREVIATION", "MIN", "OFF_RATING", "DEF_RATING", "NET_RATING"]].round(1).to_dict("records"),
    "underused_gems": gems.head(6)[["lineup", "TEAM_ABBREVIATION", "MIN", "NET_RATING"]].round(1).to_dict("records"),
    "overused": overused.head(6)[["lineup", "TEAM_ABBREVIATION", "MIN", "NET_RATING"]].round(1).to_dict("records"),
}
with open(os.path.join(DATA, "results_lineups.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: best & worst lineups by net rating ----
sel = pd.concat([d.head(12), d.tail(6)]).drop_duplicates("GROUP_ID").sort_values("NET_RATING")
fig, ax = plt.subplots(figsize=(9.6, 8.6))
cols = [GREEN if v > 0 else RED for v in sel["NET_RATING"]]
ax.barh(range(len(sel)), sel["NET_RATING"], color=cols)
for i, (v, m) in enumerate(zip(sel["NET_RATING"], sel["MIN"])):
    off = 0.4 if v >= 0 else -0.4
    ax.text(v + off, i, f"{v:+.1f} ({int(m)}分)", va="center", ha="left" if v >= 0 else "right", fontsize=7.4)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(sel))); ax.set_yticklabels([f"{l} ({t})" for l, t in zip(sel["lineup"], sel["TEAM_ABBREVIATION"])], fontsize=7)
ax.set_xlabel("ネットレーティング（100possあたり得失点差）")
mx = max(abs(sel["NET_RATING"].min()), abs(sel["NET_RATING"].max()))
ax.set_xlim(-mx * 1.5, mx * 1.5)
ax.set_title(f"① 最良 & 最悪の5人ユニット（2024-25, ≥{MIN_MIN}分の{res['n_lineups']}組）\n"
             "緑=相手を上回る／赤=下回る（括弧内=出場時間）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_best_worst.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: minutes vs net rating (usage vs quality) ----
fig, ax = plt.subplots(figsize=(9.8, 6.8))
ax.axhline(0, color=GREY, lw=1, ls="--"); ax.axvline(med_min, color=GREY, lw=1, ls="--")
for _, r in d.iterrows():
    c = GREEN if r["NET_RATING"] > 0 else RED
    ax.scatter(r["MIN"], r["NET_RATING"], s=34, color=c, alpha=0.55, edgecolor="white", lw=0.4)
for _, r in pd.concat([d.head(1), overused.head(3)]).drop_duplicates("GROUP_ID").iterrows():
    ax.annotate(f"{r['lineup']} ({r['TEAM_ABBREVIATION']})", (r["MIN"], r["NET_RATING"]),
                fontsize=7.2, xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("出場時間（分）"); ax.set_ylabel("ネットレーティング")
xa = ax.get_xlim()
ax.text(xa[1], ax.get_ylim()[1], "多用×好成績\n(主力)", ha="right", va="top", fontsize=8.5, color="#1f7a6f")
ax.text(xa[1], ax.get_ylim()[0], "多用×不振\n(使い過ぎ?)", ha="right", va="bottom", fontsize=8.5, color=RED)
ax.text(xa[0], ax.get_ylim()[1], "少用×好成績\n(埋もれた好ユニット)", ha="left", va="top", fontsize=8.5, color=GOLD)
ax.set_title("② 使用時間 vs 質 ―― コーチは良いユニットを使えているか\n"
             "右上=正しく主力化／左上=埋もれた好ユニット／右下=使い過ぎ", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_minutes_vs_net.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: offense vs defense rating of lineups ----
fig, ax = plt.subplots(figsize=(8.8, 7.4))
lgO = d["OFF_RATING"].mean(); lgD = d["DEF_RATING"].mean()
sc = ax.scatter(d["OFF_RATING"], d["DEF_RATING"], s=d["MIN"] / d["MIN"].max() * 180 + 20,
                c=d["NET_RATING"], cmap="RdYlGn", vmin=-15, vmax=15, alpha=0.8, edgecolor="white", lw=0.4)
ax.axvline(lgO, color=GREY, lw=1, ls="--"); ax.axhline(lgD, color=GREY, lw=1, ls="--")
ax.invert_yaxis()   # lower DEF rating = better defense, put good defense up
for _, r in d.head(3).iterrows():
    ax.annotate(f"{r['lineup']}", (r["OFF_RATING"], r["DEF_RATING"]), fontsize=7, xytext=(4, 3), textcoords="offset points")
fig.colorbar(sc, ax=ax, fraction=0.04, pad=0.02, label="ネットレーティング")
ax.set_xlabel("オフェンスレーティング →良い"); ax.set_ylabel("← 良い ディフェンスレーティング")
ax.set_title("③ ユニットの攻守バランス（円の大きさ=出場時間）\n"
             "右上=攻守とも優秀。破線=平均", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_off_def.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"lineups>={MIN_MIN}min: {len(d)} | median min {med_min:.0f}")
print("Best:", [(r["lineup"], r["NET_RATING"]) for r in res["best"][:3]])
print("Underused gems:", [(r["lineup"], r["MIN"], r["NET_RATING"]) for r in res["underused_gems"][:3]])
print("Overused:", [(r["lineup"], r["MIN"], r["NET_RATING"]) for r in res["overused"][:3]])
print("Charts + results_lineups.json written.")
