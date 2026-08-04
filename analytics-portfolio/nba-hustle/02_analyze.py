# -*- coding: utf-8 -*-
"""
02_analyze.py — NBA 2024-25 hustle index (intangibles).
Z-score six effort metrics (deflections, contested shots, loose balls, charges, screen assists,
box-outs) into a composite "hustle index", show category leaders, and split perimeter hustle
(deflections/loose balls) from interior hustle (screens/box-outs). Outputs fig/*.png + data/results_hustle.json.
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

CORE = {"DEFLECTIONS": "ディフレクション", "CONTESTED_SHOTS": "コンテスト", "LOOSE_BALLS_RECOVERED": "ルーズボール",
        "CHARGES_DRAWN": "チャージ誘発", "SCREEN_ASSISTS": "スクリーンアシスト", "BOX_OUTS": "ボックスアウト"}

d = pd.read_csv(os.path.join(DATA, "hustle_2024_25.csv"))
d = d[(d["G"] >= 40) & (d["MIN"] >= 15)].copy()
for c in CORE:
    d["z_" + c] = (d[c] - d[c].mean()) / d[c].std()
d["hustle_index"] = d[["z_" + c for c in CORE]].sum(axis=1)
d["perimeter"] = d["z_DEFLECTIONS"] + d["z_LOOSE_BALLS_RECOVERED"] + d["z_CHARGES_DRAWN"]
d["interior"] = d["z_SCREEN_ASSISTS"] + d["z_BOX_OUTS"] + d["z_CONTESTED_SHOTS"]
d = d.sort_values("hustle_index", ascending=False).reset_index(drop=True)


def last(n):
    toks = [t for t in str(n).replace(".", "").split() if t not in {"Jr", "Sr", "II", "III", "IV"}]
    return toks[-1] if toks else str(n)


res = {
    "season": "2024-25", "n": int(len(d)),
    "top_index": d.head(12)[["PLAYER_NAME", "TEAM_ABBREVIATION", "hustle_index", "DEFLECTIONS", "SCREEN_ASSISTS", "BOX_OUTS", "CONTESTED_SHOTS"]].round(2).to_dict("records"),
    "leaders": {CORE[c]: d.nlargest(3, c)[["PLAYER_NAME", c]].round(1).to_dict("records") for c in CORE},
}
with open(os.path.join(DATA, "results_hustle.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: hustle index leaders ----
top = d.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.2, 7.0))
ax.barh(range(len(top)), top["hustle_index"], color=NAVY)
for i, v in enumerate(top["hustle_index"]):
    ax.text(v + 0.1, i, f"{v:.1f}", va="center", fontsize=8.5)
ax.set_yticks(range(len(top))); ax.set_yticklabels([f"{last(n)} ({t})" for n, t in zip(top["PLAYER_NAME"], top["TEAM_ABBREVIATION"])], fontsize=8.5)
ax.set_xlabel("ハッスル指数（6項目の標準化スコア合計）")
ax.set_title(f"① ハッスル指数 上位15（NBA 2024-25, ≥40試合・≥15分の{res['n']}人）\n"
             "ディフレクション+コンテスト+ルーズボール+チャージ+スクリーン+ボックスアウト", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_index.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: perimeter vs interior hustle ----
fig, ax = plt.subplots(figsize=(9.6, 7.0))
ax.axhline(0, color=GREY, lw=1, ls="--"); ax.axvline(0, color=GREY, lw=1, ls="--")
sc = ax.scatter(d["perimeter"], d["interior"], s=40, c=d["hustle_index"], cmap="YlOrRd", alpha=0.8, edgecolor="white", lw=0.4)
lab = set(d.head(10).index) | set(d.nlargest(4, "perimeter").index) | set(d.nlargest(4, "interior").index)
for i, r in d.iterrows():
    if i in lab:
        ax.annotate(last(r["PLAYER_NAME"]), (r["perimeter"], r["interior"]), fontsize=7.8, xytext=(4, 3), textcoords="offset points")
fig.colorbar(sc, ax=ax, fraction=0.035, pad=0.02, label="総合ハッスル指数")
ax.set_xlabel("ペリメーター系（ディフレクション+ルーズボール+チャージ）→")
ax.set_ylabel("インテリア系（スクリーン+ボックスアウト+コンテスト）→")
ax.set_title("② ハッスルのタイプ：ガード型 vs ビッグ型\n右上＝両方こなす究極のハッスルマン", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_type.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: category leaders (2x3 small multiples) ----
fig, axes = plt.subplots(2, 3, figsize=(12, 6.4))
for ax, c in zip(axes.flat, CORE):
    lead = d.nlargest(5, c).iloc[::-1]
    ax.barh(range(5), lead[c], color=GREEN)
    for i, v in enumerate(lead[c]):
        ax.text(v, i, f" {v:.1f}", va="center", fontsize=8)
    ax.set_yticks(range(5)); ax.set_yticklabels([last(n) for n in lead["PLAYER_NAME"]], fontsize=8)
    ax.set_title(CORE[c], fontsize=10.5)
    ax.tick_params(axis="x", labelsize=7)
fig.suptitle("③ 項目別リーダー（1試合あたり）―― ハッスルは役割で分業される", fontsize=13, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_categories.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"players {len(d)}")
print("Hustle index top:", [(last(r["PLAYER_NAME"]), r["hustle_index"]) for r in res["top_index"][:5]])
print("Charts + results_hustle.json written.")
