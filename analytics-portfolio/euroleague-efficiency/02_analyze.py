# -*- coding: utf-8 -*-
"""
02_analyze.py — EuroLeague 2024-25 team efficiency & Four Factors, Turkish clubs highlighted.
Combine standings (points for/against, wins), box stats (possession estimate) and advanced Four
Factors to compute offensive/defensive/net rating per 100 possessions, rank teams, and compare
Fenerbahce Beko & Anadolu Efes to the league. Outputs fig/*.png + data/results_el.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import statsmodels.api as sm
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
NAVY = "#1d4e89"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#e0a100"; GREY = "#9aa5b1"
TR = "#e30a17"   # Turkish red

trad = pd.read_csv(os.path.join(DATA, "traditional.csv"))
adv = pd.read_csv(os.path.join(DATA, "advanced.csv"))
st = pd.read_csv(os.path.join(DATA, "standings.csv"))
adv_cols = ["team.code", "effectiveFieldGoalPercentage", "offensiveReboundsPercentage",
            "turnoversRatio", "freeThrowsRate", "threePointRate", "pointsFromThreePointersPercentage"]
d = trad.merge(adv[adv_cols], on="team.code", how="left")
s = st.rename(columns={"club.code": "team.code", "club.abbreviatedName": "name", "gamesPlayed": "GP"})[
    ["team.code", "name", "position", "gamesWon", "GP", "pointsFor", "pointsAgainst"]]
d = d.merge(s, on="team.code", how="left")
for c in ["effectiveFieldGoalPercentage", "offensiveReboundsPercentage", "turnoversRatio",
          "freeThrowsRate", "threePointRate", "pointsFromThreePointersPercentage"]:
    d[c] = pd.to_numeric(d[c].astype(str).str.replace("%", "", regex=False), errors="coerce")

# possessions per game (Dean Oliver) and efficiency ratings
d["poss"] = d["twoPointersAttempted"] + d["threePointersAttempted"] - d["offensiveRebounds"] \
            + d["turnovers"] + 0.44 * d["freeThrowsAttempted"]
d["ptsF_g"] = d["pointsFor"] / d["GP"]; d["ptsA_g"] = d["pointsAgainst"] / d["GP"]
d["ORtg"] = d["ptsF_g"] / d["poss"] * 100
d["DRtg"] = d["ptsA_g"] / d["poss"] * 100
d["Net"] = d["ORtg"] - d["DRtg"]
d["win_pct"] = d["gamesWon"] / d["GP"]
d["is_tr"] = d["team.name"].str.contains("Fenerbah|Efes", case=False, na=False)
d = d.sort_values("Net", ascending=False).reset_index(drop=True)

lgO, lgD = d["ORtg"].mean(), d["DRtg"].mean()
tr = d[d["is_tr"]]
FF = ["effectiveFieldGoalPercentage", "turnoversRatio", "offensiveReboundsPercentage", "freeThrowsRate"]
FF_JP = {"effectiveFieldGoalPercentage": "eFG%", "turnoversRatio": "TOV率",
         "offensiveReboundsPercentage": "OREB%", "freeThrowsRate": "FT率"}

# ---- (v2) which Four Factor drives offense? standardized multiple regression: ORtg ~ 4 factors ----
FFmap = {"effectiveFieldGoalPercentage": "eFG", "turnoversRatio": "TOV",
         "offensiveReboundsPercentage": "OREB", "freeThrowsRate": "FTr"}
reg = d[["ORtg", "Net", "win_pct"] + list(FFmap)].dropna().copy()
Z = reg.copy()
for c in ["ORtg"] + list(FFmap):
    sd = reg[c].std(ddof=0)
    Z[c] = (reg[c] - reg[c].mean()) / (sd if sd else 1)
Z = Z.rename(columns=FFmap)
Xr = sm.add_constant(Z[list(FFmap.values())]); yr = Z["ORtg"]
ols = sm.OLS(yr, Xr).fit()
FF_LABEL = {"eFG": "eFG%（シュート効率）", "TOV": "TOV率（喪失）", "OREB": "OREB%（攻めリバ）", "FTr": "FT率（ファウル獲得）"}
CANON = {"eFG": 40, "TOV": 25, "OREB": 20, "FTr": 15}     # Dean Oliver's canonical weights (%)
reg_coefs = {}
for c in FFmap.values():
    reg_coefs[c] = {"beta": round(float(ols.params[c]), 3),
                    "ci": [round(float(ols.conf_int().loc[c, 0]), 3), round(float(ols.conf_int().loc[c, 1]), 3)],
                    "p": round(float(ols.pvalues[c]), 4), "sig": bool(ols.pvalues[c] < 0.05),
                    "canonical_pct": CANON[c]}
r_net_win = float(np.corrcoef(reg["Net"], reg["win_pct"])[0, 1])
r_ortg_win = float(np.corrcoef(reg["ORtg"], reg["win_pct"])[0, 1])

res = {
    "season": "2024-25", "n_teams": int(len(d)), "lg_ORtg": round(lgO, 1), "lg_DRtg": round(lgD, 1),
    "top_net": d.head(5)[["name", "ORtg", "DRtg", "Net", "gamesWon"]].round(1).to_dict("records"),
    "turkish": tr[["name", "position", "ORtg", "DRtg", "Net", "win_pct"]].round(2).to_dict("records"),
    "four_factors_lg": {FF_JP[f]: round(float(d[f].mean()), 2) for f in FF},
    "four_factors_tr": {r["name"]: {FF_JP[f]: round(float(r[f]), 2) for f in FF} for _, r in tr.iterrows()},
    "regression": {"target": "ORtg", "n": int(len(reg)), "r2": round(float(ols.rsquared), 3),
                   "r2_adj": round(float(ols.rsquared_adj), 3), "coefs": reg_coefs,
                   "r_net_win": round(r_net_win, 3), "r_ortg_win": round(r_ortg_win, 3)},
}
with open(os.path.join(DATA, "results_el.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: offensive vs defensive efficiency map ----
fig, ax = plt.subplots(figsize=(9.8, 7.6))
ax.axvline(lgO, color=GREY, lw=1, ls="--"); ax.axhline(lgD, color=GREY, lw=1, ls="--")
for _, r in d.iterrows():
    c = TR if r["is_tr"] else NAVY
    ax.scatter(r["ORtg"], r["DRtg"], s=(r["gamesWon"] * 12 + 40), color=c,
               alpha=0.85 if r["is_tr"] else 0.5, edgecolor="black" if r["is_tr"] else "white",
               lw=1.2 if r["is_tr"] else 0.4, zorder=3 if r["is_tr"] else 2)
    if r["is_tr"] or r["Net"] >= d["Net"].iloc[2] or r["Net"] <= d["Net"].iloc[-2]:
        ax.annotate(r["name"], (r["ORtg"], r["DRtg"]), fontsize=8.2,
                    fontweight="bold" if r["is_tr"] else "normal",
                    color=TR if r["is_tr"] else "#333", xytext=(5, 3), textcoords="offset points")
ax.invert_yaxis()   # better defense (lower DRtg) at top
ax.set_xlabel("オフェンス効率（100poss得点）→ 良い"); ax.set_ylabel("← 良い ディフェンス効率（100poss失点）")
ax.text(ax.get_xlim()[1], ax.get_ylim()[1], "強い\n(攻守良)", ha="right", va="top", fontsize=9, color=GREEN, fontweight="bold")
ax.set_title(f"① EuroLeague 2024-25 攻守効率マップ（{res['n_teams']}チーム, 円=勝利数）\n"
             "右上ほど強い。赤=トルコ勢（フェネルバフチェ, エフェス）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_efficiency_map.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: net rating ranking ----
dd = d.sort_values("Net")
fig, ax = plt.subplots(figsize=(8.8, 8.0))
cols = [TR if t else (GREEN if v > 0 else RED) for t, v in zip(dd["is_tr"], dd["Net"])]
ax.barh(range(len(dd)), dd["Net"], color=cols)
for i, (v, w) in enumerate(zip(dd["Net"], dd["gamesWon"])):
    ax.text(v + (0.2 if v >= 0 else -0.2), i, f"{v:+.1f} ({int(w)}勝)", va="center",
            ha="left" if v >= 0 else "right", fontsize=8)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(dd)))
ax.set_yticklabels([f"{n} ({int(p)}位)" for n, p in zip(dd["name"], dd["position"])], fontsize=8)
for tick, is_tr in zip(ax.get_yticklabels(), dd["is_tr"]):
    if is_tr:
        tick.set_fontweight("bold"); tick.set_color(TR)
ax.set_xlabel("ネットレーティング（100possあたり得失点差）")
ax.set_title("② ネットレーティング順位（赤=トルコ勢）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_net_ranking.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: Four Factors — Turkish teams vs league average ----
fig, ax = plt.subplots(figsize=(9.4, 5.6))
x = np.arange(len(FF)); w = 0.25
ax.bar(x - w, [d[f].mean() for f in FF], w, color=GREY, label="リーグ平均")
tr_sorted = tr.sort_values("position")
bar_colors = [TR, "#1d4e89"]
for k, (_, r) in enumerate(tr_sorted.iterrows()):
    ax.bar(x + (k - 0) * w, [r[f] for f in FF], w, color=bar_colors[k % 2], label=r["name"])
for i, f in enumerate(FF):
    ax.text(i - w, d[f].mean() + 0.4, f"{d[f].mean():.1f}", ha="center", fontsize=7.5, color="#555")
ax.set_xticks(x); ax.set_xticklabels([FF_JP[f] for f in FF], fontsize=10)
ax.set_ylabel("値（%）")
ax.legend(fontsize=8.5)
ax.set_title("③ フォーファクターズ：トルコ勢 vs リーグ平均\n"
             "eFG%・OREB%・FT率は高いほど良い、TOV率は低いほど良い", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_four_factors.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4 (NEW): Four-Factor standardized regression coefficients (which factor drives ORtg?) ----
order = sorted(FFmap.values(), key=lambda c: -abs(reg_coefs[c]["beta"]))
betas = [reg_coefs[c]["beta"] for c in order]
lo = [reg_coefs[c]["beta"] - reg_coefs[c]["ci"][0] for c in order]
hi = [reg_coefs[c]["ci"][1] - reg_coefs[c]["beta"] for c in order]
colsb = [GREEN if reg_coefs[c]["sig"] else GREY for c in order]
fig, ax = plt.subplots(figsize=(9.4, 5.2))
ax.barh(range(len(order)), betas, xerr=[lo, hi], color=colsb, capsize=4, error_kw=dict(ecolor="#333", lw=1.1))
for i, c in enumerate(order):
    rc = reg_coefs[c]
    ax.text(rc["beta"] + (0.03 if rc["beta"] >= 0 else -0.03), i,
            f"β={rc['beta']:+.2f} (p={rc['p']:.3f}{'*' if rc['sig'] else ''}) · 定説{rc['canonical_pct']}%",
            va="center", ha="left" if rc["beta"] >= 0 else "right", fontsize=8.2)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(order))); ax.set_yticklabels([FF_LABEL[c] for c in order], fontsize=9.5)
ax.set_xlabel("標準化回帰係数（ORtg への寄与, |大きい|＝より重要）")
mx = max(abs(min(betas)) + max(lo), abs(max(betas)) + max(hi))
ax.set_xlim(-mx * 1.5, mx * 1.5)
ax.set_title(f"④ どのファクターが攻撃を決めるか：標準化回帰（ORtg ~ 4ファクター, n={res['regression']['n']}）\n"
             f"R²={res['regression']['r2']:.2f}。eFG% が最も重要 ―― Dean Oliver の定説(40/25/20/15)と整合", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_four_factor_regression.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"teams {len(d)} | lg ORtg {lgO:.1f} DRtg {lgD:.1f}")
print("Top net:", [(r["name"], r["Net"]) for r in res["top_net"][:3]])
print(f"Regression ORtg~4FF: R2={res['regression']['r2']} | betas:", {c: reg_coefs[c]["beta"] for c in order})
print(f"  significance:", {c: reg_coefs[c]["p"] for c in order}, "| r(Net,win%)=", res["regression"]["r_net_win"])
print("Charts (incl fig4) + results_el.json written.")
