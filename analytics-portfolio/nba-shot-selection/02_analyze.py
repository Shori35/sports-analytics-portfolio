# -*- coding: utf-8 -*-
"""
02_analyze.py — NBA shot selection & the 3-point revolution.
(1) League shot-mix 2013-14 vs 2025-26 (the shift away from mid-range toward rim+3).
(2) 2025-26 team cross-section: who is most/least "moreyball" and does it help ORtg?
Outputs fig/*.png + data/results_shotsel.json.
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
ORANGE = "#e07a3f"; NAVY = "#1f3b57"; GREY = "#9aa5b1"; TEAL = "#2a9d8f"; RED = "#c0453b"

ZONES = [("リム", "Restricted Area"), ("ペイント", "In The Paint (Non-RA)"),
         ("ミッド", "Mid-Range"), ("コーナー3", "Corner 3"), ("アバブ3", "Above the Break 3")]
Z = [z for z, _ in ZONES]


def league_share(fname):
    df = pd.read_csv(os.path.join(DATA, fname))
    fga = {z: df[f"{src}|FGA"].sum() for z, src in ZONES}
    tot = sum(fga.values())
    return {z: round(100 * fga[z] / tot, 1) for z in Z}, df


sh26, df26 = league_share("shotloc_2025_26.csv")
sh14, _ = league_share("shotloc_2013_14.csv")

# team-level 2025-26 shares + ORtg
adv = pd.read_csv(os.path.join(DATA, "team_adv_2025_26.csv"))
rows = []
for _, r in df26.iterrows():
    fga = {z: r[f"{src}|FGA"] for z, src in ZONES}
    tot = sum(fga.values())
    rows.append({"TEAM_ID": r["TEAM_ID"], "team": r["TEAM_NAME"],
                 **{z: 100 * fga[z] / tot for z in Z}})
team = pd.DataFrame(rows).merge(adv[["TEAM_ID", "OFF_RATING"]], on="TEAM_ID")
team["rim_plus_3"] = team["リム"] + team["コーナー3"] + team["アバブ3"]
team["mid"] = team["ミッド"]
team["three"] = team["コーナー3"] + team["アバブ3"]

r_more, p_more = stats.pearsonr(team["rim_plus_3"], team["OFF_RATING"])
r_mid, p_mid = stats.pearsonr(team["mid"], team["OFF_RATING"])
r_three, p_three = stats.pearsonr(team["three"], team["OFF_RATING"])

res = {
    "league_mix": {"2013-14": sh14, "2025-26": sh26},
    "three_rate_then": round(sh14["コーナー3"] + sh14["アバブ3"], 1),
    "three_rate_now": round(sh26["コーナー3"] + sh26["アバブ3"], 1),
    "mid_rate_then": sh14["ミッド"], "mid_rate_now": sh26["ミッド"],
    "corr_more_ortg": {"r": round(float(r_more), 3), "p": round(float(p_more), 4)},
    "corr_mid_ortg": {"r": round(float(r_mid), 3), "p": round(float(p_mid), 4)},
    "corr_three_ortg": {"r": round(float(r_three), 3), "p": round(float(p_three), 4)},
    "most_moreyball": team.nlargest(5, "rim_plus_3")[["team", "rim_plus_3", "mid", "OFF_RATING"]].round(1).to_dict("records"),
    "least_moreyball": team.nsmallest(5, "rim_plus_3")[["team", "rim_plus_3", "mid", "OFF_RATING"]].round(1).to_dict("records"),
}
with open(os.path.join(DATA, "results_shotsel.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# fig1: league mix then vs now
fig, ax = plt.subplots(figsize=(8.8, 4.8))
x = np.arange(len(Z)); w = 0.38
ax.bar(x - w/2, [sh14[z] for z in Z], w, label="2013-14", color=GREY)
ax.bar(x + w/2, [sh26[z] for z in Z], w, label="2025-26", color=ORANGE)
for i, z in enumerate(Z):
    ax.text(i - w/2, sh14[z], f"{sh14[z]:.0f}", ha="center", va="bottom", fontsize=8)
    ax.text(i + w/2, sh26[z], f"{sh26[z]:.0f}", ha="center", va="bottom", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(Z, fontsize=10)
ax.set_ylabel("全FGAに占める割合 (%)")
ax.set_title("① 3ポイント革命：リーグのシュート構成 2013-14 → 2025-26", fontsize=12.5)
ax.legend(fontsize=10)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_league_shift.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: team rim+3 rate vs ORtg
fig, ax = plt.subplots(figsize=(8.4, 6.0))
ax.scatter(team["rim_plus_3"], team["OFF_RATING"], s=70, color=NAVY, alpha=0.7, edgecolor="w")
b, a = np.polyfit(team["rim_plus_3"], team["OFF_RATING"], 1)
xs = np.linspace(team["rim_plus_3"].min(), team["rim_plus_3"].max(), 50)
ax.plot(xs, a + b * xs, color=ORANGE, lw=2, label=f"r = {r_more:.2f}")
for _, r in team.iterrows():
    nm = r["team"].split()[-1]
    ax.annotate(nm, (r["rim_plus_3"], r["OFF_RATING"]), fontsize=7, xytext=(3, 2), textcoords="offset points")
ax.set_xlabel("リム＋3 の割合 (%)  →モダン/moreyball"); ax.set_ylabel("オフェンス・レーティング (ORtg)")
ax.set_title("② 『モダンなシュート選択』は効率に効くか？", fontsize=12.5)
ax.legend(fontsize=10)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_more_ortg.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: most/least moreyball teams
sub = pd.concat([team.nlargest(8, "rim_plus_3"), team.nsmallest(8, "rim_plus_3")]).drop_duplicates("TEAM_ID")
sub = sub.sort_values("rim_plus_3")
colors = [ORANGE if v >= team["rim_plus_3"].median() else NAVY for v in sub["rim_plus_3"]]
fig, ax = plt.subplots(figsize=(8.6, 6.2))
ax.barh([t.split()[-1] for t in sub["team"]], sub["rim_plus_3"], color=colors)
ax.axvline(team["rim_plus_3"].median(), color=GREY, ls="--", lw=1, label=f"リーグ中央値 {team['rim_plus_3'].median():.0f}%")
for i, (_, r) in enumerate(sub.iterrows()):
    ax.text(r["rim_plus_3"] + 0.2, i, f"{r['rim_plus_3']:.0f}%", va="center", fontsize=8)
ax.set_xlabel("リム＋3 の割合 (%)"); ax.set_title("③ 最も/最も少なく『リム＋3』を撃つチーム", fontsize=12)
ax.set_xlim(team["rim_plus_3"].min() - 3, team["rim_plus_3"].max() + 3); ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_moreyball_rank.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: mid-range rate vs ORtg (does clinging to mid hurt?)
fig, ax = plt.subplots(figsize=(8.4, 5.6))
ax.scatter(team["mid"], team["OFF_RATING"], s=70, color=RED, alpha=0.65, edgecolor="w")
b, a = np.polyfit(team["mid"], team["OFF_RATING"], 1)
xs = np.linspace(team["mid"].min(), team["mid"].max(), 50)
ax.plot(xs, a + b * xs, color=NAVY, lw=2, label=f"r = {r_mid:.2f}")
for _, r in team.iterrows():
    ax.annotate(r["team"].split()[-1], (r["mid"], r["OFF_RATING"]), fontsize=7, xytext=(3, 2), textcoords="offset points")
ax.set_xlabel("ミッドレンジの割合 (%)"); ax.set_ylabel("ORtg")
ax.set_title("④ ミッドレンジ依存 vs 効率", fontsize=12.5); ax.legend(fontsize=10)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_mid_ortg.png"), dpi=150, bbox_inches="tight"); plt.close()

print("league mix 2013-14:", sh14)
print("league mix 2025-26:", sh26)
print(f"3P rate {res['three_rate_then']}% -> {res['three_rate_now']}% | mid {res['mid_rate_then']}% -> {res['mid_rate_now']}%")
print("corr rim+3~ORtg:", res["corr_more_ortg"], "| mid~ORtg:", res["corr_mid_ortg"])
print("most moreyball:", [(r["team"], r["rim_plus_3"]) for r in res["most_moreyball"][:3]])
print("Charts + results_shotsel.json written.")
