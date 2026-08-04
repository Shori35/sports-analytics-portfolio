# -*- coding: utf-8 -*-
"""
02_analyze.py — EuroLeague 2024-25 player value (PIR, per-40 rate, efficiency vs volume).
Rank players by Performance Index Rating (PIR) and by PIR per 40 minutes (rate), and map scoring
volume against true-shooting efficiency. Turkish-club players (Fenerbahce, Efes) are highlighted.
Outputs fig/*.png + data/results_elp.json.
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
NAVY = "#1d4e89"; GREY = "#9aa5b1"; TR = "#e30a17"; GREEN = "#2a9d8f"

t = pd.read_csv(os.path.join(DATA, "players_traditional.csv"))
a = pd.read_csv(os.path.join(DATA, "players_advanced.csv"))
d = t.merge(a[["player.code", "trueShootingPercentage", "possesions"]], on="player.code", how="left")
for c in ["trueShootingPercentage"]:
    d[c] = pd.to_numeric(d[c].astype(str).str.replace("%", "", regex=False), errors="coerce")
d = d[(d["gamesPlayed"] >= 15) & (d["minutesPlayed"] >= 15)].copy()
d["name"] = d["player.name"].apply(lambda s: str(s).title() if str(s).isupper() else str(s))
d["team"] = d["player.team.name"]
d["pir40"] = d["pir"] / d["minutesPlayed"] * 40
d["pts40"] = d["pointsScored"] / d["minutesPlayed"] * 40
d["is_tr"] = d["team"].str.contains("Fenerbah|Efes", case=False, na=False)

pir = d.sort_values("pir", ascending=False)
pir40 = d.sort_values("pir40", ascending=False)

res = {
    "season": "2024-25", "n": int(len(d)),
    "top_pir": pir.head(10)[["name", "team", "pir", "pointsScored", "totalRebounds", "assists", "minutesPlayed"]].round(2).to_dict("records"),
    "top_pir40": pir40.head(10)[["name", "team", "pir40", "minutesPlayed"]].round(2).to_dict("records"),
    "turkish_top": d[d["is_tr"]].sort_values("pir", ascending=False).head(8)[["name", "team", "pir", "pir40", "trueShootingPercentage"]].round(2).to_dict("records"),
}
with open(os.path.join(DATA, "results_elp.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def shortname(n):
    p = str(n).split(", ")
    return f"{p[1][0]}. {p[0].title()}" if len(p) == 2 else str(n).title()


# ---- fig1: PIR leaders ----
top = pir.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.2, 7.0))
cols = [TR if x else NAVY for x in top["is_tr"]]
ax.barh(range(len(top)), top["pir"], color=cols)
for i, (v, mn) in enumerate(zip(top["pir"], top["minutesPlayed"])):
    ax.text(v + 0.15, i, f"{v:.1f} ({mn:.0f}分)", va="center", fontsize=8)
ax.set_yticks(range(len(top))); ax.set_yticklabels([f"{shortname(n)} ({tm})" for n, tm in zip(top["name"], top["team"])], fontsize=8)
ax.set_xlabel("PIR / 試合（Performance Index Rating）")
ax.set_title(f"① EuroLeague 2024-25 PIR リーダー（≥15試合・≥15分, {res['n']}人）\n"
             "総合貢献指標。赤=トルコ勢（フェネルバフチェ/エフェス）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_pir.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: PIR per 40 (rate) leaders ----
top = pir40.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.2, 7.0))
cols = [TR if x else GREEN for x in top["is_tr"]]
ax.barh(range(len(top)), top["pir40"], color=cols)
for i, (v, mn) in enumerate(zip(top["pir40"], top["minutesPlayed"])):
    ax.text(v + 0.2, i, f"{v:.1f} ({mn:.0f}分/G)", va="center", fontsize=8)
ax.set_yticks(range(len(top))); ax.set_yticklabels([f"{shortname(n)} ({tm})" for n, tm in zip(top["name"], top["team"])], fontsize=8)
ax.set_xlabel("PIR / 40分（時間あたり効率）")
ax.set_title("② PIR/40分 リーダー ―― 出場時間あたりの効率\n"
             "少ない時間で高効率の選手も浮かび上がる", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_pir40.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: scoring volume vs efficiency ----
fig, ax = plt.subplots(figsize=(9.6, 6.8))
lgT = d["trueShootingPercentage"].median()
ax.axhline(lgT, color=GREY, lw=1, ls="--"); ax.axvline(d["pts40"].median(), color=GREY, lw=1, ls="--")
for _, r in d.iterrows():
    c = TR if r["is_tr"] else NAVY
    ax.scatter(r["pts40"], r["trueShootingPercentage"], s=(r["pir"] * 6 + 20), color=c,
               alpha=0.85 if r["is_tr"] else 0.4, edgecolor="black" if r["is_tr"] else "white",
               lw=1 if r["is_tr"] else 0.4, zorder=3 if r["is_tr"] else 2)
lab = set(pir.head(8).index) | set(d[d["is_tr"]].sort_values("pir", ascending=False).head(4).index)
for i, r in d.iterrows():
    if i in lab:
        ax.annotate(shortname(r["name"]), (r["pts40"], r["trueShootingPercentage"]), fontsize=7.6,
                    color=TR if r["is_tr"] else "#333", xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("得点 / 40分（スコアリング量）"); ax.set_ylabel("TS%（真の得点効率）")
ax.set_title("③ 得点量 × 効率（円の大きさ=PIR）\n"
             "右上＝多く得点して効率も高いエース。赤=トルコ勢", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_volume_eff.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"players {len(d)}")
print("Top PIR:", [(shortname(r["name"]), r["pir"]) for r in res["top_pir"][:4]])
print("Turkish top:", [(shortname(r["name"]), r["pir"]) for r in res["turkish_top"][:4]])
print("Charts + results_elp.json written.")
