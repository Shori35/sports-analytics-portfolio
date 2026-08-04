# -*- coding: utf-8 -*-
"""
02_analyze.py — NPB style: Central vs Pacific, and NPB vs MLB small-ball (2024).
Compare the two Japanese leagues on scoring, power, speed, small-ball (sacrifice bunts) and
strikeouts, then contrast NPB with MLB — NPB is famous for bunting and contact.
Outputs fig/*.png + data/results_style.json.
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
CEN = "#c8102e"; PAC = "#1d4e89"; MLBC = "#0a2342"; GREY = "#9aa5b1"; GREEN = "#2a9d8f"; GOLD = "#e0a100"

npb = pd.read_csv(os.path.join(HERE, "..", "npb-team-efficiency", "data", "npb_teams_2024.csv"))
mlb = pd.read_csv(os.path.join(DATA, "mlb_2024_ref.csv")).iloc[0]

# NPB per-team-game rates
for col, src in [("r_pg", "R"), ("hr_pg", "HR"), ("sb_pg", "SB"), ("sh_pg", "SH")]:
    npb[col] = npb[src] / npb["G"]
npb["k_rate"] = npb["SO"] / npb["PA"]
npb["is_cen"] = npb["league"] == "Central"

def lg_avg(mask, col):
    return float(npb[mask][col].mean())

cen = npb[npb["league"] == "Central"]; pac = npb[npb["league"] == "Pacific"]
# MLB per-team-game
mlb_g = mlb["gamesPlayed"]
mlb_rates = {"sh_pg": mlb["sacBunts"] / mlb_g, "sb_pg": mlb["stolenBases"] / mlb_g,
             "hr_pg": mlb["homeRuns"] / mlb_g, "r_pg": mlb["runs"] / mlb_g, "k_rate": mlb["strikeOuts"] / mlb["plateAppearances"]}

METRICS = [("r_pg", "得点/試合"), ("hr_pg", "本塁打/試合"), ("sb_pg", "盗塁/試合"),
           ("sh_pg", "犠打/試合"), ("k_rate", "三振率")]
res = {
    "season": 2024,
    "central": {lab: round(cen[m].mean(), 3) for m, lab in METRICS},
    "pacific": {lab: round(pac[m].mean(), 3) for m, lab in METRICS},
    "mlb": {lab: round(mlb_rates[m], 3) for m, lab in METRICS},
    "npb_sh_pg": round(npb["sh_pg"].mean(), 3), "mlb_sh_pg": round(mlb_rates["sh_pg"], 3),
    "sh_ratio": round(npb["sh_pg"].mean() / mlb_rates["sh_pg"], 1),
}
with open(os.path.join(DATA, "results_style.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: Central vs Pacific style (grouped, normalized to show all on one axis) ----
fig, ax = plt.subplots(figsize=(9.6, 5.6))
labs = [lab for _, lab in METRICS]
x = np.arange(len(labs)); w = 0.38
cvals = [cen[m].mean() for m, _ in METRICS]; pvals = [pac[m].mean() for m, _ in METRICS]
# scale k_rate (x10 to be visible alongside counts) — annotate real values
disp_c = [v * 10 if m == "k_rate" else v for v, (m, _) in zip(cvals, METRICS)]
disp_p = [v * 10 if m == "k_rate" else v for v, (m, _) in zip(pvals, METRICS)]
# use raw values but on log-ish? simpler: separate scale not ideal. Use grouped with value labels, sqrt? -> keep raw, r_pg dominates.
# better: plot each metric as ratio Pacific/Central-1? Let's do side-by-side raw with labels; r_pg large so split axis:
ax.bar(x - w/2, cvals, w, color=CEN, label="セ・リーグ")
ax.bar(x + w/2, pvals, w, color=PAC, label="パ・リーグ")
for i, (c, p, (m, _)) in enumerate(zip(cvals, pvals, METRICS)):
    fmt = "{:.3f}" if m == "k_rate" else "{:.2f}"
    ax.text(i - w/2, c, fmt.format(c), ha="center", va="bottom", fontsize=7.5)
    ax.text(i + w/2, p, fmt.format(p), ha="center", va="bottom", fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=10)
ax.set_yscale("log"); ax.set_ylabel("値（対数軸, 指標で単位が異なる）")
ax.legend(fontsize=10)
ax.set_title("① セ・リーグ vs パ・リーグ スタイル（NPB 2024, チーム平均/試合）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_cen_pac.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: NPB vs MLB small-ball (sacrifice bunts + steals per game) ----
fig, ax = plt.subplots(1, 2, figsize=(11, 5.0))
grp = ["セ・リーグ", "パ・リーグ", "MLB"]
sh = [cen["sh_pg"].mean(), pac["sh_pg"].mean(), mlb_rates["sh_pg"]]
sb = [cen["sb_pg"].mean(), pac["sb_pg"].mean(), mlb_rates["sb_pg"]]
ax[0].bar(grp, sh, color=[CEN, PAC, MLBC])
for i, v in enumerate(sh):
    ax[0].text(i, v + 0.01, f"{v:.2f}", ha="center", fontsize=11, fontweight="bold")
ax[0].set_title(f"犠打(バント)/試合 ―― NPBはMLBの約{res['sh_ratio']:.0f}倍", fontsize=11.5)
ax[0].set_ylabel("犠打/試合")
ax[1].bar(grp, sb, color=[CEN, PAC, MLBC])
for i, v in enumerate(sb):
    ax[1].text(i, v + 0.01, f"{v:.2f}", ha="center", fontsize=11, fontweight="bold")
ax[1].set_title("盗塁/試合", fontsize=11.5); ax[1].set_ylabel("盗塁/試合")
fig.suptitle("② スモールベースボール：NPB vs MLB（2024）", fontsize=13, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_npb_vs_mlb.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: power vs speed by team ----
fig, ax = plt.subplots(figsize=(9.0, 6.6))
for _, r in npb.iterrows():
    c = CEN if r["is_cen"] else PAC
    ax.scatter(r["hr_pg"], r["sb_pg"], s=90, color=c, alpha=0.8, edgecolor="white", lw=0.6, zorder=3)
    ax.annotate(r["team"], (r["hr_pg"], r["sb_pg"]), fontsize=8, xytext=(5, 3), textcoords="offset points")
ax.scatter(mlb_rates["hr_pg"], mlb_rates["sb_pg"], s=160, color=MLBC, marker="*", edgecolor="white", zorder=4)
ax.annotate("MLB平均", (mlb_rates["hr_pg"], mlb_rates["sb_pg"]), fontsize=9, fontweight="bold", xytext=(6, 3), textcoords="offset points")
ax.set_xlabel("本塁打/試合（パワー）→"); ax.set_ylabel("盗塁/試合（スピード）→")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=CEN, label="セ・リーグ"), Patch(color=PAC, label="パ・リーグ")], loc="upper right", fontsize=9)
ax.set_title("③ パワー vs スピード（チーム別, ★=MLB平均）\nNPBはMLBよりパワーに乏しく、走塁を多用", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_power_speed.png"), dpi=150, bbox_inches="tight"); plt.close()

print("Central:", res["central"]); print("Pacific:", res["pacific"]); print("MLB:", res["mlb"])
print(f"Sac bunts/game: NPB {res['npb_sh_pg']} vs MLB {res['mlb_sh_pg']} (x{res['sh_ratio']})")
print("Charts + results_style.json written.")
