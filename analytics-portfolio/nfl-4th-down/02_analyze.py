# -*- coding: utf-8 -*-
"""
02_analyze.py — 4th-down decision analysis (NFL 2022-2025).
Conversion rate by distance, EPA of go vs punt vs field-goal in the short-yardage "choice
zone", each team's aggressiveness (2025), and a go-rate decision map over the field.
Outputs fig/*.png + data/results_4th.json.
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
NAVY = "#013369"; RED = "#D50A0A"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"

df = pd.read_csv(os.path.join(DATA, "fourth_downs.csv"))
df = df[df["play_type"].isin(["punt", "field_goal", "pass", "run"])].copy()
df["decision"] = np.where(df["play_type"].isin(["pass", "run"]), "go",
                          np.where(df["play_type"] == "punt", "punt", "fg"))
go = df[df["decision"] == "go"].copy()

# ---- conversion rate by distance (go attempts) ----
go["togo_bin"] = pd.cut(go["ydstogo"], [0, 1, 2, 3, 5, 7, 10, 100],
                        labels=["1", "2", "3", "4-5", "6-7", "8-10", "11+"])
conv = go.groupby("togo_bin").agg(att=("fourth_down_converted", "size"),
                                  conv=("fourth_down_converted", "mean")).reset_index()

# ---- EPA by decision in a genuine go-vs-punt zone (short yardage, FG too far ~52-75yd) ----
# Restricting to yardline_100 45-68 removes field-goal selection bias (FG rarely viable here),
# so this is an apples-to-apples "go vs punt" comparison.
zone = df[(df["ydstogo"] <= 2) & (df["yardline_100"].between(45, 68)) & df["epa"].notna()]
epa_by = zone.groupby("decision")["epa"].agg(["mean", "size"]).reindex(["go", "punt", "fg"]).dropna()

# ---- team aggressiveness (2025): go-rate on genuine choice 4th downs ----
opp = df[(df["season"] == 2025) & (df["ydstogo"].between(1, 4)) &
         (df["yardline_100"].between(2, 62)) & (df["score_differential"].abs() <= 16)].copy()
team = opp.groupby("posteam").agg(opps=("decision", "size"),
                                  go_rate=("decision", lambda s: (s == "go").mean())).reset_index()
team = team[team["opps"] >= 8].sort_values("go_rate", ascending=False)
league_go = (opp["decision"] == "go").mean()

# ---- decision map: go-rate by field position x distance (all seasons) ----
choice = df[(df["ydstogo"] <= 10)].copy()
choice["yl_bin"] = pd.cut(choice["yardline_100"], [0, 20, 40, 60, 80, 100],
                          labels=["相手1-20\n(敵陣深)", "21-40", "41-60\n(中盤)", "61-80", "自陣81-100\n(自陣深)"])
choice["td_bin"] = pd.cut(choice["ydstogo"], [0, 1, 3, 6, 10],
                          labels=["1", "2-3", "4-6", "7-10"])
grid = choice.pivot_table(index="td_bin", columns="yl_bin",
                          values="decision", aggfunc=lambda s: (s == "go").mean())
cnt = choice.pivot_table(index="td_bin", columns="yl_bin", values="decision", aggfunc="size")

res = {
    "seasons": "2022-2025", "n_plays": int(len(df)), "n_go": int(len(go)),
    "conversion": [{"togo": str(r["togo_bin"]), "att": int(r["att"]), "rate": round(r["conv"], 3)} for _, r in conv.iterrows()],
    "epa_zone": {d: {"mean_epa": round(float(epa_by.loc[d, "mean"]), 3), "n": int(epa_by.loc[d, "size"])}
                 for d in epa_by.index},
    "league_go_rate": round(float(league_go), 3),
    "most_aggressive": team.head(6)[["posteam", "opps", "go_rate"]].round(3).to_dict("records"),
    "least_aggressive": team.tail(6)[["posteam", "opps", "go_rate"]].round(3).to_dict("records"),
}
with open(os.path.join(DATA, "results_4th.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: conversion rate by distance ----
fig, ax = plt.subplots(figsize=(9.2, 5.2))
bars = ax.bar(range(len(conv)), conv["conv"], color=NAVY)
for i, (r, a) in enumerate(zip(conv["conv"], conv["att"])):
    ax.text(i, r + 0.012, f"{r*100:.0f}%\n(n={a})", ha="center", fontsize=8.6)
ax.axhline(0.5, color=GREY, ls="--", lw=1)
ax.set_xticks(range(len(conv))); ax.set_xticklabels(conv["togo_bin"])
ax.set_xlabel("必要ヤード (4th & X)"); ax.set_ylabel("成功率（4th down 転換）")
ax.set_ylim(0, 0.85)
ax.set_title(f"① 4thダウン転換成功率（距離別, {res['seasons']}, {res['n_go']:,}回のトライ）\n"
             "4th & 1-2 は約6-7割成功 ―― 短い距離なら『行く』価値が高い", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_conversion.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: EPA by decision in choice zone ----
fig, ax = plt.subplots(figsize=(8.4, 5.0))
labels = {"go": "行く (go)", "fg": "FG(遠く稀)", "punt": "パント"}
ds = [d for d in ["go", "punt", "fg"] if d in epa_by.index]
vals = [epa_by.loc[d, "mean"] for d in ds]
cols = [GREEN if v == max(vals) else GREY for v in vals]
ax.bar([labels[d] for d in ds], vals, color=cols)
for i, (d, v) in enumerate(zip(ds, vals)):
    ax.text(i, v + (0.02 if v >= 0 else -0.02), f"{v:+.3f}\n(n={int(epa_by.loc[d,'size'])})",
            ha="center", va="bottom" if v >= 0 else "top", fontsize=9.5, fontweight="bold")
ax.axhline(0, color="#333", lw=0.9)
ax.set_ylabel("平均 EPA（期待得点added, 高いほど良い）")
ax.set_title("② 4th & 短（≤2yd, ゴールまで45-68yd＝FG圏外）での意思決定別 平均EPA\n"
             "『行く』は パントより期待得点が高い ―― FG選択バイアスを除いた公平な比較", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_epa_decision.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: team aggressiveness 2025 ----
t = team.sort_values("go_rate")
fig, ax = plt.subplots(figsize=(8.6, 8.4))
cols = [GREEN if r >= league_go else RED for r in t["go_rate"]]
ax.barh(range(len(t)), t["go_rate"], color=cols)
for i, (r, o) in enumerate(zip(t["go_rate"], t["opps"])):
    ax.text(r + 0.008, i, f"{r*100:.0f}% (n={o})", va="center", fontsize=7.6)
ax.axvline(league_go, color="#333", ls="--", lw=1.2)
ax.text(league_go, len(t) - 0.5, f" リーグ平均 {league_go*100:.0f}%", fontsize=8.5, color="#333")
ax.set_yticks(range(len(t))); ax.set_yticklabels(t["posteam"], fontsize=8)
ax.set_xlabel("『行く』率（4th & 1-4, 敵陣寄り, 接戦, 2025）")
ax.set_title("③ チーム別 4thダウン積極性（2025）\n緑=平均以上に積極的 / 赤=保守的", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_team_aggressiveness.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: decision map heatmap ----
fig, ax = plt.subplots(figsize=(9.4, 4.8))
g = grid.reindex(index=["1", "2-3", "4-6", "7-10"])
im = ax.imshow(g.values, cmap="RdYlGn", aspect="auto", vmin=0, vmax=1)
ax.set_xticks(range(len(g.columns))); ax.set_xticklabels(g.columns, fontsize=9)
ax.set_yticks(range(len(g.index))); ax.set_yticklabels(g.index, fontsize=10)
for i in range(g.shape[0]):
    for j in range(g.shape[1]):
        v = g.values[i, j]; n = cnt.reindex(index=g.index, columns=g.columns).values[i, j]
        if not np.isnan(v):
            ax.text(j, i, f"{v*100:.0f}%\n(n={int(n)})", ha="center", va="center", fontsize=8.2,
                    color="black")
ax.set_xlabel("フィールド位置（ゴールまでのヤード）"); ax.set_ylabel("必要ヤード")
fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02, label="『行く』率")
ax.set_title(f"④ 意思決定マップ：どこで『行く』か（go率, {res['seasons']}）\n"
             "敵陣＆短ヤードで高く、自陣＆長ヤードでほぼゼロ", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_decision_map.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"plays {len(df):,} | go {len(go):,} | league go-rate(choice) {league_go*100:.0f}%")
print("Conversion:", [(r["togo"], round(r["rate"] * 100)) for r in res["conversion"]])
print("EPA zone:", {d: v["mean_epa"] for d, v in res["epa_zone"].items()})
print("Most aggressive:", [(r["posteam"], round(r["go_rate"] * 100)) for r in res["most_aggressive"][:4]])
print("Charts + results_4th.json written.")
