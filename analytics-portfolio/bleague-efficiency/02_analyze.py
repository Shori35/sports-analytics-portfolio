# -*- coding: utf-8 -*-
"""
02_analyze.py — B.League 2025-26 league-wide team efficiency.
Offensive/defensive rating map, net-efficiency ranking, and what drives good offense (shooting).
Kyoto Hannaryz is highlighted (ties to the team deep-dive module). Outputs fig/*.png + data/results_bl.json.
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
NAVY = "#1d4e89"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#e0a100"; GREY = "#9aa5b1"; KYO = "#6a1b9a"

d = pd.read_csv(os.path.join(DATA, "bleague_advanced.csv"))
for c in ["ORtg", "DRtg", "eDiff", "Pace", "TS%", "eFG%", "TOV%", "ORB%"]:
    if c in d.columns:
        d[c] = pd.to_numeric(d[c], errors="coerce")
d["is_kyo"] = d["Team"].str.contains("Kyoto", case=False, na=False)
d = d.sort_values("eDiff", ascending=False).reset_index(drop=True)
lgO, lgD = d["ORtg"].mean(), d["DRtg"].mean()
r_ts = float(np.corrcoef(d["TS%"], d["ORtg"])[0, 1])

res = {
    "season": "2025-26", "n": int(len(d)), "lg_ORtg": round(lgO, 1), "lg_DRtg": round(lgD, 1),
    "corr_ts_ortg": round(r_ts, 3),
    "top": d.head(5)[["Team", "ORtg", "DRtg", "eDiff", "Pace"]].round(1).to_dict("records"),
    "bottom": d.tail(3)[["Team", "ORtg", "DRtg", "eDiff"]].round(1).to_dict("records"),
    "kyoto": d[d["is_kyo"]][["Team", "ORtg", "DRtg", "eDiff", "Pace", "TS%", "TOV%"]].round(2).to_dict("records"),
}
with open(os.path.join(DATA, "results_bl.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def sh(t):
    return str(t).replace(" Crane Thunders", "").replace(" Diamond Dolphins", "").split()[-1] if not str(t).startswith("Kyoto") else "Kyoto"


# ---- fig1: efficiency map ----
fig, ax = plt.subplots(figsize=(9.8, 7.6))
ax.axvline(lgO, color=GREY, lw=1, ls="--"); ax.axhline(lgD, color=GREY, lw=1, ls="--")
for _, r in d.iterrows():
    c = KYO if r["is_kyo"] else (GREEN if r["eDiff"] > 0 else RED)
    ax.scatter(r["ORtg"], r["DRtg"], s=140 if r["is_kyo"] else 70, color=c,
               alpha=0.9 if r["is_kyo"] else 0.6, edgecolor="black" if r["is_kyo"] else "white",
               lw=1.4 if r["is_kyo"] else 0.4, zorder=4 if r["is_kyo"] else 2)
    if r["is_kyo"] or abs(r["eDiff"]) >= d["eDiff"].abs().quantile(0.75):
        ax.annotate(sh(r["Team"]), (r["ORtg"], r["DRtg"]), fontsize=7.8,
                    fontweight="bold" if r["is_kyo"] else "normal",
                    color=KYO if r["is_kyo"] else "#333", xytext=(4, 3), textcoords="offset points")
ax.invert_yaxis()
ax.set_xlabel("オフェンス効率 ORtg（100poss得点）→ 良い"); ax.set_ylabel("← 良い ディフェンス効率 DRtg")
ax.text(ax.get_xlim()[1], ax.get_ylim()[1], "強い\n(攻守良)", ha="right", va="top", fontsize=9, color=GREEN, fontweight="bold")
ax.set_title(f"① B.League 2025-26 攻守効率マップ（{res['n']}チーム）\n"
             "右上ほど強い。紫=京都ハンナリーズ", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_map.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: net efficiency ranking ----
dd = d.sort_values("eDiff")
fig, ax = plt.subplots(figsize=(8.8, 8.4))
cols = [KYO if k else (GREEN if v > 0 else RED) for k, v in zip(dd["is_kyo"], dd["eDiff"])]
ax.barh(range(len(dd)), dd["eDiff"], color=cols)
for i, v in enumerate(dd["eDiff"]):
    ax.text(v + (0.2 if v >= 0 else -0.2), i, f"{v:+.1f}", va="center", ha="left" if v >= 0 else "right", fontsize=7.6)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(dd))); ax.set_yticklabels(dd["Team"], fontsize=7.4)
for tick, k in zip(ax.get_yticklabels(), dd["is_kyo"]):
    if k:
        tick.set_color(KYO); tick.set_fontweight("bold")
ax.set_xlabel("ネット効率 eDiff（ORtg − DRtg）")
ax.set_title("② ネット効率ランキング（紫=京都）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_ranking.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: shooting drives offense (TS% vs ORtg) ----
fig, ax = plt.subplots(figsize=(9.2, 6.2))
lr = stats.linregress(d["TS%"], d["ORtg"])
xs = np.linspace(d["TS%"].min(), d["TS%"].max(), 30)
ax.plot(xs, lr.intercept + lr.slope * xs, color=GREY, lw=2, ls="--", label=f"回帰 (r={r_ts:.2f})")
for _, r in d.iterrows():
    c = KYO if r["is_kyo"] else NAVY
    ax.scatter(r["TS%"], r["ORtg"], s=120 if r["is_kyo"] else 55, color=c, alpha=0.85 if r["is_kyo"] else 0.6,
               edgecolor="black" if r["is_kyo"] else "white", lw=1.2 if r["is_kyo"] else 0.4, zorder=3)
    if r["is_kyo"]:
        ax.annotate("京都", (r["TS%"], r["ORtg"]), fontsize=9, fontweight="bold", color=KYO, xytext=(5, 3), textcoords="offset points")
ax.set_xlabel("TS%（真の得点効率）"); ax.set_ylabel("オフェンス効率 ORtg")
ax.legend(fontsize=9)
ax.set_title(f"③ シュート効率がオフェンスを決める（TS% ↔ ORtg, r={r_ts:.2f}）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_ts_ortg.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"teams {len(d)} | lg ORtg {lgO:.1f} DRtg {lgD:.1f} | r(TS,ORtg)={r_ts:.2f}")
print("Top:", [(r["Team"], r["eDiff"]) for r in res["top"][:3]])
print("Kyoto:", res["kyoto"])
print("Charts + results_bl.json written.")
