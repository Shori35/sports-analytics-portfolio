# -*- coding: utf-8 -*-
"""
02_analyze.py — Lakers 2025-26 shot-profile & defense analysis.
Offense: what shots the Lakers hunt (shot diet by zone) and how well they make them,
vs league. Defense: what shots they force/allow and opponent FG% by zone (rim protection,
perimeter defense), vs league. Ranks the Lakers among all 30 teams.

Outputs fig/*.png + data/results_shots.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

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

PURPLE = "#552583"; GOLD = "#FDB927"; GREY = "#9aa5b1"; NAVY = "#1f3b57"; RED = "#c0453b"
LAL = 1610612747
# (display, source zone) — 5 meaningful zones (Corner 3 combines L+R)
ZONES = [("リム", "Restricted Area"), ("ペイント", "In The Paint (Non-RA)"),
         ("ミッド", "Mid-Range"), ("コーナー3", "Corner 3"), ("アバブ3", "Above the Break 3")]


def load(fname, pref):
    df = pd.read_csv(os.path.join(DATA, fname))
    fga = {z: df[f"{src}|{pref}FGA"] for z, src in ZONES}
    fgm = {z: df[f"{src}|{pref}FGM"] for z, src in ZONES}
    pct = {z: df[f"{src}|{pref}FG_PCT"] for z, src in ZONES}
    tot = sum(fga.values())
    share = pd.DataFrame({z: fga[z] / tot for z, _ in ZONES})   # per-team zone share
    fga_df = pd.DataFrame(fga); fgm_df = pd.DataFrame(fgm); pct_df = pd.DataFrame(pct)
    lal_idx = df.index[df["TEAM_ID"] == LAL][0]
    out = {}
    for z, _ in ZONES:
        lg_pct = fgm_df[z].sum() / fga_df[z].sum()             # league FGA-weighted FG%
        lg_share = share[z].mean()
        out[z] = {
            "lal_share": round(float(share[z].iloc[lal_idx]) * 100, 1),
            "lg_share": round(float(lg_share) * 100, 1),
            "share_rank": int((share[z] > share[z].iloc[lal_idx]).sum() + 1),
            "lal_pct": round(float(pct_df[z].iloc[lal_idx]) * 100, 1),
            "lg_pct": round(float(lg_pct) * 100, 1),
        }
    # rate groups
    lal_share_row = share.iloc[lal_idx]
    rim = lal_share_row["リム"]; three = lal_share_row["コーナー3"] + lal_share_row["アバブ3"]
    mid = lal_share_row["ミッド"]
    lg_rim = share["リム"].mean(); lg_three = (share["コーナー3"] + share["アバブ3"]).mean()
    lg_mid = share["ミッド"].mean()
    rims = share["リム"]; threes = share["コーナー3"] + share["アバブ3"]; mids = share["ミッド"]
    groups = {
        "rim_rate": round(float(rim) * 100, 1), "lg_rim_rate": round(float(lg_rim) * 100, 1),
        "rim_rank": int((rims > rim).sum() + 1),
        "three_rate": round(float(three) * 100, 1), "lg_three_rate": round(float(lg_three) * 100, 1),
        "three_rank": int((threes > three).sum() + 1),
        "mid_rate": round(float(mid) * 100, 1), "lg_mid_rate": round(float(lg_mid) * 100, 1),
        "mid_rank": int((mids > mid).sum() + 1),
    }
    return out, groups


off, off_g = load("lal_offense_shotloc.csv", "")
deff, def_g = load("lal_defense_shotloc.csv", "OPP_")

res = {"offense": off, "offense_groups": off_g, "defense": deff, "defense_groups": def_g}
with open(os.path.join(DATA, "results_shots.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

Z = [z for z, _ in ZONES]


def grouped_bars(ax, lal, lg, title, ylabel, lal_lbl, lg_lbl, fmt="{:.0f}"):
    x = np.arange(len(Z)); w = 0.38
    ax.bar(x - w/2, lal, w, label=lal_lbl, color=PURPLE)
    ax.bar(x + w/2, lg, w, label=lg_lbl, color=GREY)
    ax.set_xticks(x); ax.set_xticklabels(Z, fontsize=9.5)
    ax.set_title(title, fontsize=12); ax.set_ylabel(ylabel); ax.legend(fontsize=9)
    for i, (a, b) in enumerate(zip(lal, lg)):
        ax.text(i - w/2, a, fmt.format(a), ha="center", va="bottom", fontsize=8)
        ax.text(i + w/2, b, fmt.format(b), ha="center", va="bottom", fontsize=8)
    ax.set_ylim(0, max(max(lal), max(lg)) * 1.18)


# fig1: offense shot diet
fig, ax = plt.subplots(figsize=(8.8, 4.6))
grouped_bars(ax, [off[z]["lal_share"] for z in Z], [off[z]["lg_share"] for z in Z],
             "① 攻撃：シュート・ダイエット（ゾーン別FGA割合 %）", "全FGAに占める割合 (%)",
             "レイカーズ", "リーグ平均", "{:.0f}")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_off_diet.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: offense FG% by zone
fig, ax = plt.subplots(figsize=(8.8, 4.6))
grouped_bars(ax, [off[z]["lal_pct"] for z in Z], [off[z]["lg_pct"] for z in Z],
             "② 攻撃：ゾーン別 決定率 (FG%)", "FG%", "レイカーズ", "リーグ平均", "{:.0f}")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_off_fgpct.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: defense shot diet allowed
fig, ax = plt.subplots(figsize=(8.8, 4.6))
grouped_bars(ax, [deff[z]["lal_share"] for z in Z], [deff[z]["lg_share"] for z in Z],
             "③ 守備：相手に許すシュートのゾーン割合 (%)", "被FGAに占める割合 (%)",
             "レイカーズが許す", "リーグ平均", "{:.0f}")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_def_diet.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: defense FG% allowed by zone
fig, ax = plt.subplots(figsize=(8.8, 4.6))
grouped_bars(ax, [deff[z]["lal_pct"] for z in Z], [deff[z]["lg_pct"] for z in Z],
             "④ 守備：ゾーン別 被決定率 (相手FG%) — 低いほど良い", "被FG%",
             "レイカーズ", "リーグ平均", "{:.0f}")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_def_fgpct.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig5: profile summary — rim/mid/3 rates, offense vs defense, with league
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
cats = ["リム率", "ミッド率", "3P率"]
ov = [off_g["rim_rate"], off_g["mid_rate"], off_g["three_rate"]]
olg = [off_g["lg_rim_rate"], off_g["lg_mid_rate"], off_g["lg_three_rate"]]
dv = [def_g["rim_rate"], def_g["mid_rate"], def_g["three_rate"]]
dlg = [def_g["lg_rim_rate"], def_g["lg_mid_rate"], def_g["lg_three_rate"]]
for a, v, lg, ttl in [(ax[0], ov, olg, "攻撃：自分が撃つ"), (ax[1], dv, dlg, "守備：相手に許す")]:
    x = np.arange(3); w = 0.38
    a.bar(x - w/2, v, w, color=PURPLE, label="レイカーズ")
    a.bar(x + w/2, lg, w, color=GREY, label="リーグ平均")
    a.set_xticks(x); a.set_xticklabels(cats, fontsize=9.5)
    a.set_title(ttl, fontsize=11); a.set_ylabel("割合 (%)"); a.legend(fontsize=8.5)
    for i, (aa, bb) in enumerate(zip(v, lg)):
        a.text(i - w/2, aa, f"{aa:.0f}", ha="center", va="bottom", fontsize=8)
        a.text(i + w/2, bb, f"{bb:.0f}", ha="center", va="bottom", fontsize=8)
    a.set_ylim(0, max(max(v), max(lg)) * 1.2)
fig.suptitle("⑤ シュート・プロファイル要約：リム/ミッド/3P 率（攻撃 vs 守備）", fontsize=12.5, y=1.03)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_summary.png"), dpi=150, bbox_inches="tight"); plt.close()

print("OFFENSE groups:", off_g)
print("DEFENSE groups:", def_g)
print("OFF by zone:")
for z in Z: print(f"  {z}: share {off[z]['lal_share']}% (lg {off[z]['lg_share']}, #{off[z]['share_rank']}) | FG% {off[z]['lal_pct']} (lg {off[z]['lg_pct']})")
print("DEF by zone (allowed):")
for z in Z: print(f"  {z}: allow-share {deff[z]['lal_share']}% (lg {deff[z]['lg_share']}) | opp FG% {deff[z]['lal_pct']} (lg {deff[z]['lg_pct']}, #{deff[z]['share_rank']})")
print("Charts + results_shots.json written.")
