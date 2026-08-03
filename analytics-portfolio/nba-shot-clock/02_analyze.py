# -*- coding: utf-8 -*-
"""
02_analyze.py — NBA shot-clock usage index (2024-25), teams + superstars.
Weight each shot-clock range by its midpoint seconds to get a single "shot-clock index" =
average seconds left when a team/player shoots (higher = plays early/fast, lower = holds the
ball late). Also: FG% by clock range (rushed late shots), and which stars are late-clock creators.
Outputs fig/*.png + data/results_clock.json.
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
# shot-clock range -> midpoint seconds remaining
MID = {"24-22": 23.0, "22-18 Very Early": 20.0, "18-15 Early": 16.5,
       "15-7 Average": 11.0, "7-4 Late": 5.5, "4-0 Very Late": 2.0}
ORDER = list(MID.keys())
LATE = ["7-4 Late", "4-0 Very Late"]; EARLY = ["24-22", "22-18 Very Early"]
JP = {"24-22": "24-22", "22-18 Very Early": "22-18\n(超早)", "18-15 Early": "18-15\n(早)",
      "15-7 Average": "15-7\n(標準)", "7-4 Late": "7-4\n(遅)", "4-0 Very Late": "4-0\n(超遅)"}


def index_table(df, key, name):
    tot = df.groupby(key)["FGA"].sum().rename("FGA_total")
    piv = df.pivot_table(index=key, columns="clock_range", values="FGA", aggfunc="sum").fillna(0)
    piv = piv.reindex(columns=ORDER, fill_value=0)
    share = piv.div(piv.sum(axis=1), axis=0)
    idx = (share * pd.Series(MID)).sum(axis=1)               # avg seconds left = shot-clock index
    late = share[LATE].sum(axis=1); early = share[EARLY].sum(axis=1)
    nm = df.groupby(key)[name].first()
    out = pd.DataFrame({"name": nm, "sc_index": idx, "late_share": late, "early_share": early,
                        "FGA": tot})
    return out, share


t = pd.read_csv(os.path.join(DATA, "team_shotclock.csv"))
p = pd.read_csv(os.path.join(DATA, "player_shotclock.csv"))
p = p.rename(columns={"PLAYER_LAST_TEAM_ABBREVIATION": "TEAM"})

team_idx, team_share = index_table(t, "TEAM_ID", "TEAM_NAME")
team_idx = team_idx.sort_values("sc_index", ascending=False)

# superstars: high-volume players (total FGA across ranges)
pt = p.groupby("PLAYER_ID").agg(FGA=("FGA", "sum"), name=("PLAYER_NAME", "first"),
                                team=("TEAM", "first"), gp=("GP", "max")).reset_index()
stars = pt[pt["FGA"] >= 700]["PLAYER_ID"]                    # high-usage shooters
pl_idx, _ = index_table(p[p["PLAYER_ID"].isin(stars)], "PLAYER_ID", "PLAYER_NAME")
pl_idx["team"] = p.groupby("PLAYER_ID")["TEAM"].first()
pl_idx = pl_idx.sort_values("sc_index")

# league FG% (eFG for players / FG for team) by clock range
tfg = t.groupby("clock_range").apply(lambda x: x["FGM"].sum() / x["FGA"].sum()).reindex(ORDER)
tfreq = t.groupby("clock_range")["FGA"].sum().reindex(ORDER)
league_share = (tfreq / tfreq.sum())

res = {
    "season": "2024-25",
    "league_share": {k: round(float(league_share[k]), 3) for k in ORDER},
    "league_fgpct_by_range": {k: round(float(tfg[k]), 3) for k in ORDER},
    "fastest_teams": team_idx.head(5)[["name", "sc_index", "early_share"]].round(3).to_dict("records"),
    "slowest_teams": team_idx.tail(5)[["name", "sc_index", "late_share"]].round(3).to_dict("records"),
    "latest_stars": pl_idx.head(8)[["name", "team", "sc_index", "late_share"]].round(3).to_dict("records"),
    "earliest_stars": pl_idx.tail(8)[["name", "team", "sc_index", "early_share"]].round(3).to_dict("records"),
}
with open(os.path.join(DATA, "results_clock.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def last(n):
    return str(n).split(" ")[-1]


# ---- fig1: team shot-clock index ranking ----
ti = team_idx.sort_values("sc_index")
fig, ax = plt.subplots(figsize=(8.6, 8.2))
lg = float((team_share.mean() * pd.Series(MID)).sum())      # ~ league avg index
cols = [GREEN if v >= lg else RED for v in ti["sc_index"]]
ax.barh(range(len(ti)), ti["sc_index"], color=cols)
for i, (v, nm) in enumerate(zip(ti["sc_index"], ti["name"])):
    ax.text(v + 0.02, i, f"{v:.1f}s", va="center", fontsize=8)
ax.axvline(lg, color="#333", ls="--", lw=1.2)
ax.text(lg, len(ti) - 0.5, f" リーグ平均 {lg:.1f}s", fontsize=8.5, color="#333")
ax.set_yticks(range(len(ti))); ax.set_yticklabels(ti["name"], fontsize=7.8)
ax.set_xlabel("ショットクロック指数（シュート時の平均残り秒数）")
ax.set_xlim(min(ti["sc_index"]) - 0.6, max(ti["sc_index"]) + 0.8)
ax.set_title("① チーム別 ショットクロック指数（2024-25）\n"
             "高い＝早撃ち（速い攻め）／低い＝終盤まで持つ（遅い攻め）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_team_index.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: league FG% by shot-clock range ----
fig, ax = plt.subplots(figsize=(9.0, 5.2))
vals = [tfg[k] for k in ORDER]
bars = ax.bar(range(len(ORDER)), vals, color=[GREEN, GREEN, NAVY, NAVY, GOLD, RED])
for i, (v, sh) in enumerate(zip(vals, [league_share[k] for k in ORDER])):
    ax.text(i, v + 0.004, f"{v*100:.0f}%\n({sh*100:.0f}%本)", ha="center", fontsize=8.5)
ax.set_xticks(range(len(ORDER))); ax.set_xticklabels([JP[k] for k in ORDER], fontsize=9)
ax.set_ylabel("FG成功率"); ax.set_ylim(0, max(vals) * 1.2)
ax.set_xlabel("← 早い          ショットクロック残り          遅い →")
ax.set_title("② ショットクロック別 FG成功率（リーグ全体）\n"
             "終盤（残り少）ほど急いで撃つため成功率が低下、本数も少ない", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_fgpct_by_clock.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: superstar late-clock creators (lowest index = latest) ----
ss = pd.concat([pl_idx.head(8), pl_idx.tail(8)])
fig, ax = plt.subplots(figsize=(9.0, 7.8))
cols = [RED if v < lg else GREEN for v in ss["sc_index"]]
ax.barh(range(len(ss)), ss["sc_index"], color=cols)
for i, (v, lt) in enumerate(zip(ss["sc_index"], ss["late_share"])):
    ax.text(v + 0.03, i, f"{v:.1f}s (遅撃ち {lt*100:.0f}%)", va="center", fontsize=7.6)
ax.axvline(lg, color="#333", ls="--", lw=1.2)
ax.set_yticks(range(len(ss))); ax.set_yticklabels([f"{last(n)} ({tm})" for n, tm in zip(ss["name"], ss["team"])], fontsize=8)
ax.set_xlabel("ショットクロック指数（低い＝終盤まで持つアイソ型）")
ax.set_title("③ スター選手：早撃ち型 vs 終盤まで持つ型（≥700本試投）\n"
             "赤=平均より遅い（ボールを持つクリエイター）／緑=早い（キャッチ&シュート/トランジション）", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_star_index.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: team shot-clock usage profile (stacked share) for extremes ----
extremes = list(team_idx.head(4).index) + list(team_idx.tail(4).index)
sub = team_share.loc[extremes].reindex(columns=ORDER)
names = team_idx.loc[extremes, "name"]
fig, ax = plt.subplots(figsize=(9.6, 5.6))
bottom = np.zeros(len(sub))
cmap = ["#2a9d8f", "#57b8a9", "#1d4e89", "#5679a8", "#c8a415", "#c8102e"]
for j, rng in enumerate(ORDER):
    ax.barh(range(len(sub)), sub[rng], left=bottom, color=cmap[j], label=JP[rng].replace("\n", ""))
    bottom += sub[rng].values
ax.set_yticks(range(len(sub))); ax.set_yticklabels(names, fontsize=8.5)
ax.set_xlabel("シュート試投の割合（ショットクロック帯別）")
ax.legend(fontsize=7.5, ncol=6, loc="upper center", bbox_to_anchor=(0.5, -0.1))
ax.set_title("④ 最速4チーム(上) vs 最遅4チーム(下)：ショットクロック使用プロファイル", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_team_profiles.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"league avg index {lg:.1f}s")
print("Fastest teams:", [(last(r["name"]), r["sc_index"]) for r in res["fastest_teams"][:3]])
print("Slowest teams:", [(last(r["name"]), r["sc_index"]) for r in res["slowest_teams"][-3:]])
print("Latest stars:", [(last(r["name"]), r["sc_index"]) for r in res["latest_stars"][:5]])
print("FG% by range:", {k: round(v, 2) for k, v in res["league_fgpct_by_range"].items()})
print("Charts + results_clock.json written.")
