# -*- coding: utf-8 -*-
"""
08_analyze_euro2024.py — Comprehensive GOAL analysis for UEFA Euro 2024.
Answers: WHEN goals are scored (timing), WHERE from (pitch location / inside-box),
HOW (open play vs set piece, body part), and each team's SET-PIECE reliance.

Outputs fig/fig1-5 and data/results_euro.json (consumed by the report).
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, Arc, Circle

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

NAVY = "#1f3b57"; ORANGE = "#e07a3f"; TEAL = "#2a9d8f"; GREY = "#9aa5b1"
RED = "#c0453b"; GOLD = "#e0a63f"; PURPLE = "#6a4c93"

df = pd.read_csv(os.path.join(DATA, "euro2024_shots.csv"))
df["xg"] = pd.to_numeric(df["xg"], errors="coerce").fillna(0.0)
g = df[df["goal"] == 1].copy()          # goals scored from shots


# ---- situation classification (open play vs set piece) ----
def situation(row):
    if row["shot_type"] == "Penalty":
        return "ペナルティ"
    if row["play_pattern"] == "From Corner":
        return "コーナー"
    if row["play_pattern"] == "From Free Kick":
        return "フリーキック"
    return "オープンプレー"


g["situation"] = g.apply(situation, axis=1)
SETPIECE = {"ペナルティ", "コーナー", "フリーキック"}
g["is_setpiece"] = g["situation"].isin(SETPIECE)

res = {}
res["tournament"] = {
    "matches": int(df["match_id"].nunique()),
    "shot_goals": int(len(g)),
    "total_shots": int(len(df)),
    "xg_total": round(float(df["xg"].sum()), 1),
    "conv": round(len(g) / len(df), 3),
    "note_owngoals": 10,   # 117 official - 107 shot goals = ~10 own goals (not shots)
}

# ---- WHEN: timing ----
def bucket(row):
    p, m = row["period"], row["minute"]
    if p == 1:
        return "1-15" if m <= 15 else ("16-30" if m <= 30 else ("31-45" if m <= 45 else "45+"))
    if p == 2:
        return "46-60" if m <= 60 else ("61-75" if m <= 75 else ("76-90" if m <= 90 else "90+"))
    return "延長"


ORDER = ["1-15", "16-30", "31-45", "45+", "46-60", "61-75", "76-90", "90+", "延長"]
g["bucket"] = g.apply(bucket, axis=1)
timing = g["bucket"].value_counts().reindex(ORDER).fillna(0).astype(int)
res["timing"] = timing.to_dict()
res["avg_minute"] = round(float(g["minute"].mean()), 1)
res["second_half_pct"] = round(float((g["period"] >= 2).mean()), 3)
res["late_75plus_pct"] = round(float((g["minute"] >= 75).mean()), 3)

# ---- WHERE: location ----
# StatsBomb pitch 120x80; goal at x=120. Penalty area x>=102 & 18<=y<=62; 6-yd x>=114 & 30<=y<=50
gl = g.dropna(subset=["x", "y"]).copy()
in_box = (gl["x"] >= 102) & (gl["y"].between(18, 62))
in_six = (gl["x"] >= 114) & (gl["y"].between(30, 50))
res["loc"] = {
    "n_located": int(len(gl)),
    "in_box_pct": round(float(in_box.mean()), 3),
    "in_six_pct": round(float(in_six.mean()), 3),
    "outside_box_pct": round(float((~in_box).mean()), 3),
    "avg_dist_yd": round(float(np.sqrt((120 - gl["x"])**2 + (40 - gl["y"])**2).mean()), 1),
}

# ---- HOW: situation & body part ----
res["situation"] = g["situation"].value_counts().to_dict()
res["setpiece_pct"] = round(float(g["is_setpiece"].mean()), 3)
bp_map = {"Right Foot": "右足", "Left Foot": "左足", "Head": "ヘディング", "Other": "その他"}
g["bp_jp"] = g["body_part"].map(bp_map).fillna("その他")
res["body_part"] = g["bp_jp"].value_counts().to_dict()
res["header_pct"] = round(float((g["bp_jp"] == "ヘディング").mean()), 3)

# ---- per-team set-piece reliance ----
team = g.groupby("team").agg(goals=("goal", "size"),
                             sp=("is_setpiece", "sum")).reset_index()
team["sp_pct"] = team["sp"] / team["goals"]
team = team.sort_values(["sp_pct", "goals"], ascending=[False, False])
res["team_setpiece"] = team.to_dict("records")

# ================================================================ CHARTS
# fig1: timing
fig, ax = plt.subplots(figsize=(8.6, 4.2))
bars = ax.bar(range(len(ORDER)), [timing[b] for b in ORDER],
              color=[NAVY if "延長" not in b else GREY for b in ORDER])
# color second half differently
for i, b in enumerate(ORDER):
    if b in {"46-60", "61-75", "76-90", "90+"}:
        bars[i].set_color(ORANGE)
    elif b == "延長":
        bars[i].set_color(GREY)
ax.set_xticks(range(len(ORDER))); ax.set_xticklabels(ORDER)
ax.set_ylabel("得点数")
ax.set_title(f"いつ入るか：得点の時間帯分布（平均 {res['avg_minute']}分）\n"
             f"紺=前半 / 橙=後半 / 灰=延長　後半に {res['second_half_pct']*100:.0f}%、"
             f"75分以降に {res['late_75plus_pct']*100:.0f}%", fontsize=11)
for i, b in enumerate(ORDER):
    if timing[b] > 0:
        ax.text(i, timing[b] + 0.3, str(timing[b]), ha="center", fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_timing.png"), dpi=150,
                                bbox_inches="tight"); plt.close()


# fig2: goal locations on attacking third
def draw_pitch(ax):
    # attacking third: x 78..120 horizontal, y 0..80 vertical; goal at x=120
    ax.add_patch(Rectangle((78, 0), 42, 80, fill=False, ec="#555", lw=1.2))
    ax.add_patch(Rectangle((102, 18), 18, 44, fill=False, ec="#555", lw=1.2))   # penalty area
    ax.add_patch(Rectangle((114, 30), 6, 20, fill=False, ec="#555", lw=1.2))    # 6-yd
    ax.add_patch(Rectangle((120, 36), 0.6, 8, fill=True, color="#333"))         # goal
    ax.add_patch(Circle((108, 40), 0.4, color="#555"))                          # pen spot
    ax.add_patch(Arc((108, 40), 20, 20, angle=0, theta1=128, theta2=232, color="#555", lw=1.2))
    ax.set_xlim(78, 122); ax.set_ylim(-2, 82); ax.axis("off"); ax.set_aspect("equal")


fig, ax = plt.subplots(figsize=(7.6, 6.2))
draw_pitch(ax)
colors = {"オープンプレー": NAVY, "コーナー": TEAL, "フリーキック": GOLD, "ペナルティ": RED}
for sit, c in colors.items():
    sub = gl[gl["situation"] == sit]
    ax.scatter(sub["x"], sub["y"], s=42, color=c, alpha=0.75, edgecolor="w",
               linewidth=0.5, label=f"{sit} ({len(sub)})")
ax.legend(loc="lower left", fontsize=8.5, framealpha=0.9)
ax.set_title(f"どこから入るか：得点の位置（PA内 {res['loc']['in_box_pct']*100:.0f}%）",
             fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_locations.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

# fig3: how scored — situation (left) + body part (right)
fig, ax = plt.subplots(1, 2, figsize=(9.4, 4.2))
sit_order = ["オープンプレー", "コーナー", "フリーキック", "ペナルティ"]
sit_vals = [res["situation"].get(s, 0) for s in sit_order]
sit_col = [NAVY, TEAL, GOLD, RED]
ax[0].bar(sit_order, sit_vals, color=sit_col)
for i, v in enumerate(sit_vals):
    ax[0].text(i, v + 0.5, f"{v}\n({v/len(g)*100:.0f}%)", ha="center", fontsize=8.5)
ax[0].set_ylim(0, max(sit_vals) * 1.25)
ax[0].set_title(f"状況別（セットプレー {res['setpiece_pct']*100:.0f}%）", fontsize=11)
ax[0].set_ylabel("得点数")
bp_order = ["右足", "左足", "ヘディング", "その他"]
bp_vals = [res["body_part"].get(b, 0) for b in bp_order]
ax[1].bar(bp_order, bp_vals, color=[NAVY, "#3d6a94", PURPLE, GREY])
for i, v in enumerate(bp_vals):
    ax[1].text(i, v + 0.5, f"{v}\n({v/len(g)*100:.0f}%)", ha="center", fontsize=8.5)
ax[1].set_ylim(0, max(bp_vals) * 1.25)
ax[1].set_title(f"部位別（ヘディング {res['header_pct']*100:.0f}%）", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_howscored.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

# fig4: set-piece reliance per team (teams with >=3 goals)
tt = team[team["goals"] >= 3].sort_values("sp_pct", ascending=True)
fig, ax = plt.subplots(figsize=(8.4, 6.4))
bars = ax.barh(tt["team"], tt["sp_pct"] * 100, color=TEAL)
ax.axvline(res["setpiece_pct"] * 100, color=RED, ls="--", lw=1.2,
           label=f"大会平均 {res['setpiece_pct']*100:.0f}%")
for y, (_, r) in enumerate(tt.iterrows()):
    ax.text(r["sp_pct"] * 100 + 1, y, f"{r['sp_pct']*100:.0f}% ({int(r['sp'])}/{int(r['goals'])})",
            va="center", fontsize=8)
ax.set_xlabel("セットプレー得点の割合（%）")
ax.set_title("チーム別 セットプレー依存度（3得点以上のチーム）", fontsize=12)
ax.legend(fontsize=9, loc="lower right")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_setpiece_team.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

# fig5: xG of goals by situation (are set-piece goals lower-xG / harder?) + distance hist
fig, ax = plt.subplots(1, 2, figsize=(9.4, 4.0))
box = [g[g["situation"] == s]["xg"].values for s in sit_order]
bp = ax[0].boxplot(box, tick_labels=sit_order, patch_artist=True, showmeans=True)
for patch, c in zip(bp["boxes"], sit_col):
    patch.set_facecolor(c); patch.set_alpha(0.55)
ax[0].set_ylabel("得点時のxG"); ax[0].set_title("状況別 得点のxG分布", fontsize=10.5)
dist = np.sqrt((120 - gl["x"])**2 + (40 - gl["y"])**2)
ax[1].hist(dist, bins=np.arange(0, 40, 3), color=NAVY, alpha=0.8)
ax[1].axvline(18, color=RED, ls="--", lw=1, label="≒PAライン(18yd)")
ax[1].set_xlabel("ゴールからの距離（ヤード）"); ax[1].set_ylabel("得点数")
ax[1].set_title(f"得点の距離分布（平均 {res['loc']['avg_dist_yd']}yd）", fontsize=10.5)
ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_xg_distance.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

with open(os.path.join(DATA, "results_euro.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

print("tournament:", res["tournament"])
print("avg minute:", res["avg_minute"], "| 2nd half%:", res["second_half_pct"],
      "| 75+%:", res["late_75plus_pct"])
print("location:", res["loc"])
print("situation:", res["situation"], "| setpiece%:", res["setpiece_pct"])
print("body_part:", res["body_part"], "| header%:", res["header_pct"])
print("top set-piece teams:", [(r["team"], round(r["sp_pct"], 2), int(r["goals"]))
                               for r in res["team_setpiece"][:6]])
print("Charts + results_euro.json written.")
