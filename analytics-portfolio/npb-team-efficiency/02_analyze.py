# -*- coding: utf-8 -*-
"""
02_analyze.py — NPB 2024 team efficiency & Pythagorean (luck vs skill).
Expected win% = R^k/(R^k+RA^k); the gap to actual record is luck. Also offense/defense run rates,
Central vs Pacific coloring. Outputs fig/*.png + data/results_npb.json.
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
CEN = "#c8102e"; PAC = "#1d4e89"; GREY = "#9aa5b1"; GREEN = "#2a9d8f"; RED = "#c8102e"
K = 1.83

d = pd.read_csv(os.path.join(DATA, "npb_teams_2024.csv"))
d["dec"] = d["W"] + d["L"]
d["win_pct"] = d["W"] / d["dec"]
d["pyth_pct"] = d["R"] ** K / (d["R"] ** K + d["RA"] ** K)
d["exp_W"] = (d["pyth_pct"] * d["dec"]).round(1)
d["luck_W"] = (d["W"] - d["exp_W"]).round(1)
d["run_diff"] = d["R"] - d["RA"]
d["r_pg"] = d["R"] / d["G"]; d["ra_pg"] = d["RA"] / d["G"]
r_rd = float(np.corrcoef(d["run_diff"], d["W"])[0, 1])
mae = float((d["W"] - d["exp_W"]).abs().mean())
d = d.sort_values("luck_W", ascending=False).reset_index(drop=True)

res = {
    "season": 2024, "k": K, "corr_rundiff_wins": round(r_rd, 3), "pyth_mae": round(mae, 2),
    "luckiest": d.head(3)[["team", "league", "W", "exp_W", "luck_W"]].to_dict("records"),
    "unluckiest": d.tail(3)[["team", "league", "W", "exp_W", "luck_W"]].to_dict("records"),
    "best_rundiff": d.sort_values("run_diff", ascending=False).head(3)[["team", "league", "run_diff", "W"]].to_dict("records"),
}
with open(os.path.join(DATA, "results_npb.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def col(lg):
    return CEN if lg == "Central" else PAC


# ---- fig1: actual vs Pythagorean win% ----
fig, ax = plt.subplots(figsize=(8.8, 7.4))
lo, hi = 0.30, 0.70
ax.plot([lo, hi], [lo, hi], color=GREY, lw=1.6, ls="--", label="運ゼロ（対角線）")
for _, r in d.iterrows():
    ax.scatter(r["pyth_pct"], r["win_pct"], s=120, color=col(r["league"]), alpha=0.8, edgecolor="white", lw=0.6, zorder=3)
    ax.annotate(f"{r['team']} ({r['luck_W']:+.0f})", (r["pyth_pct"], r["win_pct"]), fontsize=8,
                xytext=(5, 3), textcoords="offset points")
ax.text(lo + 0.01, hi - 0.02, "対角線より上＝\n得失点以上に勝った（幸運）", fontsize=8.5, color="#1f7a6f", va="top")
ax.set_xlabel(f"ピタゴラス期待勝率（R^{K}/(R^{K}+RA^{K})）"); ax.set_ylabel("実際の勝率")
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=CEN, label="セ・リーグ"), Patch(color=PAC, label="パ・リーグ")], loc="lower right", fontsize=9)
ax.set_title(f"① NPB 2024 実際 vs 期待勝率（12球団）\n得失点差↔勝利 相関 r={r_rd:.2f} ―― 大半は得失点で説明できる", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_pyth.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: luck ranking ----
dd = d.sort_values("luck_W")
fig, ax = plt.subplots(figsize=(8.6, 6.0))
cols = [GREEN if v > 0 else RED for v in dd["luck_W"]]
ax.barh(range(len(dd)), dd["luck_W"], color=cols)
for i, (v, w, e) in enumerate(zip(dd["luck_W"], dd["W"], dd["exp_W"])):
    ax.text(v + (0.1 if v >= 0 else -0.1), i, f"{v:+.1f} ({w}勝 vs 期待{e:.0f})", va="center",
            ha="left" if v >= 0 else "right", fontsize=8)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(dd))); ax.set_yticklabels([f"{t} ({l[0]})" for t, l in zip(dd["team"], dd["league"])], fontsize=8.5)
ax.set_xlabel("運（実勝 − 期待勝）"); mx = max(abs(dd["luck_W"].min()), abs(dd["luck_W"].max()))
ax.set_xlim(-mx * 1.8, mx * 1.8)
ax.set_title("② 幸運 vs 不運の球団（NPB 2024）\n緑=得失点以上に勝った／赤=不運", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_luck.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: offense vs defense (runs/game) ----
fig, ax = plt.subplots(figsize=(8.8, 7.0))
lgR = d["r_pg"].mean()
ax.axvline(lgR, color=GREY, lw=1, ls="--"); ax.axhline(d["ra_pg"].mean(), color=GREY, lw=1, ls="--")
for _, r in d.iterrows():
    ax.scatter(r["r_pg"], r["ra_pg"], s=(r["W"] * 3), color=col(r["league"]), alpha=0.8, edgecolor="white", lw=0.6, zorder=3)
    ax.annotate(r["team"], (r["r_pg"], r["ra_pg"]), fontsize=8, xytext=(5, 3), textcoords="offset points")
ax.invert_yaxis()
ax.set_xlabel("得点/試合 → 良い"); ax.set_ylabel("← 良い 失点/試合")
ax.text(ax.get_xlim()[1], ax.get_ylim()[1], "強い\n(攻守良)", ha="right", va="top", fontsize=9, color=GREEN, fontweight="bold")
ax.set_title("③ 攻守の効率（円=勝利数）―― 得点力 vs 失点抑止\n右上ほど強い（セ=赤/パ=青）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_off_def.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"corr(runDiff,W)={r_rd:.2f} | Pyth MAE={mae:.2f}")
print("Luckiest:", [(r["team"], r["luck_W"]) for r in res["luckiest"]])
print("Best run diff:", [(r["team"], r["run_diff"]) for r in res["best_rundiff"]])
print("Charts + results_npb.json written.")
